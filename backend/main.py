import os
from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.orm import Session

from api.deps import get_db
from api.v1.pokemon import router as pokemon_router
from api.v1.games import router as games_router
from api.v1.moves import router as move_router
from api.v1.abilities import router as ability_router
from api.v1.items import router as item_router

app = FastAPI(title="MegaDex API", version="0.1.0")
raw_origins = os.getenv("CORS_ORIGINS", "http://localhost:3000,http://127.0.0.1:3000")
allowed_origins = [origin.strip() for origin in raw_origins.split(",") if origin.strip()]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

app.include_router(pokemon_router, prefix="/api/v1")
app.include_router(games_router, prefix="/api/v1")
app.include_router(move_router, prefix="/api/v1")
app.include_router(ability_router, prefix="/api/v1")
app.include_router(item_router, prefix="/api/v1")


@app.get("/health", tags=["System"])
def check_health(db: Session = Depends(get_db)) -> dict[str, str]:
    db.execute(text("SELECT 1"))
    return {"status": "ok", "database": "connected"}