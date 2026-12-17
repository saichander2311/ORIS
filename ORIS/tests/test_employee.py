def test_create_employee(client, auth_headers):

    response = client.post(
        "/employees",
        json={
            "emp_id": 9999,
            "emp_name": "Test Employee",
            "designation": "Software Engineer",
            "dept_id": None,
            "salary": 50000
        },
        headers=auth_headers
    )

    assert response.status_code == 200

    data = response.json()

    assert "message" in data
    assert "employee" in data

    employee = data["employee"]

    assert employee["emp_id"] == 9999
    assert employee["emp_name"] == "Test Employee"
    assert employee["designation"] == "Software Engineer"


def test_get_employees(client, auth_headers):

    response = client.get(
        "/employees",
        headers=auth_headers
    )

    assert response.status_code == 200

    data = response.json()

    assert "message" in data
    assert "employees" in data

    employees = data["employees"]

    assert isinstance(employees, list)


def test_get_employee(client, auth_headers):

    response = client.get(
        "/employees/9999",
        headers=auth_headers
    )

    assert response.status_code == 200

    data = response.json()

    assert data["emp_id"] == 9999


def test_update_employee(client, auth_headers):

    response = client.put(
        "/employees/9999",
        json={
            "emp_name": "Updated Employee",
            "designation": "Senior Software Engineer",
            "dept_id": None,
            "salary": 60000
        },
        headers=auth_headers
    )

    assert response.status_code == 200

    data = response.json()

    assert "message" in data
    assert "employee" in data

    employee = data["employee"]

    assert employee["emp_name"] == "Updated Employee"
    assert employee["designation"] == (
        "Senior Software Engineer"
    )


def test_delete_employee(client, auth_headers):

    response = client.delete(
        "/employees/9999",
        headers=auth_headers
    )

    assert response.status_code == 200


def test_employee_without_token(client):

    response = client.get(
        "/employees"
    )

    assert response.status_code == 401