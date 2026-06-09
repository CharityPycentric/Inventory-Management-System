import re

from pydantic import BaseModel, Field, field_validator

SKU_PATTERN = re.compile(r"^[A-Z]+-[A-Z]+-\d{4}$")


class ProductCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    sku: str = Field(...)
    price: float = Field(..., gt=0)
    stock: int = Field(..., ge=0)
    category: str = Field(..., min_length=2, max_length=100)

    @field_validator("sku")
    @classmethod
    def sku_must_be_valid(cls, v):
        if not SKU_PATTERN.match(v):
            raise ValueError("Invalid SKU format")
        return v


class ProductUpdate(BaseModel):
    name: str | None = Field(None, min_length=2, max_length=100)
    sku: str | None = Field(None)
    price: float | None = Field(None, gt=0)
    stock: int | None = Field(None, ge=0)
    category: str | None = Field(None, min_length=2, max_length=100)

    @field_validator("sku")
    @classmethod
    def sku_must_be_valid(cls, v):
        if v and not SKU_PATTERN.match(v):
            raise ValueError("Invalid SKU format")
        return v
