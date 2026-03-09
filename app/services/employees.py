from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Department, Employee
from app.schemas import EmployeeCreate


class EmployeeDepartmentNotFoundError(Exception):
    pass


async def create_employee(
    session: AsyncSession,
    department_id: int,
    payload: EmployeeCreate,
) -> Employee:
    department_exists = await session.scalar(
        select(Department.id).where(Department.id == department_id)
    )
    if department_exists is None:
        raise EmployeeDepartmentNotFoundError

    employee = Employee(
        department_id=department_id,
        full_name=payload.full_name,
        position=payload.position,
        hired_at=payload.hired_at,
    )
    session.add(employee)
    await session.commit()
    await session.refresh(employee)
    return employee
