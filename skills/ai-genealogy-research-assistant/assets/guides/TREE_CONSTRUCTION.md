# Build and repair the tree

## Maintain three views

Use stable IDs and versioned assertions. Views may share records. Their membership must be explicit.

| View | Admission | Allowed use |
|---|---|---|
| Hypothesis | Possible or unproved candidates, conflicting parentage, hints | Exploration, excluded from accepted lineage calculations |
| Working | Probable conclusions with citations and documented gaps | Review and proposed changes |
| Verified | Proved assertions with recorded human acceptance and applicable independent review | Accepted genealogy |

A verified person can have an unverified parent or date. Filter at assertion level. Never inherit confidence from an adjacent generation. Keep disproved assertions in decision history outside active paths. Do not bulk-import a contributor’s tree as accepted ancestry.

## Resolve identities

1. Give candidates distinct IDs, including same-named siblings. Detect possible duplicates using overlapping date ranges, aliases, places, family networks, addresses and shared external IDs. Similarity only queues review.
2. Create a side-by-side matrix. Compare exact names, ages, spouses, children, occupations, land parcels, residence, signatures or marks, witnesses, associates, sources and contradictions. Include time and travel feasibility. Treat changes in literacy or occupation as questions.
3. Test whether two people appear simultaneously, whether records were copied and whether a child who died young shared a later sibling’s name. Preserve separate identities until the evidence links them.
4. Before a merge, list both IDs, proposed surviving ID, aliases, affected events, documents, relationships, conflicting values, old links and reversal map. Require [challenge review](VERIFICATION.md) and explicit approval. Preserve retired IDs as redirects. Never reuse them.
5. For a split, allocate each assertion to an identity or unresolved pool. Recompute downstream paths and redirect ambiguous references to review. Preserve original links in the audit log.

## Model families accurately

Record biological, adoptive, step, foster, guardianship, social, unknown and other documented ties separately. Distinguish a record’s own wording from the interpreted relationship. Record effective dates and evidence for each edge. Do not assume a spouse is a parent, a guardian is a relative or a household is a nuclear family. Allow multiple unions, unknown parents, different surnames and overlapping care relationships.

Verify each generation from the known person outward. Two valid paths to the same ancestor can represent pedigree collapse. Reuse one identity only after resolution. Never create a biological ancestry cycle.

## Change sequence

Create a reversible proposal against a named baseline. Include old and new values, supporting and opposing citations, proof output, impacted views, reviewer and required approval. Keep new parentage provisional during review. Replacing parents requires explicit human authorization. Apply approved changes to a copy, run [validation](QUALITY_ASSURANCE.md), compare results and retain rollback material. Keep external trees read-only.

The [working date exception](VERIFICATION.md) permits qualified date corrections without another approval. It never extends to identity merges, parentage, relationship edits or changes to the evidence itself.
