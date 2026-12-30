VALID_CASE = {
    "title": "Login con credenciales válidas",
    "steps": "1. Abrir login 2. Ingresar datos 3. Enviar",
    "expected_result": "El usuario ve su panel",
    "priority": "high",
}


def test_create_case_returns_201_with_id_and_draft_status(client):
    response = client.post("/cases", json=VALID_CASE)

    assert response.status_code == 201
    body = response.json()
    assert body["id"] == 1
    assert body["status"] == "draft"
    assert body["title"] == VALID_CASE["title"]


def test_create_case_with_empty_title_returns_422(client):
    response = client.post("/cases", json={**VALID_CASE, "title": ""})

    assert response.status_code == 422
    assert client.get("/cases").json() == []


def test_create_case_with_whitespace_title_returns_422(client):
    response = client.post("/cases", json={**VALID_CASE, "title": "   "})

    assert response.status_code == 422


def test_create_case_with_invalid_priority_returns_422(client):
    response = client.post("/cases", json={**VALID_CASE, "priority": "urgent"})

    assert response.status_code == 422


def test_get_case_by_id_returns_the_case(client):
    created = client.post("/cases", json=VALID_CASE).json()

    response = client.get(f"/cases/{created['id']}")

    assert response.status_code == 200
    assert response.json()["title"] == VALID_CASE["title"]


def test_get_missing_case_returns_404(client):
    assert client.get("/cases/999").status_code == 404


def test_list_cases_returns_all_created(client):
    client.post("/cases", json=VALID_CASE)
    client.post("/cases", json={**VALID_CASE, "title": "Logout"})

    assert len(client.get("/cases").json()) == 2


def test_update_case_changes_status(client):
    created = client.post("/cases", json=VALID_CASE).json()

    response = client.put(f"/cases/{created['id']}", json={**VALID_CASE, "status": "ready"})

    assert response.status_code == 200
    assert response.json()["status"] == "ready"


def test_delete_case_without_runs_returns_204(client):
    created = client.post("/cases", json=VALID_CASE).json()

    assert client.delete(f"/cases/{created['id']}").status_code == 204
    assert client.get(f"/cases/{created['id']}").status_code == 404


def test_delete_case_with_runs_returns_409(client):
    created = client.post("/cases", json=VALID_CASE).json()
    client.post(f"/cases/{created['id']}/runs", json={"result": "passed"})

    response = client.delete(f"/cases/{created['id']}")

    assert response.status_code == 409
    assert client.get(f"/cases/{created['id']}").status_code == 200


def test_delete_missing_case_returns_404(client):
    assert client.delete("/cases/999").status_code == 404


def test_update_missing_case_returns_404(client):
    assert client.put("/cases/999", json=VALID_CASE).status_code == 404
