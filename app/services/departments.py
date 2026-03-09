from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Department
from app.schemas import DepartmentCreate


class ParentDepartmentNotFoundError(Exception):
    pass


class DepartmentNameConflictError(Exception):
    pass


async def create_department(
    session: AsyncSession,
    payload: DepartmentCreate,
) -> Department:
    if payload.parent_id is not None:
        parent_exists = await session.scalar(
            select(Department.id).where(Department.id == payload.parent_id)
        )
        if parent_exists is None:
            raise ParentDepartmentNotFoundError

    name_conflict_stmt = select(Department.id).where(Department.name == payload.name)
    if payload.parent_id is None:
        name_conflict_stmt = name_conflict_stmt.where(Department.parent_id.is_(None))
    else:
        name_conflict_stmt = name_conflict_stmt.where(Department.parent_id == payload.parent_id)

    name_conflict = await session.scalar(name_conflict_stmt)
    if name_conflict is not None:
        raise DepartmentNameConflictError

    department = Department(name=payload.name, parent_id=payload.parent_id)
    session.add(department)

    try:
        await session.commit()
    except IntegrityError as exc:
        await session.rollback()
        if "uq_departments_parent_id_name" in str(exc.orig):
            raise DepartmentNameConflictError from exc
        raise

    await session.refresh(department)
    return department
