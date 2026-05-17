from typing import List, Optional

from sqlalchemy.orm import Session

from app.models.post import Post
from app.schemas.post import PostCreate, PostUpdate, WallPostResponse
from app.services import user_service


def get_post(db: Session, post_id: int) -> Optional[Post]:
    return db.query(Post).filter(Post.id == post_id).first()


def get_posts(db: Session, skip: int = 0, limit: int = 100) -> List[Post]:
    return db.query(Post).offset(skip).limit(limit).all()


def create_post(db: Session, post: PostCreate) -> Optional[Post]:
    if not user_service.get_user(db, post.user_id):
        return None
    db_post = Post(**post.model_dump())
    db.add(db_post)
    db.commit()
    db.refresh(db_post)
    return db_post


def update_post(db: Session, post_id: int, post: PostUpdate) -> Optional[Post]:
    db_post = get_post(db, post_id)
    if not db_post:
        return None
    for key, value in post.model_dump(exclude_unset=True).items():
        setattr(db_post, key, value)
    db.commit()
    db.refresh(db_post)
    return db_post


def delete_post(db: Session, post_id: int) -> bool:
    db_post = get_post(db, post_id)
    if not db_post:
        return False
    db.delete(db_post)
    db.commit()
    return True


def get_wall(db: Session, skip: int = 0, limit: int = 100) -> List[WallPostResponse]:
    posts = (
        db.query(Post)
        .join(Post.user)
        .order_by(Post.id.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )
    return [
        WallPostResponse(
            id=p.id,
            content=p.content,
            user_id=p.user_id,
            username=p.user.username,
        )
        for p in posts
    ]
