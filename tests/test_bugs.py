BUG = {"title": "El botón Enviar no responde", "severity": "major"}


def make_run(client, result):
    case_id = client.post("/cases", json={"title": "Formulario de contacto"}).json()["id"]
    return client.post(f"/cases/{case_id}/runs", json={"result": result}).json()["id"]


def test_create_bug_from_failed_run_returns_201(client):
    run_id = make_run(client, "failed")

    response = client.post(f"/runs/{run_id}/bugs", json=BUG)

    assert response.status_code == 201
    assert response.json()["status"] == "open"
    assert response.json()["test_run_id"] == run_id


def test_create_bug_from_passed_or_blocked_run_returns_400(client):
    for result in ("passed", "blocked"):
        run_id = make_run(client, result)

        assert client.post(f"/runs/{run_id}/bugs", json=BUG).status_code == 400


def test_create_bug_on_missing_run_returns_404(client):
    assert client.post("/runs/999/bugs", json=BUG).status_code == 404


def test_create_bug_with_blank_title_returns_422(client):
    run_id = make_run(client, "failed")

    assert client.post(f"/runs/{run_id}/bugs", json={**BUG, "title": "  "}).status_code == 422


def test_list_bugs_filters_by_status(client):
    run_id = make_run(client, "failed")
    first = client.post(f"/runs/{run_id}/bugs", json=BUG).json()
    client.post(f"/runs/{run_id}/bugs", json={**BUG, "title": "Otro bug"})
    client.patch(f"/bugs/{first['id']}", json={"status": "closed"})

    open_bugs = client.get("/bugs", params={"status": "open"}).json()

    assert len(open_bugs) == 1
    assert all(bug["status"] == "open" for bug in open_bugs)
    assert len(client.get("/bugs").json()) == 2


def test_list_bugs_with_invalid_status_returns_422(client):
    assert client.get("/bugs", params={"status": "pending"}).status_code == 422


def test_patch_bug_closes_it_and_get_reflects_the_change(client):
    run_id = make_run(client, "failed")
    bug = client.post(f"/runs/{run_id}/bugs", json=BUG).json()

    response = client.patch(f"/bugs/{bug['id']}", json={"status": "closed"})

    assert response.status_code == 200
    closed = client.get("/bugs", params={"status": "closed"}).json()
    assert [b["id"] for b in closed] == [bug["id"]]


def test_patch_bug_with_invalid_status_returns_422(client):
    run_id = make_run(client, "failed")
    bug = client.post(f"/runs/{run_id}/bugs", json=BUG).json()

    assert client.patch(f"/bugs/{bug['id']}", json={"status": "done"}).status_code == 422


def test_patch_missing_bug_returns_404(client):
    assert client.patch("/bugs/999", json={"status": "closed"}).status_code == 404
