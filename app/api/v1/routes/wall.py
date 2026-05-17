from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.schemas.post import WallPostResponse
from app.services import post_service
from app.utils.helpers import paginate_params

router = APIRouter(prefix="/wall", tags=["wall"])


@router.get("/", response_model=List[WallPostResponse])
def get_wall(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    skip, limit = paginate_params(skip, limit)
    return post_service.get_wall(db, skip=skip, limit=limit)
