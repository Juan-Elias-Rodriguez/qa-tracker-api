from fastapi import APIRouter, HTTPException
from sqlmodel import select

from app.database import SessionDep
from app.models import Bug, BugStatus, RunResult, TestRun
from app.schemas import BugCreate, BugUpdate

router = APIRouter(tags=["bugs"])


@router.post("/runs/{run_id}/bugs", response_model=Bug, status_code=201)
def create_bug(run_id: int, data: BugCreate, session: SessionDep):
    run = session.get(TestRun, run_id)
    if run is None:
        raise HTTPException(status_code=404, detail="Test run not found")
    if run.result != RunResult.failed:
        raise HTTPException(status_code=400, detail="Bugs can only be created from a failed run")
    bug = Bug(test_run_id=run_id, **data.model_dump())
    session.add(bug)
    session.commit()
    session.refresh(bug)
    return bug


@router.get("/bugs", response_model=list[Bug])
def list_bugs(session: SessionDep, status: BugStatus | None = None):
    query = select(Bug)
    if status is not None:
        query = query.where(Bug.status == status)
    return session.exec(query).all()


@router.patch("/bugs/{bug_id}", response_model=Bug)
def update_bug(bug_id: int, data: BugUpdate, session: SessionDep):
    bug = session.get(Bug, bug_id)
    if bug is None:
        raise HTTPException(status_code=404, detail="Bug not found")
    bug.status = data.status
    session.add(bug)
    session.commit()
    session.refresh(bug)
    return bug
