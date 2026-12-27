import { useState } from "react";
import {
  Shell,
  useLab,
  Input,
  Choose,
  Facts,
  Badge,
  Queue,
  Props,
} from "./lab";
import { library, retrieve } from "./retrieval";
export default function Evidence(p: Props) {
  const lab = useLab(1),
    [q, Q] = useState(""),
    [history, H] = useState(["privileged access"]),
    [page, P] = useState("Search"),
    [asOf, D] = useState("2026-12-31");
  const docs = library(p.rows, asOf);
  const last = history[0],
    r = retrieve(docs, last);
  const doc = docs.find((z) => z.id === lab.id) || docs[0];
  const record = {
    Question: last,
    Outcome: r.status,
    "As of": asOf,
    Recommendation: r.message,
    Method: "Local lexical passage ranking. No generation.",
    Sources:
      r.hits
        .map(
          (h) =>
            "#" +
            h.doc.id +
            " §" +
            h.section +
            " " +
            h.doc.name +
            " / " +
            h.doc.control +
            " / " +
            h.text,
        )
        .join(" | ") || "No qualified passage",
    Conflict: r.conflicts.join(" | ") || "No structured contradiction found",
    Disposition: lab.get(last).action || "Human review required",
  };
  function search(value: string) {
    if (!value.trim()) return lab.fail("Enter a search phrase.");
    const next = retrieve(docs, value);
    H((old) => [value.trim(), ...old].slice(0, 10));
    Q("");
    P("Search");
    if (next.hits.length) lab.select(next.hits[0].doc.id);
    lab.fail("");
  }
  const eligible = docs.filter((d) => d.status === "Approved");
  return (
    <Shell
      {...p}
      lab={lab}
      record={record}
      area="evidence"
      title="Evidence research desk"
      report="Evidence review memorandum"
      guide="Ask about payroll encryption. Inspect a citation, then search payroll log retention to expose conflicting policies. Try fraud insurance to see abstention. In local Registers import a synthetic PDF and approve it separately."
    >
      <div className="research">
        <article className="ask3">
          <strong>LOCAL RETRIEVAL · NO GENERATIVE MODEL</strong>
          <form
            onSubmit={(e) => {
              e.preventDefault();
              search(q);
            }}
          >
            <input
              aria-label="Search evidence"
              value={q}
              maxLength={220}
              onChange={(e) => Q(e.target.value)}
              placeholder="Which controls protect payroll encryption?"
            />
            <button className="go">Search passages</button>
          </form>
          <div className="tools3">
            {[
              "Payroll encryption",
              "Payroll log retention",
              "Fraud insurance",
            ].map((t) => (
              <button key={t} onClick={() => search(t)}>
                {t}
              </button>
            ))}
          </div>
        </article>
        <nav className="labnav">
          {["Search", "Library", "History"].map((s) => (
            <button key={s} aria-pressed={s === page} onClick={() => P(s)}>
              {s}
            </button>
          ))}
        </nav>
        <div className="split">
          <div className="stack">
            {page === "Search" ? (
              <article>
                <section>
                  <h2>{last}</h2>
                  <Badge text={r.status} />
                </section>
                <p role="status">{r.message}</p>
                {r.conflicts.map((t) => (
                  <div key={t} className="notice">
                    {t}
                  </div>
                ))}
                {r.hits.map((h, i) => (
                  <button
                    className="passage"
                    key={i}
                    aria-pressed={doc.id === h.doc.id}
                    onClick={() => lab.select(h.doc.id)}
                  >
                    <strong>
                      #{h.doc.id} §{h.section} · {h.doc.control} ·{" "}
                      {h.score.toFixed(2)} pts
                    </strong>
                    <b>{h.doc.name}</b>
                    {h.text}
                  </button>
                ))}
                <div className="tools3">
                  {["Request evidence", "Escalate conflict", "Reviewed"].map(
                    (s) => (
                      <button
                        key={s}
                        disabled={s === "Reviewed" && r.status !== "Supported"}
                        onClick={() =>
                          lab.update(last, { action: s }, s + " / " + last)
                        }
                      >
                        {s}
                      </button>
                    ),
                  )}
                </div>
                <p>{record.Disposition}</p>
                <small>
                  All retained terms must match a single passage. Rarity and
                  passage length affect rank. Scores are not probabilities.
                  Confirm the source before use.
                </small>
              </article>
            ) : page === "History" ? (
              <article>
                <h2>Recent questions · current tab</h2>
                {history.map((h, i) => (
                  <button className="item" key={i} onClick={() => search(h)}>
                    {h}
                  </button>
                ))}
              </article>
            ) : (
              <Queue
                title="Documents"
                list={docs.map((d) => ({
                  ...d,
                  rank: d.id,
                  meta: d.control + " · " + d.owner,
                }))}
                id={doc.id}
                select={lab.select}
              />
            )}
          </div>
          <div className="stack">
            <article id="inspect" tabIndex={-1}>
              <section>
                <h2>Source inspector</h2>
                <Badge text={doc.status} />
              </section>
              <p className="lead">
                #{doc.id} · {doc.name}
              </p>
              <Facts
                data={{
                  Owner: doc.owner,
                  Control: doc.control,
                  "Valid through": doc.expires,
                }}
              />
              {doc.status === "Approved" ? (
                <div className="list3">
                  {doc.parts.map((s, i) => (
                    <p
                      key={i}
                      className={
                        r.hits.some(
                          (h) => h.doc.id === doc.id && h.section === i + 1,
                        )
                          ? "notice"
                          : ""
                      }
                    >
                      §{i + 1} {s}
                    </p>
                  ))}
                </div>
              ) : (
                <p>
                  Excluded from retrieval. Review the underlying source with the
                  owner.
                </p>
              )}
            </article>
            <article>
              <h2>
                {eligible.length} / {docs.length} eligible documents
              </h2>
              <Choose
                name="Freshness date"
                value={asOf}
                options={["2026-12-31", "2027-12-31", "2031-12-31"]}
                on={(s) => {
                  D(s);
                  lab.update("clock", { date: s }, "Check freshness " + s);
                }}
              />
              <p>
                Only approved, unexpired passages are ranked. The library
                includes 102 supplemental records. For imported local register
                documents the lab assumes validity through 2028. The register
                search retains its earlier ten-document baseline plus imports.
              </p>
            </article>
          </div>
        </div>
      </div>
    </Shell>
  );
}
