from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.database import create_db_and_tables
from app.routers import cases, runs


@asynccontextmanager
async def lifespan(app: FastAPI):
    create_db_and_tables()
    yield


app = FastAPI(title="QA Tracker", lifespan=lifespan)
app.include_router(cases.router)
app.include_router(runs.router)
