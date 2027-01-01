# 0032. Reuse before a new record

- Status: Accepted (owner, 2027-01-01, on a button, plan reuse-rule@2027-01-01: "Yes, add it")
- Date: 2027-01-01
- Decider: owner

## Context

A list of notices was designed as a second stored copy of a history that already held the same facts. Four review findings came from that: each was about keeping the two copies in step. Nothing in the design checklist asked whether an existing record already carried the facts.

## Decision

Disposition: **Adopt** the principle; **Adapt** it to stored records with one checklist line.

The owner's sentence, word for word: "Every new stored record, level set or identifier list names the closest existing one and says why it can't be read from there."

`design-standard.md`, section 10 carries it as one line citing C12. The answer is written in the design's standards alignment table, or on the record's own page.

## Alternatives

1. Leave it to review: not chosen; the four findings came through review, late.
2. A new section in the design standard: not chosen; one line does the work and keeps the page short.

## Standard

No duplication, Beck's rule 2 of simple design, as `clean-code-foundation.md` C12 records it. C12 says only "no duplication"; our reading of it is the DRY idea, that each fact has one place and other places read from it or derive from it. No new term is introduced, so the glossary is unchanged.

## Consequences

- A design that adds a record spends a sentence on the closest existing one; some reuse questions move from review to design.
- A reason such as "different lifetime" or "different owner" is a valid answer; the line asks for the answer, not for reuse.
- The always-loaded SOP page is unchanged, so the line is read only when a design is opened.

## Remediation plan

One revert: remove the line in section 10 and the index row, and mark this record Superseded. Nothing else depends on it.

## Measure

Review findings about a duplicated record, per release (source: the review records; baseline 4 in the one case above; target 0). Review at the next release review.
