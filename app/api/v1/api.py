from fastapi import APIRouter

from app.api.v1.routes import authors, books, posts, users, wall

api_router = APIRouter()
api_router.include_router(authors.router)
api_router.include_router(books.router)
api_router.include_router(users.router)
api_router.include_router(posts.router)
api_router.include_router(wall.router)
