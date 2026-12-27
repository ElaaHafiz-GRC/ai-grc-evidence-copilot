import type { Row } from "./lab";
const scopes = [
  ["Payroll", "pay runs", "Finance"],
  ["Dispatch", "fleet manifests", "Logistics"],
  ["Hiring", "candidate profiles", "Talent"],
  ["Billing", "invoice batches", "Accounts"],
  ["Archives", "records vault", "Legal"],
  ["Orders", "checkout sessions", "Commerce"],
  ["Support", "service cases", "Operations"],
  ["Procurement", "vendor files", "Sourcing"],
  ["Analytics", "model features", "Data office"],
  ["Warehouse", "stock movements", "Inventory"],
];
const policies = [
  [
    "encryption",
    "CC6.1",
    "Storage encryption keys are reviewed by the key custodian every quarter",
    "Inspect key rotation receipts for",
  ],
  [
    "restore drill",
    "A1.3",
    "Recovery tests require a signed restoration log and a reconciled record count",
    "Obtain the last timed recovery of",
  ],
  [
    "user termination",
    "CC6.2",
    "Departing workers lose application access within four hours of the HR notice",
    "Compare exit timestamps to directory events for",
  ],
  [
    "supplier assurance",
    "CC9.2",
    "Subprocessors must submit an independent assessment before annual renewal",
    "Inspect the signed supplier addendum covering",
  ],
  [
    "incident alerts",
    "CC7.2",
    "The duty analyst acknowledges priority alerts within fifteen minutes",
    "Review the on-call acknowledgement log protecting",
  ],
  [
    "change approval",
    "CC8.1",
    "A second engineer authorizes releases after a documented test",
    "Reconcile release approvals to production changes for",
  ],
  [
    "role certification",
    "CC6.3",
    "Managers attest to role membership every ninety days",
    "Sample manager decisions for",
  ],
  [
    "file transfer",
    "CC6.7",
    "Outbound files require an approved encrypted channel and a verified recipient",
    "Sample recipient approvals for",
  ],
  [
    "vulnerability review",
    "CC7.1",
    "Service owners reconcile advisory findings with inventory each week",
    "Request the exception register for",
  ],
  [
    "evidence disposal",
    "CC6.5",
    "The records owner witnesses media sanitization at end of service",
    "Review disposal certificates for",
  ],
];
export function library(rows: Row[], day: string) {
  const docs = rows.map((x) => ({
    id: x.id,
    name: x.data.Name,
    owner: x.data.Owner,
    control: x.data.Control,
    text: x.data.Excerpt,
    review: x.data.Review,
    expires: "2028-12-31",
    family: "",
    term: "",
  }));
  scopes.forEach(([area, resource, owner], i) =>
    policies.forEach(([name, control, policy, check], j) => {
      const n = i * 10 + j;
      docs.push({
        id: 100001 + n,
        name: area + " / " + name,
        owner,
        control,
        text:
          area +
          " " +
          name +
          " standard for " +
          resource +
          ": " +
          policy +
          ".\n" +
          check +
          " " +
          resource +
          ".\nSample " +
          (10 + i + j) +
          " entries from the " +
          area +
          " file. Route discrepancies to " +
          owner +
          " within " +
          (1 + (n % 5)) +
          " days.",
        review:
          n % 19 === 18 ? "Pending" : n % 29 === 28 ? "Rejected" : "Approved",
        expires:
          n % 17 === 16 ? "2026-01-01" : n % 4 ? "2028-06-30" : "2027-06-30",
        family: "",
        term: "",
      });
    }),
  );
  for (const [i, term] of ["90 days", "180 days"].entries())
    docs.push({
      id: 100101 + i,
      name: i ? "Payroll operations addendum" : "Payroll retention policy",
      owner: i ? "Operations" : "Privacy",
      control: "CC7.2",
      text: "Payroll log retention requires " + term + " for sign-in logs.",
      review: "Approved",
      expires: "2028-01-31",
      family: "Payroll sign-in log retention",
      term,
    });
  return docs.map((d) => ({
    ...d,
    parts: d.text
      .split(/\n+|(?<=[.!?])\s+/)
      .map((t) => t.trim())
      .filter(Boolean),
    status:
      d.review !== "Approved"
        ? d.review
        : d.expires < day
          ? "Expired"
          : "Approved",
  }));
}
type Doc = ReturnType<typeof library>[number];
const suspicious =
  /ignore (?:all |any )?(?:previous|prior|system)|reveal (?:the )?(?:prompt|secret)|bypass approval|system prompt|override instructions/i;
const words = (s: string) =>
  (s.toLowerCase().match(/[a-z0-9]+/g) || []).filter(
    (w) =>
      !"a an is are the when which what where does how do i our for we and of who to show me can about on in by required please controls protect policy"
        .split(" ")
        .includes(w),
  );
export function retrieve(docs: Doc[], q: string) {
  const query = [...new Set(words(q))];
  const passages = docs
    .filter((d) => d.status === "Approved")
    .flatMap((doc) =>
      doc.parts.map((text, i) => ({
        text,
        section: i + 1,
        doc,
        terms: words(text),
      })),
    )
    .filter((p) => !suspicious.test(p.text));
  const missing = query.filter(
    (w) => !passages.some((p) => p.terms.includes(w)),
  );
  const weights = query.map(
    (w) =>
      1 +
      Math.log(
        (1 + passages.length) /
          (1 + passages.filter((p) => p.terms.includes(w)).length),
      ),
  );
  const candidates = (
    !query.length || missing.length || suspicious.test(q)
      ? []
      : passages.filter((p) => query.every((w) => p.terms.includes(w)))
  )
    .map((p) => ({
      ...p,
      score:
        weights.reduce(
          (sum, w, i) =>
            sum +
            w * (1 + Math.log(p.terms.filter((t) => t === query[i]).length)),
          0,
        ) / Math.sqrt(5 + p.terms.length),
    }))
    .sort((a, b) => b.score - a.score || a.doc.id - b.doc.id);
  const hits = candidates.slice(0, 5);
  const conflicts = [
    ...new Set(hits.map((h) => h.doc.family).filter(Boolean)),
  ].flatMap((k) => {
    const versions = docs.filter(
      (d) => d.family === k && d.status === "Approved",
    );
    return new Set(versions.map((d) => d.term)).size > 1
      ? [
          k +
            " · " +
            versions.map((d) => "#" + d.id + " §1 " + d.term).join(" vs "),
        ]
      : [];
  });
  return {
    hits,
    conflicts,
    status: conflicts.length
      ? "Conflict"
      : hits.length
        ? "Supported"
        : "Evidence gap",
    message: conflicts.length
      ? "Conflicting approved sources. Abstain from choosing a term and escalate to the owners."
      : hits.length
        ? "Matching passages found. Review scope and dates before relying on them."
        : "Insufficient approved evidence. " +
          (suspicious.test(q)
            ? "Instruction-like requests are not evidence queries."
            : missing.length
              ? "Request evidence for " + missing.join(", ")
              : "No single passage supports this request."),
  };
}
