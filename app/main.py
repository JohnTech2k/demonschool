from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.database import init_db
from app.routes import notifications, students


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="Demon School API",
    description="A simple mock School Management REST API for learning and SMTP testing.",
    version="0.1.0",
    lifespan=lifespan,
)

app.include_router(students.router)
app.include_router(notifications.router)


@app.get("/", tags=["Health"])
def health_check() -> dict[str, str]:
    return {"status": "ok", "app": "Demon School API"}
