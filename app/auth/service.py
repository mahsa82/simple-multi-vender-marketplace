from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth.security import (
    create_access_token,
    create_refresh_token,
    hash_password,
    verify_password,
)
from app.users.models import RefreshTokenModel, RoleType, UserModel
from app.users.schemas import UserLoginSchema, UserRegisterSchema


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

