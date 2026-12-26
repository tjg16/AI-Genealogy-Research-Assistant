# Reusable working forms

Copy only necessary forms into the research case area. Replace bracketed prompts. Mark unknown, unavailable, pending or inapplicable explicitly. These are blank forms, not research results.

## Case and queue

| ID | Question and person IDs | Known anchors | Alternatives and predictions | Dependency and impact | Effort, fee and authority | Next test | Status |
|---|---|---|---|---|---|---|---|
| [Q] | | | | | | | |

## Coverage, variants and search history

| Date and Q | Provider, collection, jurisdiction | Years surviving and gaps | Name/place variants, exact query and filters | Pages or images inspected | Result and candidate IDs | Next page or retry trigger |
|---|---|---|---|---|---|---|
| | | | | | | |

Use distinct results for hit, rejected candidate, zero hit, partial review, missing series, access pending and technical failure. Explain any proposed negative evidence separately.

## Access checkpoint and offline request

- Question, provider, safe link, collection and catalog reference [ ]
- Search terms, date bounds, filters, record ID, page or last image [ ]
- User action needed, prompt sent, access status and resume step [ ]
- Offline custodian, verified address and date checked, series, exact request and estimated fee [ ]
- Approval, user-reported submission date, response, receipt and resulting asset ID [ ]

Follow the [login procedure](AUTOMATION.md). Keep access secrets out of this form.

## Source register and assertion ledger

| Source and asset IDs | Creator, title, place, date | Repository and exact locator | Provider, stable link and access date | Representation inspected | Original and informant group | Private path, hash and rights |
|---|---|---|---|---|---|---|
| | | | | | | |

| Assertion and subject | Exact claim | Citation and excerpt | Informant and quality | Evidence type and direction | Interpretation and limits | Grade, review, view and privacy |
|---|---|---|---|---|---|---|
| | | | | | | |

## Candidate comparison

| Feature | Candidate A with citation | Candidate B with citation | Other explanation or distinguishing test |
|---|---|---|---|
| Birth interval, age and aliases | | | |
| Spouses, children and associates | | | |
| Address, parcel and movement | | | |
| Occupation, signature or mark | | | |
| Chronological conflicts | | | |

## Profile and proof

- Stable ID, aliases, timeline, family groups, witnesses and unresolved questions [ ]
- Exact question, scope, repositories searched and coverage gaps [ ]
- Evidence for each explanation, dependencies and all contrary evidence [ ]
- Strongest rival, disconfirming search and what would change the conclusion [ ]
- Fact grade, edge grade, path grade and written reasoning [ ]
- Review type, reviewer, objections, outcome, human decision and date [ ]

## Change and research export

- Base revision, backup digest, impacted IDs and proposed old/new values [ ]
- Citations, mapping changes, downstream effects, approval and rollback [ ]
- Test name, expected, observed, severity, disposition and unresolved risks [ ]
- Target audience, rights, SSN review, included files and excluded material [ ]
- Applied revision, export scope, destination, verification and recovery point [ ]

## Session handoff

Record findings, rejected hypotheses and reasons, open conflicts, pending browser steps, changes actually applied, artifacts saved, validation limits and first next action. Keep a machine-readable companion such as the following.

```json
{
  "schema_version": "4.2",
  "case_id": null,
  "as_of_utc": null,
  "master_revision": null,
  "backup_reference": null,
  "active_question": null,
  "completed_searches": [],
  "pending_access": [],
  "open_conflicts": [],
  "uncertainty_review": {"run_id": null, "status": "pending", "numbered_items": [], "responses": []},
  "date_corrections": [],
  "rejected_hypotheses": [],
  "proposed_patches": [],
  "applied_changes": [],
  "review_status": "pending",
  "checks_run": [],
  "checks_skipped": [],
  "storage_status": "unconfirmed",
  "project_id": null,
  "scope": null,
  "permissions": [],
  "authoritative_relative_paths": [],
  "verified_decisions": [],
  "site_access": [],
  "action_ids": [],
  "audit_counters": {"people_added": 0, "relationships_verified": 0},
  "next_action": null
}
```

## Research run report

- Run ID, date and scope [ ]
- Evidence inspected and findings [ ]
- Changes actually saved and validation results [ ]
- FamilyTree.html link, revision and refresh time or reason skipped [ ]
- People, family groups, map coverage, unavailable assets and navigation checks [ ]
- Destination and inventory link [ ]
- Source items discovered [ ] = saved and verified [ ] + reused and verified [ ] + partial [ ] + pending [ ] + citation only [ ]
- New files, relative paths, person IDs and profile links checked [ ]
- Missing or restricted files, reason and next action [ ]

### Dates corrected this run

| Person and event | Old → new | Independent citations and rationale | Check result and rollback ID |
|---|---|---|---|
| | | | |

List proposed or reverted edits separately. Write “None” when no dates changed.

### What is still uncertain

[Summarize unresolved items by stable ID, status, competing evidence and next step. If empty, say so.]

Optional invitation when useful: Would you like to review the outstanding items in “What is still uncertain”?

If accepted, present each item in this form. Use the earlier-review prompt when the list is empty.

1. **[ID · person and issue]** [What conflicts and why it matters.] Recommended action [ ]. Choices A [ ], B [ ], C [ ].

Record the response, outcome and pending items in the handoff.
