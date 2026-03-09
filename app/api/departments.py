from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_session
from app.schemas import DepartmentCreate, DepartmentRead, EmployeeCreate, EmployeeRead
from app.services.departments import (
    DepartmentNameConflictError,
    ParentDepartmentNotFoundError,
    create_department,
)
from app.services.employees import DepartmentNotFoundError, create_employee

router = APIRouter(prefix="/departments", tags=["departments"])


@router.post(
    "/{department_id}/employees/",
    response_model=EmployeeRead,
    status_code=status.HTTP_201_CREATED,
)
async def create_employee_endpoint(
    department_id: int,
    payload: EmployeeCreate,
    session: AsyncSession = Depends(get_session),
) -> EmployeeRead:
    try:
        employee = await create_employee(session, department_id, payload)
    except DepartmentNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Department not found",
        ) from exc

    return EmployeeRead.model_validate(employee)


@router.post("/", response_model=DepartmentRead, status_code=status.HTTP_201_CREATED)
async def create_department_endpoint(
    payload: DepartmentCreate,
    session: AsyncSession = Depends(get_session),
) -> DepartmentRead:
    try:
        department = await create_department(session, payload)
    except ParentDepartmentNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Parent department not found",
        ) from exc
    except DepartmentNameConflictError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Department name already exists within this parent",
        ) from exc

    return DepartmentRead.model_validate(department)
