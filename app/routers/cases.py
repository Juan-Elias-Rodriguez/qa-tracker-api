from fastapi import APIRouter, HTTPException
from sqlmodel import select

from app.database import SessionDep
from app.models import TestCase, TestRun
from app.schemas import CaseCreate, CaseUpdate

router = APIRouter(prefix="/cases", tags=["cases"])


@router.post("", response_model=TestCase, status_code=201)
def create_case(data: CaseCreate, session: SessionDep):
    case = TestCase(**data.model_dump())
    session.add(case)
    session.commit()
    session.refresh(case)
    return case


@router.get("", response_model=list[TestCase])
def list_cases(session: SessionDep):
    return session.exec(select(TestCase)).all()


@router.get("/{case_id}", response_model=TestCase)
def get_case(case_id: int, session: SessionDep):
    case = session.get(TestCase, case_id)
    if case is None:
        raise HTTPException(status_code=404, detail="Test case not found")
    return case


@router.put("/{case_id}", response_model=TestCase)
def update_case(case_id: int, data: CaseUpdate, session: SessionDep):
    case = session.get(TestCase, case_id)
    if case is None:
        raise HTTPException(status_code=404, detail="Test case not found")
    for field, value in data.model_dump().items():
        setattr(case, field, value)
    session.add(case)
    session.commit()
    session.refresh(case)
    return case


@router.delete("/{case_id}", status_code=204)
def delete_case(case_id: int, session: SessionDep):
    case = session.get(TestCase, case_id)
    if case is None:
        raise HTTPException(status_code=404, detail="Test case not found")
    has_runs = session.exec(select(TestRun).where(TestRun.test_case_id == case_id)).first()
    if has_runs is not None:
        raise HTTPException(status_code=409, detail="Test case has runs and cannot be deleted")
    session.delete(case)
    session.commit()
