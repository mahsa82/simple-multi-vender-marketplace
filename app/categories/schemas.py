
from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field


class CategoryCreateSchema(BaseModel):
    name: str = Field(min_length=2, max_length=120)


class CategoryUpdateSchema(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=120)
    is_active: bool | None = None


class CategoryResponseSchema(BaseModel):
    id: int
    name: str
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
