import time
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def unique_email():
    return f"user_{int(time.time() * 1000)}@test.com"


def get_token():
    response = client.post(
        "/api/auth/login",
        data={"username": "admin", "password": "admin123"},
    )
    return response.json()["access_token"]


def auth_headers():
    token = get_token()
    return {"Authorization": f"Bearer {token}"}


def test_create_employee():
    payload = {
        "name": "Test User",
        "email": unique_email(),
        "department": "QA",
        "role": "Tester"
    }

    response = client.post("/api/employees/", json=payload, headers=auth_headers())
    assert response.status_code == 201
    assert response.json()["email"] == payload["email"]


def test_duplicate_email():
    email = unique_email()

    payload = {
        "name": "Test",
        "email": email,
        "department": "QA",
        "role": "Tester"
    }

    # First create
    client.post("/api/employees/", json=payload, headers=auth_headers())

    # Second create should fail
    response = client.post("/api/employees/", json=payload, headers=auth_headers())
    assert response.status_code == 400


def test_list_employees():
    response = client.get("/api/employees/", headers=auth_headers())
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_delete_employee():
    payload = {
        "name": "Test User",
        "email": unique_email(),
        "department": "QA",
        "role": "Tester"
    }

    create_resp = client.post("/api/employees/", json=payload, headers=auth_headers())
    emp_id = create_resp.json()["id"]

    delete_resp = client.delete(f"/api/employees/{emp_id}", headers=auth_headers())
    assert delete_resp.status_code == 204


# Get Employee Tests
def test_get_employee_success():
    payload = {
        "name": "Test User",
        "email": unique_email(),
        "department": "Engineering",
        "role": "Developer"
    }

    create_resp = client.post("/api/employees/", json=payload, headers=auth_headers())
    emp_id = create_resp.json()["id"]

    response = client.get(f"/api/employees/{emp_id}", headers=auth_headers())
    assert response.status_code == 200
    assert response.json()["id"] == emp_id
    assert response.json()["email"] == payload["email"]
    assert response.json()["name"] == payload["name"]


def test_get_employee_not_found():
    response = client.get("/api/employees/99999", headers=auth_headers())
    assert response.status_code == 404
    assert "not found" in response.json()["detail"].lower()


# Update Employee Tests
def test_update_employee_success():
    payload = {
        "name": "Original Name",
        "email": unique_email(),
        "department": "HR",
        "role": "Manager"
    }

    create_resp = client.post("/api/employees/", json=payload, headers=auth_headers())
    emp_id = create_resp.json()["id"]

    update_payload = {
        "name": "Updated Name",
        "department": "Engineering",
        "role": "Senior Developer"
    }

    response = client.put(f"/api/employees/{emp_id}", json=update_payload, headers=auth_headers())
    assert response.status_code == 200
    assert response.json()["name"] == "Updated Name"
    assert response.json()["department"] == "Engineering"
    assert response.json()["role"] == "Senior Developer"
    assert response.json()["email"] == payload["email"]  # Email should not change


def test_update_employee_not_found():
    update_payload = {
        "name": "Updated Name",
        "department": "Engineering"
    }

    response = client.put("/api/employees/99999", json=update_payload, headers=auth_headers())
    assert response.status_code == 404
    assert "not found" in response.json()["detail"].lower()


def test_update_employee_partial():
    payload = {
        "name": "Original Name",
        "email": unique_email(),
        "department": "HR",
        "role": "Manager"
    }

    create_resp = client.post("/api/employees/", json=payload, headers=auth_headers())
    emp_id = create_resp.json()["id"]

    # Update only department
    update_payload = {
        "department": "Engineering"
    }

    response = client.put(f"/api/employees/{emp_id}", json=update_payload, headers=auth_headers())
    assert response.status_code == 200
    assert response.json()["department"] == "Engineering"
    assert response.json()["name"] == "Original Name"  # Should remain unchanged
    assert response.json()["role"] == "Manager"  # Should remain unchanged


# Filtering Tests
def test_filter_by_department():
    # Create employees in different departments
    dept1_payload = {
        "name": "HR Employee",
        "email": unique_email(),
        "department": "HR",
        "role": "Manager"
    }
    dept2_payload = {
        "name": "Engineering Employee",
        "email": unique_email(),
        "department": "Engineering",
        "role": "Developer"
    }

    client.post("/api/employees/", json=dept1_payload, headers=auth_headers())
    client.post("/api/employees/", json=dept2_payload, headers=auth_headers())

    # Filter by HR department
    response = client.get("/api/employees/?department=HR", headers=auth_headers())
    assert response.status_code == 200
    employees = response.json()
    assert isinstance(employees, list)
    # All returned employees should be in HR department
    for emp in employees:
        assert emp["department"] == "HR"


