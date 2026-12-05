from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.config import settings
from app.database import init_db
from app.routes import notifications, students


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    yield


is_prod = settings.APP_ENV == "production"

app = FastAPI(
    title="Demon School API",
    description="A simple mock School Management REST API for learning and SMTP testing.",
    version="0.2.0",
    lifespan=lifespan,
    docs_url=None if is_prod else "/docs",
    redoc_url=None if is_prod else "/redoc",
    openapi_url=None if is_prod else "/openapi.json",
)

app.include_router(students.router)
app.include_router(notifications.router)


@app.get("/", tags=["Health"])
def health_check() -> dict[str, str]:
    return {"status": "ok"}
