from datetime import UTC, date, datetime
from types import SimpleNamespace

from app.api import departments as departments_api
from app.main import app
from app.schemas import DepartmentTreeNode, EmployeeRead
from app.services.departments import (
    DepartmentDeleteModeError,
    DepartmentNameConflictError,
    DepartmentNotFoundError,
    ParentDepartmentNotFoundError,
    ReassignTargetRequiredError,
)
from app.services.employees import EmployeeDepartmentNotFoundError
from fastapi.testclient import TestClient
from pytest import MonkeyPatch

client = TestClient(app)


def test_create_department_success(monkeypatch: MonkeyPatch) -> None:
    async def fake_create_department(session: object, payload: object) -> object:
        return SimpleNamespace(
            id=1,
            name="Engineering",
            parent_id=None,
            created_at=datetime.now(UTC),
        )

    monkeypatch.setattr(departments_api, "create_department", fake_create_department)

    response = client.post("/departments/", json={"name": "Engineering"})

    assert response.status_code == 201
    assert response.json()["name"] == "Engineering"


def test_create_department_parent_not_found(monkeypatch: MonkeyPatch) -> None:
    async def fake_create_department(session: object, payload: object) -> object:
        raise ParentDepartmentNotFoundError

    monkeypatch.setattr(departments_api, "create_department", fake_create_department)

    response = client.post("/departments/", json={"name": "Backend", "parent_id": 999})

    assert response.status_code == 404
    assert response.json()["detail"] == "Parent department not found"


def test_create_department_conflict(monkeypatch: MonkeyPatch) -> None:
    async def fake_create_department(session: object, payload: object) -> object:
        raise DepartmentNameConflictError

    monkeypatch.setattr(departments_api, "create_department", fake_create_department)

    response = client.post("/departments/", json={"name": "Engineering"})

    assert response.status_code == 409
    assert response.json()["detail"] == "Department name already exists within this parent"


def test_create_employee_success(monkeypatch: MonkeyPatch) -> None:
    async def fake_create_employee(session: object, department_id: int, payload: object) -> object:
        return SimpleNamespace(
            id=10,
            department_id=department_id,
            full_name="Ivan Petrov",
            position="Backend Developer",
            hired_at=date(2025, 6, 1),
            created_at=datetime.now(UTC),
        )

    monkeypatch.setattr(departments_api, "create_employee", fake_create_employee)

    response = client.post(
        "/departments/1/employees/",
        json={
            "full_name": "Ivan Petrov",
            "position": "Backend Developer",
            "hired_at": "2025-06-01",
        },
    )

    assert response.status_code == 201
    assert response.json()["department_id"] == 1


def test_create_employee_department_not_found(monkeypatch: MonkeyPatch) -> None:
    async def fake_create_employee(session: object, department_id: int, payload: object) -> object:
        raise EmployeeDepartmentNotFoundError

    monkeypatch.setattr(departments_api, "create_employee", fake_create_employee)

    response = client.post(
        "/departments/999/employees/",
        json={"full_name": "Ivan Petrov", "position": "Backend Developer"},
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Department not found"


def test_get_department_tree_success(monkeypatch: MonkeyPatch) -> None:
    async def fake_get_department_tree(
        session: object, department_id: int, depth: int, include_employees: bool
    ) -> DepartmentTreeNode:
        return DepartmentTreeNode(
            id=department_id,
            name="Engineering",
            parent_id=None,
            created_at=datetime.now(UTC),
            employees=[
                EmployeeRead(
                    id=1,
                    department_id=department_id,
                    full_name="Ivan Petrov",
                    position="Backend Developer",
                    hired_at=date(2025, 6, 1),
                    created_at=datetime.now(UTC),
                )
            ],
            children=[],
        )

    monkeypatch.setattr(departments_api, "get_department_tree", fake_get_department_tree)

    response = client.get("/departments/1?depth=2&include_employees=true")

    assert response.status_code == 200
    assert response.json()["id"] == 1
    assert len(response.json()["employees"]) == 1


def test_patch_department_empty_payload_validation() -> None:
    response = client.patch("/departments/1", json={})

    assert response.status_code == 422


def test_patch_department_not_found(monkeypatch: MonkeyPatch) -> None:
    async def fake_update_department(
        session: object, department_id: int, payload: object
    ) -> object:
        raise DepartmentNotFoundError

    monkeypatch.setattr(departments_api, "update_department", fake_update_department)

    response = client.patch("/departments/999", json={"name": "Updated"})

    assert response.status_code == 404
    assert response.json()["detail"] == "Department not found"


def test_delete_department_success(monkeypatch: MonkeyPatch) -> None:
    async def fake_delete_department(
        session: object, department_id: int, mode: str, reassign_to_department_id: int | None
    ) -> None:
        return None

    monkeypatch.setattr(departments_api, "delete_department", fake_delete_department)

    response = client.delete("/departments/1?mode=cascade")

    assert response.status_code == 204


def test_delete_department_invalid_mode(monkeypatch: MonkeyPatch) -> None:
    async def fake_delete_department(
        session: object, department_id: int, mode: str, reassign_to_department_id: int | None
    ) -> None:
        raise DepartmentDeleteModeError

    monkeypatch.setattr(departments_api, "delete_department", fake_delete_department)

    response = client.delete("/departments/1?mode=invalid")

    assert response.status_code == 400
    assert response.json()["detail"] == "Invalid mode. Use 'cascade' or 'reassign'"


def test_delete_department_reassign_target_required(monkeypatch: MonkeyPatch) -> None:
    async def fake_delete_department(
        session: object, department_id: int, mode: str, reassign_to_department_id: int | None
    ) -> None:
        raise ReassignTargetRequiredError

    monkeypatch.setattr(departments_api, "delete_department", fake_delete_department)

    response = client.delete("/departments/1?mode=reassign")

    assert response.status_code == 400
    assert response.json()["detail"] == "reassign_to_department_id is required when mode=reassign"
