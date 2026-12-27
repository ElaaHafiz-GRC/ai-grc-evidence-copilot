import pytest
import domain as d
import server
from fastapi.testclient import TestClient


def sample():
    return [
        dict(id=i, version=1, kind=k, data=dict(zip(d.forms[k], vals, strict=True)))
        for i, (k, *vals) in enumerate(d.seed, 1)
    ]


def test_scope_and_drill():
    rows = sample()
    d.analyze(rows)
    for kind, n in {"Evidence": 10}.items():
        assert sum(x["kind"] == kind for x in rows) == n
    focus = d.insight(rows)
    assert any(b["ids"] for b in focus["buckets"])
    for b in focus["buckets"]:
        assert len(set(b["ids"])) <= b["total"]
        assert all(rows[i - 1]["kind"] == next(iter(d.forms)) for i in b["ids"])


def test_validation_and_reopen(tmp_path, monkeypatch):
    monkeypatch.setattr(server, "DB", str(tmp_path / "exercise.sqlite"))
    server.initialize()
    with TestClient(server.app, headers={"X-Lab": "1"}) as c:
        x = sample()[0]
        x["data"]["Name"] = "x" * 141
        assert c.post("/records", json=x).status_code == 422
        x["data"]["Name"] = "Retest exercise"
        assert c.post("/records", json=x).status_code == 200
    server.initialize()
    with TestClient(server.app) as c:
        item = c.get("/report").json()["rows"][0]
        assert (
            item["version"] == 2
            and len(item["history"]) == 2
            and item["data"]["Name"] == "Retest exercise"
        )


@pytest.mark.parametrize(
    "query,ids",
    [
        ("hardware keys", [1]),
        ("reviewed quarterly", [3]),
        ("current assurance", [4]),
        ("peer signoff", [7]),
        ("every morning", [8]),
        ("subcontractors", []),
        ("fixed calendar", []),
        ("fraud insurance", []),
    ],
)
def test_independent_reference_set(query, ids):
    answer = d.ask(sample(), query)
    assert answer["ids"] == ids
    assert ("Recommendation" if ids else "Request an approved source") in answer["text"]


def test_approval_reset(tmp_path, monkeypatch):
    monkeypatch.setattr(server, "DB", str(tmp_path / "intake.sqlite"))
    server.initialize()
    with TestClient(server.app, headers={"X-Lab": "1"}) as c:
        x = sample()[0]
        x["data"]["Excerpt"] = "A new retention timeline."
        assert c.post("/records", json=x).status_code == 200
        assert not c.get("/report?q=retention").json()["answer"]["ids"]
        x["version"] = 2
        assert c.post("/records", json=x).status_code == 200
        assert c.get("/report?q=retention").json()["answer"]["ids"] == [1]
