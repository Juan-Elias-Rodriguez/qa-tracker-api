from typing import Annotated

from pydantic import BaseModel, StringConstraints

from app.models import Priority, RunResult


class CaseCreate(BaseModel):
    title: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=200)]
    steps: str = ""
    expected_result: str = ""
    priority: Priority = Priority.medium


class RunCreate(BaseModel):
    result: RunResult
    notes: str = ""
