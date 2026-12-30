from datetime import UTC, datetime
from enum import StrEnum

from sqlmodel import Field, SQLModel


class Priority(StrEnum):
    low = "low"
    medium = "medium"
    high = "high"


class CaseStatus(StrEnum):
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


class RunResult(StrEnum):
    passed = "passed"
    failed = "failed"
    blocked = "blocked"


class TestRun(SQLModel, table=True):
    __test__ = False

    id: int | None = Field(default=None, primary_key=True)
    test_case_id: int = Field(foreign_key="testcase.id", index=True)
    result: RunResult
    notes: str = ""
    executed_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
