from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.categories.models import CategoryModel
from app.categories.schemas import CategoryCreateSchema, CategoryUpdateSchema


def create_category(payload: CategoryCreateSchema, db: Session) -> CategoryModel:
    existing = db.scalar(
        select(CategoryModel).where(CategoryModel.name == payload.name)
    )
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Category already exists",
        )

    category = CategoryModel(name=payload.name)
    db.add(category)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Category already exists",
        ) from exc

    db.refresh(category)
    return category


def list_categories(db: Session, only_active: bool = True) -> list[CategoryModel]:
    stmt = select(CategoryModel)
    if only_active:
        stmt = stmt.where(CategoryModel.is_active.is_(True))
    stmt = stmt.order_by(CategoryModel.id)
    return list(db.scalars(stmt).all())


def get_category_by_id(
    category_id: int,
    db: Session,
    only_active: bool = True,
) -> CategoryModel:
    stmt = select(CategoryModel).where(CategoryModel.id == category_id)
    if only_active:
        stmt = stmt.where(CategoryModel.is_active.is_(True))

    category = db.scalar(stmt)
    if category is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found",
        )
    return category


def update_category(
    category_id: int,
    payload: CategoryUpdateSchema,
    db: Session,
) -> CategoryModel:
    category = get_category_by_id(category_id=category_id, db=db, only_active=False)

    update_data = payload.model_dump(exclude_unset=True)
    if not update_data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No fields provided for update",
        )

    if "name" in update_data and update_data["name"] is None:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Category name cannot be null",
        )

    if "name" in update_data:
        duplicate = db.scalar(
            select(CategoryModel).where(
                CategoryModel.name == update_data["name"],
                CategoryModel.id != category_id,
            )
        )
        if duplicate:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Category name already exists",
            )

    for field, value in update_data.items():
        setattr(category, field, value)

    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Category name already exists",
        ) from exc

    db.refresh(category)
    return category


def delete_category(category_id: int, db: Session) -> None:
    category = get_category_by_id(category_id=category_id, db=db, only_active=False)
    db.delete(category)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Cannot delete category because it is referenced by products",
        ) from exc