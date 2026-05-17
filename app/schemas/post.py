from typing import Optional

from pydantic import BaseModel, ConfigDict


class PostBase(BaseModel):
    content: str
    user_id: int


class PostCreate(PostBase):
    pass


class PostUpdate(BaseModel):
    content: Optional[str] = None


class PostResponse(PostBase):
    id: int

    model_config = ConfigDict(from_attributes=True)


class WallPostResponse(BaseModel):
    id: int
    content: str
    user_id: int
    username: str

    model_config = ConfigDict(from_attributes=True)
