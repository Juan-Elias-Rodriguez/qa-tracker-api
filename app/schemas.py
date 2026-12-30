from pydantic import BaseModel, Field

from app.models import CaseStatus, Priority


class CaseCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    steps: str = ""
    expected_result: str = ""
    priority: Priority = Priority.medium
