from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.schemas.base import TrimmedStr200
from app.schemas.employee import EmployeeRead


class DepartmentCreate(BaseModel):
    name: TrimmedStr200
    parent_id: int | None = None


class DepartmentUpdate(BaseModel):
    name: TrimmedStr200 | None = None
    parent_id: int | None = None

    @model_validator(mode="after")
    def validate_not_empty(self) -> DepartmentUpdate:
        if self.name is None and self.parent_id is None:
            raise ValueError("At least one field must be provided")
        return self


class DepartmentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    parent_id: int | None
    created_at: datetime


class DepartmentTreeNode(DepartmentRead):
    employees: list[EmployeeRead] = Field(default_factory=list)
    children: list[DepartmentTreeNode] = Field(default_factory=list)
