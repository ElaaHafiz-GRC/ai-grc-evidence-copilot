import re, math
from collections import Counter, defaultdict

title = "GRC evidence copilot"
accent = "#5d4194"
forms = {
    "Evidence": {
        "Name": "text",
        "Owner": "text",
        "Control": "text",
        "Excerpt": "memo",
        "Review": ["Pending", "Approved", "Rejected"],
    }
}
seed = [
    ("Evidence", n, o, c, t, s)
    for n, o, c, t, s in [
        (
            "Identity standard",
            "Identity",
            "CC6.1",
            "Privileged access requires manager approval. Administrators use hardware keys for MFA.",
            "Approved",
        ),
        (
            "Operations handbook",
            "Resilience",
            "A1.3",
            "Backup recovery exercises occur quarterly. Restore logs are retained for twelve months.",
            "Approved",
        ),
        (
            "Access review minutes",
            "Identity",
            "CC6.1",
            "Privileged access is reviewed quarterly by application owners.",
            "Approved",
        ),
        (
            "Vendor policy",
            "Procurement",
            "CC9.2",
            "Annual supplier assessments require a current assurance letter.",
            "Approved",
        ),
        (
            "Proposed retention change",
            "Privacy",
            "CC6.5",
            "Deletion occurs after 90 days.",
            "Pending",
        ),
        (
            "Superseded standard",
            "Operations",
            "A1.3",
            "Backup recovery exercises occur annually.",
            "Rejected",
        ),
    ]
]


def analyze(rows):
    for x in rows:
        a = x["data"]
        x.update(
            label=a["Review"],
            score={"Pending": 100, "Approved": 0, "Rejected": 20}[a["Review"]],
            note=a["Control"] + " · Source #" + str(x["id"]),
        )
    return {
        "Approved excerpts": sum(x["label"] == "Approved" for x in rows),
        "Mapped controls": len({x["data"]["Control"] for x in rows}),
        "Awaiting review": sum(x["label"] == "Pending" for x in rows),
        "Excluded sources": sum(x["label"] != "Approved" for x in rows),
    }


def literal(rows, q):
    term = q.strip().casefold()
    if not term:
        return []
    hits = []
    for x in rows:
        a = x["data"]
        score = sum(
            field.casefold().count(term)
            for field in (a["Name"], a["Control"], a["Excerpt"])
        )
        if score:
            hits.append((x["id"], score))
    return sorted(hits, key=lambda pair: (-pair[1], pair[0]))


def tokens(s):
    return [
        t
        for t in re.findall(r"[a-z0-9]+(?:[.][0-9]+)?", s.casefold())
        if t
        not in "a an and the of on in from with about to for do does did are is was were who what how where when which our we by can show tell me often please".split()
    ]


def ask(rows, q):
    def result(text, ids=None):
        return dict(text=text, ids=ids or [])

    if not q.strip():
        return result(
            "Try “privileged access” or “literal:approval”. Only approved sources are searched."
        )
    docs = [x for x in rows if x["data"]["Review"] == "Approved"]
    if q.casefold().startswith("literal:"):
        hits = literal(docs, q[8:])[:5]
        if hits:
            return result(
                "Literal matches · "
                + ", ".join(f"#{i} ({n} occurrences)" for i, n in hits),
                [i for i, n in hits],
            )
    words = set(tokens(q))
    missing = result("Insufficient approved evidence. No supported passage found.")
    if not words or q.casefold().startswith("literal:"):
        return missing
    # Multinomial naive Bayes trained locally per control on approved text.
    model = defaultdict(Counter)
    vocab = set()
    for x in docs:
        a = x["data"]
        training = tokens(a["Excerpt"])
        model[a["Control"]].update(training)
        vocab.update(training)
    if not words <= vocab:
        return missing
    weights = {
        c: sum(math.log((counts[w] + 1) / (counts.total() + len(vocab))) for w in words)
        for c, counts in model.items()
    }
    matches = []
    for x in docs:
        a = x["data"]
        for j, s in enumerate(re.split(r"(?<=[.!?])\s+|\n+", a["Excerpt"]), 1):
            ts = tokens(s)
            if words <= set(ts):
                matches.append(
                    (
                        weights[a["Control"]]
                        + sum(ts.count(w) for w in words) / len(ts),
                        x["id"],
                        j,
                        a["Control"],
                        s,
                    )
                )
    if not matches:
        return missing
    hits = sorted(matches, key=lambda m: (-m[0], m[1], m[2]))[:3]
    return result(
        "Relevant passages · "
        + "  ".join(f"“{s}” [#{i} §{j}, {c}]" for _, i, j, c, s in hits),
        list(dict.fromkeys(m[1] for m in hits)),
    )
