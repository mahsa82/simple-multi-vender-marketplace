from fastapi import APIRouter, Depends, HTTPException, status, Response, BackgroundTasks
from sqlalchemy.orm import Session

from app.auth.service import login_user, register_user, request_password_reset, reset_password
from app.core.database import get_db
from app.users.models import UserModel
from app.users.schemas import (
    AccessTokenResponseSchema,
    UserLoginSchema,
    UserRegisterSchema,
    UserResponseSchema,
    MessageResponseSchema,
    ForgotPasswordSchema,
    ResetPasswordSchema,
)
from app.core.config import settings

router = APIRouter(tags=["users"], prefix="/users")

@router.get("")
async def list_users(db: Session = Depends(get_db)):
    return {"message": "users list"}



@router.post(
    "/register",
    response_model=UserResponseSchema,
    status_code=status.HTTP_201_CREATED,
)
def register(payload: UserRegisterSchema, db: Session = Depends(get_db)):
    return register_user(payload=payload, db=db)


# @router.post("/login", response_model=TokenResponseSchema)
# def user_login(payload: UserLoginSchema, db: Session = Depends(get_db)):
#     return login_user(payload=payload, db=db)

@router.post("/login", response_model=AccessTokenResponseSchema)
def user_login(
    payload: UserLoginSchema,
    response: Response,
    db: Session = Depends(get_db),
):
    tokens = login_user(payload=payload, db=db)

    response.set_cookie(
        key="refresh_token",
        value=tokens["refresh_token"],
        httponly=True,
        secure=True,          
        samesite="strict",    # "if the front is on the other domain "lax"
        max_age=settings.REFRESH_TOKEN_EXPIRE_DAYS * 24 * 3600,
        path="/users",      
    )

    return {"access_token": tokens["access_token"], "token_type": "bearer"}

# @router.post("/forgot-password", response_model=MessageResponseSchema)
# def forgot_password(payload: ForgotPasswordSchema, db: Session = Depends(get_db)):
#     request_password_reset(payload=payload, db=db)
#     return {"message": "If this email is registered, a reset link has been sent."}


@router.post("/reset-password", response_model=MessageResponseSchema)
def reset_password_endpoint(payload: ResetPasswordSchema, db: Session = Depends(get_db)):
    reset_password(payload=payload, db=db)
    return {"message": "Password has been reset successfully."}

@router.post("/forgot-password", response_model=MessageResponseSchema)
def forgot_password(
    payload: ForgotPasswordSchema,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
):
    request_password_reset(payload=payload, db=db, background_tasks=background_tasks)
    return {"message": "If this email is registered, a reset link has been sent."}