from pathlib import Path
import shutil
from schemas import (CategoryCreate,
                     CategoryResponse,
                     NewsCreate,
                     NewsResponse,
                     CategoryDeleteResponse,
                     NewsDeleteResponse)
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from fastapi import HTTPException, UploadFile

from models import Category, New
from database import MEDIA_DIR

async def create_category(category: CategoryCreate, db: AsyncSession) -> CategoryResponse:
    db_category = Category(**category.model_dump())
    db.add(db_category)
    await db.commit()
    await db.refresh(db_category)
    return CategoryResponse.model_validate(db_category)

async def create_news(news: NewsCreate,
                      db: AsyncSession,
                      image: UploadFile = None,
                      video: UploadFile = None,
                      pdf: UploadFile = None) -> NewsResponse:
    if image:
        image_extension = image.filename.split('.')[-1]
        if image_extension.lower() not in ["jpg", "jpeg", "png", "bmp"]:
            raise HTTPException(status_code=400, detail="Only jpg, jpeg, png, bmp are allowed")
    if video:
        video_extension = video.filename.split('.')[-1]
        if video_extension not in ['mp4', 'avi', 'mov']:
            raise HTTPException(status_code=400, detail="Only mp4, avi, mov are allowed")
    if pdf:
        pdf_extension = pdf.filename.split('.')[-1]
        if pdf_extension !='pdf':
            raise HTTPException(status_code=400, detail='Only pdf is allowed')
    db_news = New(**news.model_dump())
    db.add(db_news)
    await db.commit()
    await db.refresh(db_news)

    if image:
        image_path = Path(MEDIA_DIR) / f"new_{db_news.id}_image.{image_extension}"
        with image_path.open(mode='wb') as buffer:
            shutil.copyfileobj(image.file, buffer)
        db_news.image = str(image_path)
    if video:
        video_path = Path(MEDIA_DIR) / f"new_{db_news.id}_video.{video_extension}"
        with video_path.open(mode='wb') as buffer:
            shutil.copyfileobj(video.file, buffer)
        db_news.video = str(video_path)
    if pdf:
        pdf_path = Path(MEDIA_DIR) / f"new_{db_news.id}_pdf.{pdf_extension}"
        with pdf_path.open(mode='wb') as buffer:
            shutil.copyfileobj(pdf.file, buffer)
        db_news.pdf = str(pdf_path)
    await db.commit()
    await db.refresh(db_news)
    return NewsResponse.model_validate(db_news)

async def read_categories(db: AsyncSession) -> list[CategoryResponse]:
    result = await db.execute(select(Category).options(selectinload(Category.new)))
    return [CategoryResponse.model_validate(category) for category in result.scalars().all()]

async def read_news(db: AsyncSession) -> list[NewsResponse]:
    result = await db.execute(select(New).options(selectinload(New.category)))
    return [NewsResponse.model_validate(news) for news in result.scalars().all()]

async def read_category(category_id: int, db: AsyncSession) -> CategoryResponse:
    db_category = await db.get(Category, category_id)
    if not db_category:
        raise HTTPException(status_code=404, detail="Category not found")
    return CategoryResponse.model_validate(db_category)

async def read_new(new_id: int, db: AsyncSession) -> NewsResponse:
    db_new = await db.get(New, new_id)
    if not db_new:
        raise HTTPException(status_code=404, detail="New not found")
    return NewsResponse.model_validate(db_new)

async def update_category(category_id: int, category: CategoryCreate, db: AsyncSession) -> CategoryResponse:
    db_category = await db.get(Category, category_id)
    if not db_category:
        raise HTTPException(status_code=404, detail="Category not found")

    for attr, value in category.__dict__.items():
        setattr(db_category, attr, value)

    await db.commit()
    await db.refresh(db_category)
    return CategoryResponse.model_validate(db_category)

async def partial_update_category(category_id, category, db) -> CategoryResponse:
    db_category = await db.get(Category, category_id)
    if not db_category:
        raise HTTPException(status_code=404, detail="Category not found")

    for attr, value in category.__dict__.items():
        if value:
            setattr(db_category, attr, value)

    await db.commit()
    await db.refresh(db_category)
    return CategoryResponse.model_validate(db_category)


async def update_new(new_id: int, new: NewsCreate, db: AsyncSession) -> NewsResponse:
    db_new = await db.get(New, new_id)
    if not db_new:
        raise HTTPException(status_code=404, detail="New not found")

    for attr, value in new.__dict__.items():
        setattr(db_new, attr, value)

    await db.commit()
    await db.refresh(db_new)
    return NewsResponse.model_validate(db_new)

async def partial_update_new(new_id, new, db) -> NewsResponse:
    db_new = await db.get(New, new_id)
    if not db_new:
        raise HTTPException(status_code=404, detail="New not found")

    for attr, value in new.__dict__.items():
        if value:
            setattr(db_new, attr, value)

    await db.commit()
    await db.refresh(db_new)
    return NewsResponse.model_validate(db_new)

async def delete_category(category_id: int, db: AsyncSession) -> CategoryDeleteResponse:
    category = await db.get(Category, category_id)
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")
    await db.delete(category)
    await db.commit()

    return CategoryDeleteResponse(**{"message": "Category deleted successfully"})


async def delete_new(new_id: int, db: AsyncSession) -> NewsDeleteResponse:
    new = await db.get(New, new_id)
    if not new:
        raise HTTPException(status_code=404, detail="New not found")
    await db.delete(new)
    await db.commit()

    return NewsDeleteResponse(**{"message": "New deleted successfully"})