def test_filter_by_role():
    # Create employees with different roles
    role1_payload = {
        "name": "Manager Employee",
        "email": unique_email(),
        "department": "HR",
        "role": "Manager"
    }
    role2_payload = {
        "name": "Developer Employee",
        "email": unique_email(),
        "department": "Engineering",
        "role": "Developer"
    }

    client.post("/api/employees/", json=role1_payload, headers=auth_headers())
    client.post("/api/employees/", json=role2_payload, headers=auth_headers())

    # Filter by Manager role
    response = client.get("/api/employees/?role=Manager", headers=auth_headers())
    assert response.status_code == 200
    employees = response.json()
    assert isinstance(employees, list)
    # All returned employees should have Manager role
    for emp in employees:
        assert emp["role"] == "Manager"


def test_filter_by_department_and_role():
    # Create employees
    emp1_payload = {
        "name": "HR Manager",
        "email": unique_email(),
        "department": "HR",
        "role": "Manager"
    }
    emp2_payload = {
        "name": "HR Developer",
        "email": unique_email(),
        "department": "HR",
        "role": "Developer"
    }
    emp3_payload = {
        "name": "Engineering Manager",
        "email": unique_email(),
        "department": "Engineering",
        "role": "Manager"
    }

    client.post("/api/employees/", json=emp1_payload, headers=auth_headers())
    client.post("/api/employees/", json=emp2_payload, headers=auth_headers())
    client.post("/api/employees/", json=emp3_payload, headers=auth_headers())

    # Filter by HR department and Manager role
    response = client.get("/api/employees/?department=HR&role=Manager", headers=auth_headers())
    assert response.status_code == 200
    employees = response.json()
    assert isinstance(employees, list)
    # All returned employees should be in HR and have Manager role
    for emp in employees:
        assert emp["department"] == "HR"
        assert emp["role"] == "Manager"


# Pagination Tests
def test_pagination():
    # Create more than 10 employees to test pagination
    for i in range(15):
        payload = {
            "name": f"Employee {i}",
            "email": unique_email(),
            "department": "Test",
            "role": "Tester"
        }
        client.post("/api/employees/", json=payload, headers=auth_headers())

    # Get first page
    response_page1 = client.get("/api/employees/?page=1", headers=auth_headers())
    assert response_page1.status_code == 200
    page1_employees = response_page1.json()
    assert len(page1_employees) <= 10

    # Get second page
    response_page2 = client.get("/api/employees/?page=2", headers=auth_headers())
    assert response_page2.status_code == 200
    page2_employees = response_page2.json()
    assert isinstance(page2_employees, list)

    # Ensure pages are different (if there are more than 10 employees)
    if len(page1_employees) == 10:
        assert len(page2_employees) > 0


# Validation Tests
def test_create_employee_empty_name():
    payload = {
        "name": "",
        "email": unique_email(),
        "department": "QA",
        "role": "Tester"
    }

    response = client.post("/api/employees/", json=payload, headers=auth_headers())
    assert response.status_code == 422  # Validation error
    assert "name" in str(response.json()).lower() or "empty" in str(response.json()).lower()


def test_create_employee_whitespace_name():
    payload = {
        "name": "   ",
        "email": unique_email(),
        "department": "QA",
        "role": "Tester"
    }

    response = client.post("/api/employees/", json=payload, headers=auth_headers())
    assert response.status_code == 422  # Validation error
    assert "name" in str(response.json()).lower() or "empty" in str(response.json()).lower() or "whitespace" in str(response.json()).lower()


def test_update_employee_empty_name():
    payload = {
        "name": "Valid Name",
        "email": unique_email(),
        "department": "QA",
        "role": "Tester"
    }

    create_resp = client.post("/api/employees/", json=payload, headers=auth_headers())
    emp_id = create_resp.json()["id"]

    update_payload = {
        "name": ""
    }

    response = client.put(f"/api/employees/{emp_id}", json=update_payload, headers=auth_headers())
    assert response.status_code == 422  # Validation error
    assert "name" in str(response.json()).lower() or "empty" in str(response.json()).lower()


def test_update_employee_whitespace_name():
    payload = {
        "name": "Valid Name",
        "email": unique_email(),
        "department": "QA",
        "role": "Tester"
    }

    create_resp = client.post("/api/employees/", json=payload, headers=auth_headers())
    emp_id = create_resp.json()["id"]

    update_payload = {
        "name": "   "
    }

    response = client.put(f"/api/employees/{emp_id}", json=update_payload, headers=auth_headers())
    assert response.status_code == 422  # Validation error
    assert "name" in str(response.json()).lower() or "empty" in str(response.json()).lower() or "whitespace" in str(response.json()).lower()


def test_create_employee_invalid_email():
    payload = {
        "name": "Test User",
        "email": "invalid-email-format",
        "department": "QA",
        "role": "Tester"
    }

    response = client.post("/api/employees/", json=payload, headers=auth_headers())
    assert response.status_code == 422  # Validation error
    assert "email" in str(response.json()).lower()


# Authentication Tests
def test_unauthenticated_access():
    # Try to access employees endpoint without token
    response = client.get("/api/employees/")
    assert response.status_code == 401  # Unauthorized
    response_data = response.json()
    detail = response_data.get("detail", "").lower()
    assert "not authenticated" in detail or "unauthorized" in detail or "authentication" in detail or "token" in detail