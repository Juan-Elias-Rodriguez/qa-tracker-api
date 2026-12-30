from fastapi import APIRouter, HTTPException
from sqlmodel import select

from app.database import SessionDep
from app.models import TestCase, TestRun
from app.schemas import RunCreate

router = APIRouter(tags=["runs"])


@router.post("/cases/{case_id}/runs", response_model=TestRun, status_code=201)
def create_run(case_id: int, data: RunCreate, session: SessionDep):
    if session.get(TestCase, case_id) is None:
        raise HTTPException(status_code=404, detail="Test case not found")
    run = TestRun(test_case_id=case_id, **data.model_dump())
    session.add(run)
    session.commit()
    session.refresh(run)
    return run


@router.get("/cases/{case_id}/runs", response_model=list[TestRun])
def list_runs(case_id: int, session: SessionDep):
    if session.get(TestCase, case_id) is None:
        raise HTTPException(status_code=404, detail="Test case not found")
    return session.exec(select(TestRun).where(TestRun.test_case_id == case_id)).all()
