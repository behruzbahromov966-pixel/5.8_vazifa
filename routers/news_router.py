from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import Depends, APIRouter, UploadFile

from schemas import NewsCreate, NewsResponse, NewsPartialUpdate, NewsDeleteResponse
from database import get_db
import crud

router = APIRouter(tags=["News"], prefix='/news')

@router.post("/", response_model=NewsResponse)
async def create_new_endpoint(title: str,
                               category_id: int,
                               image: UploadFile = None,
                               video: UploadFile = None,
                               pdf: UploadFile = None,
                              db: AsyncSession = Depends(get_db)):
    new = NewsCreate(title=title, category_id=category_id)
    return await crud.create_news(new, db, image, video, pdf)

@router.get("/", response_model=NewsResponse)
async def read_news_endpoint(db: AsyncSession = Depends(get_db)):
    return await crud.read_news(db)

@router.get("/{new_id}/", response_model=NewsResponse)
async def read_new_endpoint(new_id: int, db: AsyncSession = Depends(get_db)):
    return await crud.read_new(new_id, db)

@router.put("/{new_id}/", response_model=NewsResponse)
async def update_new_endpoint(new_id: int, new: NewsCreate, db: AsyncSession = Depends(get_db)):
    return await crud.update_new(new_id, new, db)

@router.patch("/{new_id}/", response_model=NewsResponse)
async def partial_update_new_endpoint(new_id: int, new: NewsPartialUpdate, db: AsyncSession = Depends(get_db)):
    return await crud.partial_update_new(new_id, new, db)

@router.delete("/{new_id}/", response_model=NewsDeleteResponse)
async def delete_new_endpoint(new_id: int, db: AsyncSession = Depends(get_db)):
    return await crud.delete_new(new_id, db)
