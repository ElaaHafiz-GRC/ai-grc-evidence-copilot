import domain as d


def docs():
    return [
        dict(id=i, data=dict(zip(d.forms[k], vals)))
        for i, (k, *vals) in enumerate(d.seed, 1)
    ]


def test_literal_signed():
    rows = [
        dict(id=i, data=dict(Name="ISO", Control="A", Excerpt=t))
        for i, t in [(1, "ISO"), (-1, "x"), (-2, "x")]
    ]
    assert d.literal(rows, " iso ") == [(1, 2), (-2, 1), (-1, 1)]


def test_abstain():
    for q in (
        "",
        "deletion",
        "backup annually",
        "privileged access lottery",
        "approval quarterly",
    ):
        assert not d.ask(docs(), q)["ids"]


def test_sources():
    r = d.ask(docs(), "privileged access")
    assert r["ids"] == [1, 3] and "#1 §1" in r["text"]
