from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Department, Employee
from app.schemas import DepartmentCreate, DepartmentTreeNode, EmployeeRead


class DepartmentNotFoundError(Exception):
    pass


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


async def get_department_tree(
    session: AsyncSession,
    department_id: int,
    depth: int,
    include_employees: bool,
) -> DepartmentTreeNode:
    root = await session.scalar(select(Department).where(Department.id == department_id))
    if root is None:
        raise DepartmentNotFoundError

    async def build_node(dep: Department, level: int) -> DepartmentTreeNode:
        employees: list[EmployeeRead] = []
        if include_employees:
            employee_rows = (
                await session.scalars(
                    select(Employee)
                    .where(Employee.department_id == dep.id)
                    .order_by(Employee.created_at.asc())
                )
            ).all()
            employees = [EmployeeRead.model_validate(e) for e in employee_rows]

        children_nodes: list[DepartmentTreeNode] = []
        if level < depth:
            child_rows = (
                await session.scalars(
                    select(Department)
                    .where(Department.parent_id == dep.id)
                    .order_by(Department.created_at.asc())
                )
            ).all()
            for child in child_rows:
                children_nodes.append(await build_node(child, level + 1))

        return DepartmentTreeNode(
            id=dep.id,
            name=dep.name,
            parent_id=dep.parent_id,
            created_at=dep.created_at,
            employees=employees,
            children=children_nodes,
        )

    return await build_node(root, 0)
