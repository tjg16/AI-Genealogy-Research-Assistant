# Audit and export checks

Run before and after imports, merges, splits, parent changes, migrations and exports. Record baseline digest, tool versions, check ID, subject, evidence, severity, result, owner and next action. Use pass, fail, skipped or unavailable. Never label skipped checks passed.

## Severity

- **Critical** for exposure of SSNs, destructive loss, identity reassignment, biological cycles or corrupt output. Stop affected export or write. Isolate staged output and restore the last good revision if necessary.
- **High** for unsupported verified links, missing core citations, unresolved material contradictions, missing required media or broken references. Block affected promotion and export until resolved or excluded.
- **Moderate** for ambiguous duplicates, unexplained chronology warnings or incomplete locators. Queue investigation and disclose residual limitations.
- **Informational** for optional enrichment or documented exceptions. Preserve rationale and review date.

## Test matrix

| Area | Checks |
|---|---|
| Chronology | Birth after death, baptism before birth, birth after maternal death, parental age, sibling spacing, lifespan, service ages, marriage age, overlapping unions, post-death events, impossible travel and jurisdiction dates. Use date ranges. Distinguish probate, delayed registration and memorial publication from living activity. |
| Graph | Self-ancestry, biological cycles, missing reciprocal edges, repeated partners, duplicate IDs, unresolved pointers, disconnected people, sibling merges, wrong union, changed parents and valid repeated ancestors. |
| Evidence | Every accepted assertion has relevant locators and review. Inspect supporting text. Identify circular citations, missing sources, inaccessible links, unreviewed claims, unresolved objections and weakened conclusions. |
| Assets | Verify digests, derivative ancestry, document-person associations, required files, opening and rendering, permissions and redaction. |
| Regression | Compare person, edge, event, citation and media counts plus actual ID mappings. Inspect changed ancestry paths, source locators, round-trip losses and restored samples. Passing counts alone are insufficient. |
| SSN check | Inspect final files including hidden fields, search indexes, metadata, manifests, thumbnails, filenames and linked assets. Check every export for SSNs and confirm living records remain complete. |

Automate deterministic tests where possible. Human review decides ambiguous history. Maintain synthetic tests including a valid repeated ancestor, a true ancestry cycle, namesakes, an index copied from a scan, a mock SSN field with a nonnumeric test marker, a living parent and a child of unknown life status, an approximate date and a renumbered export. Verify the mock value disappears while both names and their relationship remain. Expect only the true faults to block the appropriate step.

## Coverage report

Freeze the scope, starting person, generation range, relationship definition, review date and denominator. For each measure show numerator, denominator when meaningful, exclusions, change from baseline and top gaps. Show “unknown” if inventory is incomplete. Keep counts separate from confidence.

- By biological generation g, report identified and verified ancestral slots out of 2^g, starting with self at zero. Report unique people separately to expose pedigree collapse. Use explicit eligible sets for other family structures.
- Count verified parent-child links versus links in scope, missing parents separately, and paths crossing provisional edges.
- For eligible people or unions, report inspected original birth, death and marriage evidence separately. Distinguish no record created, lost, inaccessible and unsearched.
- Count located census appearances over applicable person-years with known schedule coverage. List uncertain eligibility separately.
- Show cited assertions, inspected originals, independent corroboration, single-informant dependence and unreviewed assertions by group.
- Count conflicts, potential duplicates, broken citations, missing images, unidentified photographs and unsupported generations.

Do not produce one overall “accuracy” score. End with the three gaps most likely to change accepted ancestry.

Test a qualifying pair of independent records, duplicate copies of one record, disagreement on the event, partial dates, locked fields and rollback. Check that a review reply such as “2A” changes only the second item in the saved list. Test empty, declined, partial and resumed reviews.

## File inventory check before each report

Compare the search log with the asset inventory, person profiles and actual files. Every discovered person-linked item must have an outcome. Reconcile the total discoveries to the five acquisition outcomes, counting each source item once regardless of how many people it names. Report newly saved files separately from reused copies. Confirm that saved paths resolve in the correct project, every relevant profile links to the right asset and missing pages are explicit. Reclassify broken files as pending. Storage verification does not establish the truth of a genealogical claim. List incomplete items and retry steps. Never claim all records were archived while exceptions remain.
