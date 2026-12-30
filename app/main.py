from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.database import create_db_and_tables
from app.routers import bugs, cases, runs


@asynccontextmanager
async def lifespan(app: FastAPI):
    create_db_and_tables()
    yield


app = FastAPI(title="QA Tracker", lifespan=lifespan)
app.include_router(cases.router)
app.include_router(runs.router)
app.include_router(bugs.router)
