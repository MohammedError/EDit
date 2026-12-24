# Sources and the claims ledger

Read at stage 2 (evidence pack) and stage 7 (fact check). The rubric's gates ب1 (accuracy) and ب2 (internal truth)
rest on this page.

## Contents
1. Which sources count
2. What to record
3. The claims ledger
4. Internal documents
5. Pages that change or cannot be read

## 1. Which sources count

In order of preference:
1. Approved internal documents, for anything about the company (`docs/academy/production/internal-sources.md`).
2. Official primary sources: government agencies, regulators, standards bodies, and a vendor's own documentation for
   facts about its product.
3. Peer-reviewed research, preferably meta-analyses, for claims about how people learn or behave.
4. Recognised professional bodies, labelled as professional opinion.

Never: content farms, unsourced listicles, vendor marketing statistics, or a page the agent did not open. Search
results favour such pages; human testers at Anthropic found agents choosing them until told not to.

## 2. What to record

For every source: its own title, the publisher, the link, the date it was published or updated (or "no date shown"),
and the date it was read. The `sources` element of each lesson carries title, publisher, link and date in both
languages; always pass the dates explicitly.

## 3. The claims ledger

`sources.md` in the course's working folder ends with the ledger: one row per fact the course states.

| Claim | Where in the course | Source | Excerpt, word for word, at most two lines | Verdict |
|---|---|---|---|---|
| C1 | lesson and block | source number | the passage that supports it | supported, partly supported, unsupported, out of date |

- One row per fact, quoting the source's own words: verbatim per-fact notes keep facts far more reliably than a shared
  summary (Anthropic, agent memory, November 2026).
- A claim may say less than its source, never more. Rounded numbers are noted with the original figure.
- Unsupported, partly supported or out-of-date claims are fixed or removed before review.

## 4. Internal documents

- Only from `docs/private/internal-sources/`, registered in its index with a number, version, approver and date.
- The ledger names the document number and version and quotes the passage.
- No document, no claim: the course says nothing, or asks the employee to check with their manager.

## 5. Pages that change or cannot be read

- Vendor and product pages change. Say in the course that the information is as published when the course was
  prepared, record the date, and add the course to the register's review dates.
- Some sites refuse automated reading or sit behind a sign-in. Do not cite them from memory or from a search snippet:
  ask the owner for the document as a file.
