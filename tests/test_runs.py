CASE = {"title": "Registro de usuario", "priority": "medium"}


def make_case(client):
    return client.post("/cases", json=CASE).json()["id"]


def test_create_run_returns_201_for_each_valid_result(client):
    case_id = make_case(client)

    for result in ("passed", "failed", "blocked"):
        response = client.post(f"/cases/{case_id}/runs", json={"result": result})

        assert response.status_code == 201
        assert response.json()["result"] == result
        assert response.json()["test_case_id"] == case_id


def test_create_run_with_invalid_result_returns_422(client):
    case_id = make_case(client)

    response = client.post(f"/cases/{case_id}/runs", json={"result": "skipped"})

    assert response.status_code == 422


def test_create_run_without_result_returns_422(client):
    case_id = make_case(client)

    assert client.post(f"/cases/{case_id}/runs", json={}).status_code == 422


def test_create_run_on_missing_case_returns_404(client):
    response = client.post("/cases/999/runs", json={"result": "passed"})

    assert response.status_code == 404


def test_list_runs_returns_only_runs_of_that_case(client):
    first = make_case(client)
    second = make_case(client)
    client.post(f"/cases/{first}/runs", json={"result": "passed"})
    client.post(f"/cases/{second}/runs", json={"result": "failed"})

    runs = client.get(f"/cases/{first}/runs").json()

    assert len(runs) == 1
    assert runs[0]["result"] == "passed"


def test_list_runs_on_missing_case_returns_404(client):
    assert client.get("/cases/999/runs").status_code == 404
