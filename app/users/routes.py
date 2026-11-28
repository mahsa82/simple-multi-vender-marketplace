from fastapi import APIRouter, Depends, HTTPException, status, Response
from sqlalchemy.orm import Session

from app.auth.service import login_user, register_user
from app.core.database import get_db
from app.users.models import UserModel
from app.users.schemas import (
    AccessTokenResponseSchema,
    UserLoginSchema,
    UserRegisterSchema,
    UserResponseSchema,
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