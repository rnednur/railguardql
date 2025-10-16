"""API v1 router."""

from fastapi import APIRouter

from app.api.v1.endpoints import auth, chainpoll, catalogs, rules, users, csv_batch, feedback

api_router = APIRouter()

# Include endpoint routers
api_router.include_router(auth.router, prefix="/auth", tags=["authentication"])
api_router.include_router(chainpoll.router, prefix="/chainpoll", tags=["chainpoll"])
api_router.include_router(rules.router, prefix="/rules", tags=["rules"])
api_router.include_router(catalogs.router, prefix="/catalogs", tags=["catalogs"])
api_router.include_router(users.router, prefix="/users", tags=["users"])
api_router.include_router(csv_batch.router, prefix="/csv", tags=["csv-batch"])
api_router.include_router(feedback.router, prefix="/feedback", tags=["feedback"])
