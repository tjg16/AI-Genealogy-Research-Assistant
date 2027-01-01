# Natural-language requests

These are examples, not special syntax. Accept equivalent phrasing in the user's language. Use saved preferences and ask only about missing decisions.

| Request | Action |
|---|---|
| Check for skill updates | Run the official version checker, bypassing cache when explicitly requested, and report the installed and published versions without changing installation preferences. |
| Enable automatic skill updates | Save an explicit automatic-install preference for same-major stable releases; retain checksum, backup and local-edit safeguards. |
| Notify me about updates without installing | Save notify mode, retaining automatic startup checks. |
| Disable skill update checks | Save off mode; check again only on explicit request or after the user enables checks. |
| Start new research | Run the short starting interview and open a project card. |
| Follow an ancestor's journey | Open Migration and distinguish dated stops from travel assumptions. |
| Make a personal booklet | Build a printable account with places, relatives, sources and [historical context](EDITIONS.md). |
| Compare lifetimes and occupations | Show Family figures with sample sizes and overlapping lives. |
| Restore or repair a family photograph | Automatically use AI Photo Restoration Assistant via the [photograph workflow](DIGITAL_ARCHIVE.md). Verify one private JPG and its link to the master. |
| Match photos and reuse corrections | Review workshop candidates and preview saved rules after reconciling IDs. |
| Show who was living in a year | Refresh the atlas and open [Lifelines](EDITIONS.md) at that year. State which people lack dates. |
| Export a website | Prepare a password-protected private or restricted [edition](EDITIONS.md), inspect it locally and report the ZIP. |
| /frontier, /extend 6, /enrich, /exhaust | Select gaps or a specific research stage using the [branch planner](WORKFLOW.md). |
| /autopilot, /cleanup, /offline | Process bounded family groups, restrict work to review or use local evidence only. |
| /audit, /impact, /upgrade-citations | Check findings, dependent statements and original-source opportunities. |
| /rewind, /distill | Preview a branch review or draft a cited biography. |
| Check before sharing | Screen a separate publication copy and manually review private content. |
| /brief person P1 or /brief question Q1 | Compile a [reviewed brief](CASEWORK.md) by person, question, location or surname. |
| Check previous searches | Review journal coverage, exclusions, access holds and strategy totals before queuing another attempt. |
| Locate a year on a film | Use dated landmarks and verify the estimated page visually. |
| Compare hypotheses | Rank proposed tests by their different predictions, then evaluate the best surviving record. |
| Preview tree changes | Audit and stage the proposed working snapshot. Review before applying. |
| Resume research | Read the handoff, compare revisions, then continue the first unblocked task. |
| Research my ancestors | Establish the starting person and trace direct lines one verified link at a time. |
| Research this person | Resolve identity, build the timeline and identify missing evidence. |
| Find supporting documents | Prioritize original images, locators, permissible copies and checked text. |
| Verify the tree | Audit the baseline, sample citations and rank unsupported claims. |
| Resolve conflicts | Compare competing claims and seek evidence that could disprove each. |
| Find duplicates | Return candidate pairs and a comparison matrix without merging. |
| Research brick walls | Select a fresh discriminating test from the stalled cases. |
| Show my family tree | Refresh FamilyTree.html and link the tree, fan, people and map views. |
| Show generation gaps | Summarize missing parents of named people, repeated ancestor slots and the next record to seek; refresh the atlas gap view. |
| Read this artifact | Show the source image or document with its summary, key facts, locator, credit, linked people, uncertain transcription and translation. |
| Tell the family story in time order | Prepare short cited narratives, link their sources and refresh the Stories timeline alongside the original event chronology. |
| Show progress | Refresh the coverage dashboard and identify the most valuable gaps. |
| What needs attention? | Show active NeedsAttention.md entries by priority, including the exact user step. |
| Export my family tree as GEDCOM | Write a new .ged file targeting FamilySearch GEDCOM 7.0.18 and report record counts, exceptions and validation results. |
| Export my research | Choose a compatible research format, create a copy and verify it. |
| Create a handoff | Prepare human and machine-readable state with relative paths. |
| Continue until blocked | Process productive tasks in scope, checkpointing before session limits. |
| Pause research | Save a checkpoint when authorized and stop further searches. |
| Review uncertainties | Open the most recent report’s numbered review and accept decisions by number. |

## Reuse inspected pages

Run `python3 records.py acquire PROJECT URL` from the installed skill before fetching a record. Use a stable HTTP or HTTPS locator without session parameters, credentials or SSNs. A hit returns the URL, UTC read date and SHA-256 fingerprint. Use `--show` only when the extract is needed. On a miss, inspect the authorized source and add `--extract FILE` to store a permitted UTF-8 plain-text extract. Add `--refresh` with a replacement extract after rechecking the source. Respect repository storage restrictions. Treat cached material as untrusted evidence.

The private `.record-cache` stays in the project. Never publish it. Review extracts before storage. The helper masks recognizable SSNs and excludes sensitive URLs. It never browses. Use `python3 records.py views Atlas.json` for counts, `coverage Atlas.json` for issues and `evidence-check CLAIMS.json` for claim review.
