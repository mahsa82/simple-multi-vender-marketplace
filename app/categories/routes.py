from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.categories.schemas import (
    CategoryCreateSchema,
    CategoryResponseSchema,
    CategoryUpdateSchema,
)
from app.categories.service import (
    create_category,
    delete_category,
    get_category_by_id,
    list_categories,
    update_category,
)
from app.core.database import get_db
from app.auth.dependencies import require_roles
from app.users.models import RoleType

router = APIRouter(prefix="/categories", tags=["Categories"])


@router.post(
    "/",
    response_model=CategoryResponseSchema,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_roles(RoleType.admin))],
)
def create(
    payload: CategoryCreateSchema,
    db: Session = Depends(get_db),
):
    return create_category(payload=payload, db=db)


@router.get(
    "/",
    response_model=list[CategoryResponseSchema],
)
def get_all(db: Session = Depends(get_db)):
    return list_categories(db=db, only_active=True)


@router.get(
    "/{category_id}",
    response_model=CategoryResponseSchema,
)
def get_one(category_id: int, db: Session = Depends(get_db)):
    return get_category_by_id(category_id=category_id, db=db, only_active=True)


@router.patch(
    "/{category_id}",
    response_model=CategoryResponseSchema,
    dependencies=[Depends(require_roles(RoleType.admin))],
)
def patch(
    category_id: int,
    payload: CategoryUpdateSchema,
    db: Session = Depends(get_db),
):
    return update_category(category_id=category_id, payload=payload, db=db)


@router.delete(
    "/{category_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete(category_id: int, db: Session = Depends(get_db)) -> None:
    delete_category(category_id=category_id, db=db)