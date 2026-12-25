# Structured evidence and GEDCOM exchange

Choose one authoritative store for each kind of data. Use SQLite with foreign keys and transactions or versioned JSON with schema and reference validation. If neither is available, use the same fields in the [case templates](TEMPLATES.md) and label validation manual. This is a design contract for future implementations.

## Minimum fields

Use permanent project IDs. Record revision, created/updated time, responsible actor and SSN review status for each entity. Preserve raw text alongside normalized values. Unknown values are null with a reason. Never encode unknown dates as January 1.

| Entity | Fields beyond ID |
|---|---|
| Person | Name forms, external identifiers by provider and export, life status, identity decision, retired aliases |
| Relationship | Subject, type, object, direction, family grouping, dates, assertion ID |
| Event | Type, participants with roles, date text, interval, calendar, place ID, assertion IDs |
| Place | Recorded name, historic jurisdiction and period, modern equivalent, coordinates, precision, map source |
| Assertion | Subject, predicate, literal or linked object, question, grade, view, approval status, prior version |
| Source | Creator, title, series, custodian, type, underlying source ID, possible dependency group |
| Citation | Source ID, exact locator, provider, URL, access date, inspected representation, asset IDs |
| Evidence item | Assertion ID, citation ID, excerpt, informant, information quality, evidence type, supports/opposes/context, reasoning |
| Document | Original path, digest, provenance, derivative links, transcription, rights, review state |
| Question and hypothesis | Target IDs, alternatives, predictions, priority, status, next test |
| Search | Question, collection coverage, query, filters, pages examined, time, outcome, resume point |
| Conflict | Incompatible assertion IDs, competing explanations, resolution or open question |
| Decision and change | Base revision, old/new values, rationale, evidence IDs, reviewer, approval, time, rollback reference |

Every promoted assertion must resolve through evidence items to retrievable citations. Model many-to-many links. Preserve distinct informants even within one record. Link authorized DNA evidence to named profiles within the permitted scope.

## Worked example · invented training data

A register says “Person A, guardian of Person B.” Record one assertion that Person A was identified as guardian, with a pinpoint citation. Create a separate hypothesis that Person A was a biological parent. Mark the passage contextual for that question. Do not create a biological edge from this wording. Seek an appointment petition identifying the parents. If the index and scan both reproduce this register, assign one underlying source ID.

## GEDCOM round trip

1. Inventory declared GEDCOM version, encoding, producing program, individual and family pointers, events, multimedia, repository and source structures, notes, custom tags and extensions. Preserve original bytes subject to the SSN storage rules.
2. Build a crosswalk of project ID, export revision, provider ID, GEDCOM pointer, legacy ID if any and retired aliases. Pointers and array positions may change. Do not map by position or name alone.
3. Propose narrowly scoped edits. Preserve unknown tags, continuation lines, date qualifiers, relationship types, notes, media references and citations. Keep unsupported semantics in a private sidecar indexed by stable ID and report possible loss.
4. Export to a fresh path. Reimport into a separate working copy, preferably with a second compatible reader. Compare normalized facts, family links, aliases, citations, notes and assets against the planned delta. Explain any changed counts or fields.
5. Block promotion on identity drift or unexplained loss. Keep the mapping, patch, comparison and restored sample linked by ID. Isolate any SSN-bearing original. Research exports require a separate [SSN review](PRIVACY.md).
