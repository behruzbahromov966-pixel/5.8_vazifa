from typing import Optional
from pydantic import BaseModel

class CategoryCreate(BaseModel):
    name: str

class CategoryResponse(CategoryCreate):
    id: int
    new: list["NewsResponse"]

    class Config:
        from_attributes = True

class NewsCreate(BaseModel):
    title: str
    image: Optional[str] = None
    video: Optional[str] = None
    pdf: Optional[str] = None
    category_id: int

class NestedCategoryForNews(BaseModel):
    name: str

    class Config:
        from_attributes = True

class NewsResponse(NewsCreate):
    id: int
    # category: NestedCategoryForNews
    class Config:
        from_attributes = True

class NewsPartialUpdate(BaseModel):
    title: Optional[str]
    image: Optional[str] = None
    video: Optional[str] = None
    pdf: Optional[str] = None
    category_id: Optional[int]

class CategoryPartialUpdate(BaseModel):
    name: Optional[str]

class CategoryDeleteResponse(BaseModel):
    message: str

class NewsDeleteResponse(BaseModel):
    message: str