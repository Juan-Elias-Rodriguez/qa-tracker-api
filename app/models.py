from enum import Enum

from sqlmodel import Field, SQLModel


class Priority(str, Enum):
    low = "low"
    medium = "medium"
    high = "high"


class CaseStatus(str, Enum):
    draft = "draft"
    ready = "ready"
    deprecated = "deprecated"


class TestCase(SQLModel, table=True):
    __test__ = False  # evita que pytest lo tome como una clase de tests

    id: int | None = Field(default=None, primary_key=True)
    title: str = Field(min_length=1, max_length=200)
    steps: str = ""
    expected_result: str = ""
    priority: Priority = Priority.medium
    status: CaseStatus = CaseStatus.draft
