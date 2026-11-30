import secrets
from fastapi import HTTPException, status, BackgroundTasks
from sqlalchemy import select
from sqlalchemy.orm import Session
from datetime import datetime, timedelta, timezone
from app.auth.security import (
    create_access_token,
    create_refresh_token,
    hash_password,
    verify_password,
)
from app.users.models import RefreshTokenModel, RoleType, UserModel, PasswordResetTokenModel, RefreshTokenModel
from app.users.schemas import UserLoginSchema, UserRegisterSchema, ForgotPasswordSchema, ResetPasswordSchema
from app.core.config import settings
from app.auth.security import hash_refresh_token
from app.core.email import send_password_reset_email

def _send_reset_email_task(email: str, raw_token: str) -> None:
    try:
        send_password_reset_email(to_email=email, raw_token=raw_token)
    except Exception as exc:
       
        print(f"[EMAIL ERROR] Failed to send reset email to {email}: {exc}")
        
def request_password_reset(
    payload: ForgotPasswordSchema,
    db: Session,
    background_tasks: BackgroundTasks,
) -> None:
    email = payload.email.strip().lower()
    user = db.scalar(select(UserModel).where(UserModel.email == email))

    if user is None or not user.is_active:
        return

    db.query(PasswordResetTokenModel).filter(
        PasswordResetTokenModel.user_id == user.id,
        PasswordResetTokenModel.used.is_(False),
    ).update({"used": True})

    raw_token = secrets.token_urlsafe(32)
    db.add(
        PasswordResetTokenModel(
            user_id=user.id,
            token_hash=hash_refresh_token(raw_token),
            expires_at=datetime.now(timezone.utc)
            + timedelta(minutes=settings.PASSWORD_RESET_TOKEN_EXPIRE_MINUTES),
        )
    )
    db.commit()

    background_tasks.add_task(_send_reset_email_task, user.email, raw_token)


def register_user(payload: UserRegisterSchema, db: Session) -> UserModel:
    normalized_email = payload.email.strip().lower()

    existing_user = db.scalar(
        select(UserModel).where(UserModel.email == normalized_email)
    )
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email is already registered.",
        )

    user = UserModel(
        email=normalized_email,
        hashed_password=hash_password(payload.password),
        role=RoleType.customer,
        is_active=True,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def login_user(payload: UserLoginSchema, db: Session) -> dict:
    normalized_email = payload.email.strip().lower()

    user = db.scalar(select(UserModel).where(UserModel.email == normalized_email))

    if user is None or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is inactive.",
        )

    access_token = create_access_token(user_id=user.id, role=user.role.value)
    raw_refresh_token, token_hash, expires_at = create_refresh_token(user_id=user.id)

    db.add(
        RefreshTokenModel(
            user_id=user.id,
            token_hash=token_hash,
            expires_at=expires_at,
        )
    )
    db.commit()

    return {
        "access_token": access_token,
        "refresh_token": raw_refresh_token,
        "token_type": "bearer",
    }

def request_password_reset(payload: ForgotPasswordSchema, db: Session) -> None:
    email = payload.email.strip().lower()
    user = db.scalar(select(UserModel).where(UserModel.email == email))

    if user is None or not user.is_active:
        return

    db.query(PasswordResetTokenModel).filter(
        PasswordResetTokenModel.user_id == user.id,
        PasswordResetTokenModel.used.is_(False),
    ).update({"used": True})

    raw_token = secrets.token_urlsafe(32)
    db.add(
        PasswordResetTokenModel(
            user_id=user.id,
            token_hash=hash_refresh_token(raw_token),
            expires_at=datetime.now(timezone.utc)
            + timedelta(minutes=settings.PASSWORD_RESET_TOKEN_EXPIRE_MINUTES),
        )
    )
    db.commit()

    # TODO: ارسال ایمیل واقعی. فعلاً برای توسعه:
    print(f"[DEV] password reset link: http://localhost:3000/reset-password?token={raw_token}")


def reset_password(payload: ResetPasswordSchema, db: Session) -> None:
    token_hash = hash_refresh_token(payload.token)
    record = db.scalar(
        select(PasswordResetTokenModel).where(
            PasswordResetTokenModel.token_hash == token_hash
        )
    )

    if (
        record is None
        or record.used
        or record.expires_at < datetime.now(timezone.utc)
    ):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired reset token.",
        )

    user = db.get(UserModel, record.user_id)
    if user is None or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired reset token.",
        )

    user.hashed_password = hash_password(payload.new_password)
    record.used = True

    db.query(RefreshTokenModel).filter(
        RefreshTokenModel.user_id == user.id,
        RefreshTokenModel.revoked.is_(False),
    ).update({"revoked": True})

    db.commit()
