from datetime import date, datetime

from pydantic import BaseModel, ConfigDict

from app.schemas.base import TrimmedStr200


class EmployeeCreate(BaseModel):
    full_name: TrimmedStr200
    position: TrimmedStr200
    hired_at: date | None = None


class EmployeeRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    department_id: int
    full_name: str
    position: str
    hired_at: date | None
    created_at: datetime
