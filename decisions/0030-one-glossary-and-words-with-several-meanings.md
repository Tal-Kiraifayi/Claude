# 0030. One glossary, and a rule for words that have several meanings

- Status: Accepted (owner, 2027-01-01, on a card: "Yes, all of it (Recommended)": "Merges after review. It's opened when needed, so sessions don't get slower. Undo: one revert." The card gave the rule word for word, the five meanings of PO with their cues, and that bare "the PO" becomes "orchestrator" in new text while old text stays)
- Date: 2027-01-01
- Decider: owner

(0027, 0028 and 0029 are taken on other branches.)

## Context

SOP section 2 allows a local term only as an alias in a glossary. The only glossary was section 19 of the TPM SOP, for that one page, and several words carry more than one meaning: PO, card, gate, plan, scope, check, evidence, orchestrator, CaaS. A first draft forbade such words without a qualifier. The owner decided otherwise:

1. **PO**, typed: "All three definitions are valid, and they usually have immediate context with it that will indicate which meaning. Specifically, prime orchestrators, usually you're not referring to something as PO for prime orchestrator. You're going to be saying PO Winter Queen, or you're going to say PO node. And when you're using it in that fashion, the ontology actually will hint at the meaning in the text. So what we should do is look at this particular case, make an SOP around it, and then apply it to our ontology project glossary and such too." The three: prime orchestrator, any orchestrator session, Scrum's Product Owner. The two forms the answer names, "PO <name>" and "PO node", mean two things more, an orchestrator instance and a computer, so the glossary has five rows.
2. **CaaS**, on a card: "Official term: process configuration repository, with CaaS as its short name. The homelab one is always called homelab CaaS. No repository gets renamed."
3. **Home**, on a card, "Standards repository": "One public page that every agent and project can use, including Codex. Each CaaS only lists its own nicknames and points there."

### How PO is really used

`git grep` on 2027-01-01, this repository and the private role repository, every file, whole word "PO" (Fact: the counts. The meaning of the bare uses is our reading of every one in the live rule pages and about half of the rest):

| What stands beside it | Role repository | This repository | Means |
|---|---|---|---|
| A name ("PO <name>") | 704 | 0 | That orchestrator instance |
| "session" | 30 | 3 | Any orchestrator session |
| "node" | 10 | 0 | A computer that hosts such sessions |
| Another noun (hook, signature, role) | 20 | 0 | The orchestrator's |
| Nothing: "the PO", "a PO", "PO's" | 354 | 2 | Any orchestrator session in every use read; "PO is" here explains the word |
| **All** | **1,118** | **5** | |

- "PO" for Product Owner: none found. This repository writes "Product Owner" out, and so does the Scrum Guide.
- So a verb is no cue: the one "PO decided" in the records is an orchestrator's decision.

### Is a cue in the same sentence enough?

Tested on the live rule pages of both repositories, with rough search patterns (Estimate; plurals included):

| Word | Uses | No cue in the sentence | Typical case without one |
|---|---|---|---|
| PO | 212 | 70 (33%) | "the PO starts them" |
| card | 160 | 36 (23%) | "Each card holds or points to" (a launch card) |
| gate | 62 | 21 (34%) | "An item has no gate yet" (the owner's go) |

The sentence is the right unit: most uses pass, and those that fail are the ones a new reader stumbles on. Some failures were table cells and headings whose row or column names the meaning, so the rule counts that as a cue.

## Options considered

1. **One entry per meaning, each with a context cue; exact terms where authority or a script depends on them.** Chosen.
2. **No shared word without its qualifier.** Not chosen: the owner's answer 1.
3. **One meaning per word, and rename the rest.** Not chosen: the three meanings of PO the owner named are valid, and renaming would touch signatures and records.
4. **Let the page or repository set the meaning.** Not chosen alone: text is quoted and copied between repositories, and the owner named the immediate context.
5. **A formal ontology language (OWL, with RDF tooling).** Not chosen: nothing here needs automatic reasoning, and it would add a language that one owner has to maintain.
6. **A graph store.** Not chosen: about 70 rows fit in a table that every agent can read and search. Revisit when a regular question needs joins that a script can't do.

## Decision

- `standards/glossary.md` is the only page that defines our terms. Its section 1 holds the rule, section 2 the words with several meanings and their cues, section 3 the terms.
- Section 19 of the TPM SOP moves there and becomes a pointer.
- The SOP's index gets one row for it. To keep that page from growing, two repeats go: principle 0 no longer repeats the event that the index names, and section 7 no longer repeats section 2's rule on the alignment table.
- Bare "PO": in old text, read "orchestrator session"; in new and changed text, write "orchestrator".

## Alignment

| Element | Standard and term | Disposition | Reason |
|---|---|---|---|
| One entry per meaning | Concept orientation; homonymy and polysemy (ISO 704, ISO 1087) | Adopt | ISO texts not opened; see below |
| Exact term and shared word | SKOS preferred and alternative labels. A concept has at most one preferred label per language (S14). The Primer recommends that no two concepts of a scheme share one, and says that the data model doesn't enforce it | Adopt | So "PO" is an alternative label on each of its meanings and the preferred label of none |
| A table in Markdown | SKOS in RDF | Deviate | Readers are people and agents with a text search; no tool here reads RDF. Risk: no validator. Revisit if another tool must import the terms |
| Context cue | Collocation; "one sense per collocation" (Yarowsky, 1993: 90 to 99% accuracy for two-way ambiguities) | Adapt | Used as a rule for writers, not as an algorithm. His test texts were general English |
| Meaning set by context | Ubiquitous language, bounded context (Evans, *DDD Reference*): context is "the setting in which a word or statement appears that determines its meaning" | Adapt | Our unit is the sentence, not the model's boundary |
| One numbered row per meaning | Numbered senses (lexicography) | Adapt | Rows by exact term, without numbers |
| Aliases in the overlay | Tailoring (ITIL 4) | Adopt | As the overlay already works |

## Consequences

- A reader looks a term up in one place. A project page that defines a shared term again is a defect.
- Rule pages keep their wording until they are changed for another reason; nothing is renamed.
- Installed copies of the `team-method` plugin reach the glossary through a link.
- Left for their own changes: a check on changed lines, the projects' alias tables, rules for approval records and for identifiers.

## Measures

| Measure | Source | Baseline | Target |
|---|---|---|---|
| Shared words used outside their cue, in changed lines | The reviewer's count at each release review, until a script does it | Not measured; whole pages: the table above | Falling; 0 in permissions, scopes and questions to the owner |
| Words in the always-loaded page (`wc -w`) | The file | 1,322 | No more than 1,322 (now 1,318) |

**Undo:** revert the commit. Section 19 comes back, and no record or other page depends on the glossary.

## Not verified

- ISO 704:2022 and ISO 1087:2019: the publisher's pages refused the request, so their wording is not used. That they treat homonymy and polysemy concept by concept is from memory.
- Evans' 2004 book and dictionary makers' guides were not read; the *DDD Reference* (2015), SKOS Reference and Primer and Yarowsky's abstract were.
- The ITIL, ISO/IEC 27001, PROV, clustering and ODRL names in the glossary's section 3 that did not come from the TPM SOP are from memory or earlier research, not checked again.
