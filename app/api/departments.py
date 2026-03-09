import logging

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_session
from app.schemas import (
    DepartmentCreate,
    DepartmentRead,
    DepartmentTreeNode,
    DepartmentUpdate,
    EmployeeCreate,
    EmployeeRead,
)
from app.services.departments import (
    DepartmentCycleError,
    DepartmentDeleteModeError,
    DepartmentNameConflictError,
    DepartmentNotFoundError,
    DepartmentSelfParentError,
    ParentDepartmentNotFoundError,
    ReassignTargetConflictError,
    ReassignTargetNotFoundError,
    ReassignTargetRequiredError,
    create_department,
    delete_department,
    get_department_tree,
    update_department,
)
from app.services.employees import EmployeeDepartmentNotFoundError, create_employee

router = APIRouter(prefix="/departments", tags=["departments"])
logger = logging.getLogger(__name__)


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
    logger.info("Create employee request: department_id=%s", department_id)
    try:
        employee = await create_employee(session, department_id, payload)
    except EmployeeDepartmentNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Department not found",
        ) from exc

    return EmployeeRead.model_validate(employee)


@router.get("/{department_id}", response_model=DepartmentTreeNode)
async def get_department_endpoint(
    department_id: int,
    depth: int = Query(default=1, ge=0, le=5),
    include_employees: bool = Query(default=True),
    session: AsyncSession = Depends(get_session),
) -> DepartmentTreeNode:
    logger.info(
        "Get department request: department_id=%s depth=%s include_employees=%s",
        department_id,
        depth,
        include_employees,
    )
    try:
        return await get_department_tree(
            session=session,
            department_id=department_id,
            depth=depth,
            include_employees=include_employees,
        )
    except DepartmentNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Department not found"
        ) from exc


@router.post("/", response_model=DepartmentRead, status_code=status.HTTP_201_CREATED)
async def create_department_endpoint(
    payload: DepartmentCreate,
    session: AsyncSession = Depends(get_session),
) -> DepartmentRead:
    logger.info("Create department request: parent_id=%s", payload.parent_id)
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


@router.patch("/{department_id}", response_model=DepartmentRead)
async def update_department_endpoint(
    department_id: int,
    payload: DepartmentUpdate,
    session: AsyncSession = Depends(get_session),
) -> DepartmentRead:
    logger.info("Update department request: department_id=%s", department_id)
    try:
        department = await update_department(session, department_id, payload)
    except DepartmentNotFoundError as exc:
        raise HTTPException(status_code=404, detail="Department not found") from exc
    except ParentDepartmentNotFoundError as exc:
        raise HTTPException(status_code=404, detail="Parent department not found") from exc
    except DepartmentSelfParentError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Department cannot be its own parent",
        ) from exc
    except DepartmentCycleError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Department move would create a cycle",
        ) from exc
    except DepartmentNameConflictError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Department name already exists within this parent",
        ) from exc

    return DepartmentRead.model_validate(department)


@router.delete("/{department_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_department_endpoint(
    department_id: int,
    mode: str = Query(default="cascade"),
    reassign_to_department_id: int | None = Query(default=None),
    session: AsyncSession = Depends(get_session),
) -> Response:
    logger.info(
        "Delete department request: department_id=%s mode=%s reassign_to_department_id=%s",
        department_id,
        mode,
        reassign_to_department_id,
    )
    try:
        await delete_department(
            session=session,
            department_id=department_id,
            mode=mode,
            reassign_to_department_id=reassign_to_department_id,
        )
    except DepartmentNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Department not found",
        ) from exc
    except ReassignTargetNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Reassign target department not found",
        ) from exc
    except DepartmentDeleteModeError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid mode. Use 'cascade' or 'reassign'",
        ) from exc
    except ReassignTargetRequiredError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="reassign_to_department_id is required when mode=reassign",
        ) from exc
    except ReassignTargetConflictError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Cannot reassign to the same department being deleted",
        ) from exc

    return Response(status_code=status.HTTP_204_NO_CONTENT)
