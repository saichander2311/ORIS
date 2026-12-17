def test_create_department(client, auth_headers):
    response = client.post(
        "/departments",
        json={
            "dept_id": 9999,
            "dept_name": "Test Department",
            "dept_head": "Test Head",
            "hr_head": "Test HR"
        },
        headers=auth_headers
    )

    assert response.status_code == 200

    data = response.json()

    assert "message" in data
    assert "department" in data

    department = data["department"]

    assert department["dept_id"] == 9999
    assert department["dept_name"] == "Test Department"
    assert department["dept_head"] == "Test Head"
    assert department["hr_head"] == "Test HR"


def test_get_departments(client, auth_headers):
    response = client.get(
        "/departments",
        headers=auth_headers
    )

    assert response.status_code == 200

    data = response.json()

    assert "message" in data
    assert "departments" in data

    departments = data["departments"]

    assert isinstance(departments, list)


def test_get_departments(client, auth_headers):
    response = client.get(
        "/departments",
        headers=auth_headers
    )

    assert response.status_code == 200

    data = response.json()

    assert "departments" in data

    departments = data["departments"]

    assert isinstance(departments, list)
    assert len(departments) > 0

    assert departments[0]["dept_name"] == "Test Department"
    assert departments[0]["dept_head"] == "Test Head"
    assert departments[0]["dept_id"] == 9999
    assert departments[0]["hr_head"] == "Test HR"
    
def test_get_department(client, auth_headers):
    response = client.get(
        "/departments/9999",
        headers=auth_headers
    )

    assert response.status_code == 200

    data = response.json()

    assert data["dept_id"] == 9999
    assert data["dept_name"] == "Test Department"
    assert data["dept_head"] == "Test Head"
    assert data["hr_head"] == "Test HR"
    
    
def test_update_department(client, auth_headers):
    response = client.put(
        "/departments/9999",
        json={
            "dept_name": "Updated Department",
            "dept_head": "Updated Head",
            "hr_head": "Updated HR"
        },
        headers=auth_headers
    )

    assert response.status_code == 200

    data = response.json()

    assert "message" in data
    assert "department" in data

    department = data["department"]

    assert department["dept_name"] == "Updated Department"
    assert department["dept_head"] == "Updated Head"
    assert department["hr_head"] == "Updated HR"


def test_delete_department(client, auth_headers):
    response = client.delete(
        "/departments/9999",
        headers=auth_headers
    )

    assert response.status_code == 200


def test_department_without_token(client):
    response = client.get(
        "/departments"
    )

    assert response.status_code == 401