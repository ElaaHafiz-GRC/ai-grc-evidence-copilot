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


def retrieve(rows, q):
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


def dashboard(title, caption, scope, group, flag, chart, series, guidance):
    buckets = {}
    for x in scope:
        k = group(x)
        item = buckets.setdefault(k, dict(name=k, ids=[], total=0))
        item["total"] += 1
        if flag(x):
            item["ids"].append(x["id"])
    return dict(
        title=title,
        caption=caption,
        buckets=sorted(buckets.values(), key=lambda b: -len(b["ids"])),
        chart=chart,
        series=series,
        guidance=guidance,
    )


questions = [
    "privileged access",
    "backup recovery",
    "deletion",
    "literal:approval",
    "restore logs",
    "fraud insurance",
]
seed.extend(
    [
        (
            "Evidence",
            "Release checklist",
            "Engineering",
            "CC8.1",
            "Production changes require peer signoff and rollback plans.",
            "Approved",
        ),
        (
            "Evidence",
            "Alert coverage",
            "Operations",
            "CC7.2",
            "Operations staff review alert exceptions every morning.",
            "Approved",
        ),
        (
            "Evidence",
            "Draft vendor addendum",
            "Sourcing",
            "CC9.2",
            "Subcontractors must notify the contract owner.",
            "Pending",
        ),
        (
            "Evidence",
            "Retired password memo",
            "IAM",
            "CC6.1",
            "Staff rotate passwords on a fixed calendar.",
            "Rejected",
        ),
    ]
)


def ask(rows, q):
    answer = retrieve(rows, q)
    if q.strip():
        if answer["ids"]:
            reason = (
                "The literal phrase occurs in approved fields."
                if q.casefold().startswith("literal:")
                else "All retained query terms occur together in each cited sentence."
            )
            answer["text"] += (
                " Recommendation: inspect the cited scope and effective date before relying on the passage. "
                + reason
            )
        else:
            vocabulary = set(
                tokens(
                    " ".join(
                        x["data"]["Excerpt"]
                        for x in rows
                        if x["data"]["Review"] == "Approved"
                    )
                )
            )
            absent = sorted(set(tokens(q)) - vocabulary)
            answer["text"] += (
                " Request an approved source covering "
                + (", ".join(absent) if absent else "the complete claim")
                + "."
            )
    return answer


def insight(rows):
    return dashboard(
        "Evidence review queue",
        "Excluded sources / mapped sources",
        rows,
        lambda x: x["data"]["Control"],
        lambda x: x["label"] != "Approved",
        "Source decisions",
        [
            (k, sum(x["label"] == k for x in rows))
            for k in ["Approved", "Pending", "Rejected"]
        ],
        "Check authority and freshness before approval. A missing passage requires a request for evidence, not a guess.",
    )
