from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select

from app.database import get_session
from app.models import TestCase
from app.schemas import CaseCreate

router = APIRouter(prefix="/cases", tags=["cases"])


@router.post("", response_model=TestCase, status_code=201)
def create_case(data: CaseCreate, session: Session = Depends(get_session)):
    case = TestCase(**data.model_dump())
    session.add(case)
    session.commit()
    session.refresh(case)
    return case


@router.get("", response_model=list[TestCase])
def list_cases(session: Session = Depends(get_session)):
    return session.exec(select(TestCase)).all()


@router.get("/{case_id}", response_model=TestCase)
def get_case(case_id: int, session: Session = Depends(get_session)):
    case = session.get(TestCase, case_id)
    if case is None:
        raise HTTPException(status_code=404, detail="Test case not found")
    return case
