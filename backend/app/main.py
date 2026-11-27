
from contextlib import asynccontextmanager

from fastapi import FastAPI
from sqlalchemy import text

from app.database import engine, Base
from app import models

from app.routers import datasets


@asynccontextmanager
async def lifespan(app: FastAPI):

    Base.metadata.create_all(bind=engine)

    yield


app = FastAPI(
    title="ResearchPulse API",
    description="Research Intelligence and Analytics Platform",
    version="1.0.0",
    lifespan=lifespan
)


app.include_router(datasets.router)


@app.get("/")
def root():

    return {
        "message": "Welcome to ResearchPulse API",
        "status": "running"
    }


@app.get("/health")
def health_check():

    return {
        "status": "healthy"
    }


@app.get("/health/db")
def database_health():

    try:

        with engine.connect() as connection:

            connection.execute(text("SELECT 1"))

        return {
            "database": "connected",
            "status": "healthy"
        }

    except Exception as error:

        return {
            "database": "disconnected",
            "error": str(error)
        }


# registering analytics router

from app.routers import analytics
app.include_router(analytics.router)