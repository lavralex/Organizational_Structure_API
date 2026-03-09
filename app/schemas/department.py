from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.schemas.base import TrimmedStr200


class DepartmentCreate(BaseModel):
    name: TrimmedStr200
    parent_id: int | None = None


class DepartmentUpdate(BaseModel):
    name: TrimmedStr200 | None = None
    parent_id: int | None = None


class DepartmentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    parent_id: int | None
    created_at: datetime
