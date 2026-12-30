def test_docs_page_is_available(client):
    assert client.get("/docs").status_code == 200


def test_openapi_lists_the_core_endpoints(client):
    paths = client.get("/openapi.json").json()["paths"]

    assert "/cases" in paths
    assert "/cases/{case_id}/runs" in paths
    assert "/runs/{run_id}/bugs" in paths
    assert "/bugs" in paths
