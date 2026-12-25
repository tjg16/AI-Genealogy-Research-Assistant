# Branch research, checks and publication

## Choose the smallest useful scope

Use the [case request format](CASEWORK.md). Place a single request beside the reviewed Atlas.json and run `python3 research.py case request.json`. Each example below is an independent request. Replace fictional IDs with stable project IDs. If a host cannot execute Python, apply the same checks manually and disclose that limitation.

Start with `{"action":"packet","person":"P1","limit":5}`. Inspect only the sources and relatives needed for the question. Load the prior handoff and the relevant part of the journal once. Reuse verified locators. Fetch a whole register, tree, transcript or report only when the question requires it. Avoid repeated descriptions, duplicated family groups and large tool output. An incomplete page is never a complete audit. Follow nextOffset using offset until null for exhaustive work. Lists default to ten rows, maximum 100. Before ending, preserve new evidence, unresolved alternatives, coverage, exclusions, the next step and any required permission. Summarize changes instead of replaying the whole session.

## Stages and branch planning

Stage records completed work, independent of evidence grade. Preserve a separate optional hold of blocked or unresolved and the reason in the case log. Older snapshots start unworked. The stages are cumulative.

| Action | Completion label | Required review |
|---|---|---|
| extend | extended | Check recorded parents, competing families, missing links and likely next records. Document any depth limit. |
| enrich | enriched | Check relevant vital, residence, work, service, family and local evidence. |
| exhaust | exhausted | Define surviving coverage, gaps, limits and reopening triggers for this scope and date. |
| audit | audited | Check chronology, relationship evidence, citations, competing explanations and source dependence. |
| distill | distilled | Review the biography and source list. Preserve conflicts and unknowns. |

* `/frontier` uses `{"action":"frontier","person":"P1","depth":6}`. Start with unblocked gaps in nearer generations. Count repeated people once. Use birth-family records for this search, preserving separate social relationships. Flag unresolved alternatives. Set placeholder true only on a reviewed unknown placeholder. Slot names husband and wife are schema keys. They cannot alone prove parentage.
* `/autopilot` uses `{"action":"plan","person":"P1","depth":6,"limit":3}`. Process one bounded unit at a time within the requested scope, budget and permissions. Combine overlapping household searches once, then attribute findings separately. Check the journal queue before browser work. Log outcomes and replan. Stop on a required decision, lack of productive work or the agreed limit. No background service runs.
* `/extend 6`, `/enrich` and `/exhaust` select plan mode extend, enrich or exhaust. Depth counts parent steps from the selected person, with a maximum of 32. At the target generation, defer new parent searches. If no extension is needed, document that review before advancement.
* `/cleanup` sets mode cleanup for audit and writing only. `/offline` sets mode offline. In offline mode skip online checks, downloads and live map updates. Use saved sources, local audit and drafts. For the atlas use maps off. Record deferred work. A hold excludes a person from scheduled work, while reports still show gaps.
* `/rewind` proposes a return to the start of a named stage for a branch. It leaves holds, underlying facts, attachments, citations and previous work intact. Example: `{"action":"rewind","person":"P1","depth":3,"stage":"enrich","base":"audit digest","revision":"r3","reason":"New register available"}`. Review affected IDs before approval. Advance one person with action advance and depth 0 using the same fields. Complete the next stage only. A normal advance cannot skip stages.
* For either operation, obtain base from audit. Review the proposed change list and digest. After authorization repeat the request with approved set to the proposed digest. A stale base stops the operation. Use the [snapshot recovery procedure](CASEWORK.md) if necessary. Keep the previous revision. Rebuild the atlas after acceptance.

## Check and correct

1. After each batch, before accepting an edit and before export, run `{"action":"audit"}`. Review missing media and paged findings. Broken graph structure, references and impossible simple birth/death order block the operation. Read `{"action":"guards","person":"P1","depth":2}` for branch findings. Compare possible duplicate names, competing parent sets, reciprocal lists, missing story citations, weak proof labels, locators and parent ages with originals. Resolve or record exceptions using the [severity rules](QUALITY_ASSURANCE.md). Alerts do not authorize a merge. A structurally valid file still needs historical review.
2. `/impact` uses `{"action":"impact","id":"S1"}` for a source, person, family or media ID. Follow structured links through dependent records and review relatives. Add dependsOn arrays of stable IDs to stories or conclusions that rely on other records. Check free text, exports and saved briefs separately. Run impact before and after a disputed correction. Update affected statements only when supported. Reopen downstream decisions when needed.
3. `/upgrade-citations` uses `{"action":"upgrades"}`. Classify sources using originality of original, derivative or unknown. Compare locators on the same claim. A derivative may support a detail missing from the original. Preserve both and their shared origin where appropriate. Never remove evidence automatically.
4. `/distill` uses `{"action":"distill","person":"P1"}`. Use the cited draft and numbered reference list as a starting point. Review each sentence against the original. Describe unresolved alternatives and cite the source of each detail. Add context cautiously and remove repetitive wording. Review uncited events and stories separately. Never invent dialogue, motivations or precise dates. Grades belong in private review notes. Publish only the reviewed narrative.
5. Run `{"action":"publication","excludeNames":["Fictional Example"]}` on a separate Publication directory beside the request. The optional exclusion list follows the intended audience. Keep the original private project intact. The scanner flags identifiers, credentials, emails, home paths, internal working files, merge markers, selected names and unreadable content. Item numbers follow sorted directory entries starting at 1, dots mark subdirectories and # marks ZIP member order. Inspect flagged items locally. Treat an empty directory, unreadable or oversized file, or reviewRequired true as a stop. Review images, binary metadata, links, name variants and intended audience manually before any release. No scanner proves all private information is absent. Never publish on the strength of a scan alone.

A concise report shows scope, totals, serious issues, material changes and next steps. Expand evidence on demand. Keep complete citations and the untouched working files even when reducing conversation length.
