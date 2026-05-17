from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.schemas.author import AuthorCreate, AuthorResponse, AuthorUpdate
from app.services import author_service
from app.utils.helpers import paginate_params

router = APIRouter(prefix="/authors", tags=["authors"])


@router.get("/", response_model=List[AuthorResponse])
def list_authors(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    skip, limit = paginate_params(skip, limit)
    return author_service.get_authors(db, skip=skip, limit=limit)


@router.get("/{author_id}", response_model=AuthorResponse)
def get_author(author_id: int, db: Session = Depends(get_db)):
    author = author_service.get_author(db, author_id)
    if not author:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Author not found")
    return author


@router.post("/", response_model=AuthorResponse, status_code=status.HTTP_201_CREATED)
def create_author(author: AuthorCreate, db: Session = Depends(get_db)):
    return author_service.create_author(db, author)


@router.put("/{author_id}", response_model=AuthorResponse)
def update_author(author_id: int, author: AuthorUpdate, db: Session = Depends(get_db)):
    updated = author_service.update_author(db, author_id, author)
    if not updated:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Author not found")
    return updated


@router.delete("/{author_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_author(author_id: int, db: Session = Depends(get_db)):
    if not author_service.delete_author(db, author_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Author not found")
