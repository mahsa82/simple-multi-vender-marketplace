
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.categories.models import CategoryModel
from app.categories.schemas import (
    CategoryCreateSchema,
    CategoryUpdateSchema,
    CategoryResponseSchema,
)
from app.products.models import ProductModel

router = APIRouter(
    prefix="/categories",
    tags=["Categories"]
)


# CREATE CATEGORY
@router.post(
    "/",
    response_model=CategoryResponseSchema,
    status_code=status.HTTP_201_CREATED,
)
def create_category(
    category_data: CategoryCreateSchema,
    db: Session = Depends(get_db),
):
    existing_category = db.scalar(
        select(CategoryModel).where(
            CategoryModel.name == category_data.name
        )
    )

    if existing_category:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Category already exists",
        )

    category = CategoryModel(
        name=category_data.name
    )

    db.add(category)
    db.commit()
    db.refresh(category)

    return category


# GET ALL CATEGORIES
@router.get(
    "/",
    response_model=list[CategoryResponseSchema],
)
def get_categories(
    db: Session = Depends(get_db),
):
    statement = select(CategoryModel).order_by(CategoryModel.id)

    categories = db.scalars(statement).all()

    return categories


# GET CATEGORY BY ID
@router.get(
    "/{category_id}",
    response_model=CategoryResponseSchema,
)
def get_category(
    category_id: int,
    db: Session = Depends(get_db),
):
    category = db.get(CategoryModel, category_id)

    if category is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found",
        )

    return category


# UPDATE CATEGORY
@router.patch(
    "/{category_id}",
    response_model=CategoryResponseSchema,
)
def update_category(
    category_id: int,
    category_data: CategoryUpdateSchema,
    db: Session = Depends(get_db),
):
    category = db.get(CategoryModel, category_id)

    if category is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found",
        )

    update_data = category_data.model_dump(exclude_unset=True)

    if not update_data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No fields provided for update",
        )

    if "name" in update_data and update_data["name"] is not None:
        existing_category = db.scalar(
            select(CategoryModel).where(
                CategoryModel.name == update_data["name"],
                CategoryModel.id != category_id,
            )
        )

        if existing_category:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Category name already exists",
            )

    for key, value in update_data.items():
        setattr(category, key, value)

    db.commit()
    db.refresh(category)

    return category


# DELETE CATEGORY
@router.delete(
    "/{category_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_category(
    category_id: int,
    db: Session = Depends(get_db),
):
    category = db.get(CategoryModel, category_id)

    if category is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found",
        )

    db.delete(category)
    db.commit()
