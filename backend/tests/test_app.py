from fastapi.testclient import TestClient

from app.main import app


def test_health():
    resp = TestClient(app).get("/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


def test_recipe_crud_and_infer():
    client = TestClient(app)
    recipe = {
        "name": "HN front page",
        "url": "https://news.ycombinator.com",
        "container": "tr.athing",
        "fields": [{"name": "title", "selector": "td.title a", "attr": "text"}],
        "output": {"type": "json", "path": "out/hn.json"},
    }
    created = client.post("/api/recipes", json=recipe).json()
    assert "id" in created

    listed = client.get("/api/recipes").json()
    assert any(r["id"] == created["id"] for r in listed)

    infer = client.post(
        "/api/recipes/infer",
        json={
            "target_path": [
                {"tag": "body", "classList": [], "children": []},
                {
                    "tag": "div",
                    "classList": ["list"],
                    "children": [
                        {"tag": "div", "classList": ["row"]},
                        {"tag": "div", "classList": ["row"]},
                    ],
                },
                {"tag": "div", "classList": ["row"], "children": [{"tag": "a", "classList": ["t"]}]},
                {"tag": "a", "classList": ["t"]},
            ]
        },
    ).json()
    assert infer["css"] == "div.list > div.row > a.t"
