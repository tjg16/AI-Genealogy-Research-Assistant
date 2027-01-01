# Genetic genealogy · authorized analysis

Use only data the operator is authorized to analyze for the stated question. Record consent scope, permitted recipients, retention and withdrawal terms. Use kit IDs to distinguish tests. Include confirmed names when known and authorized. Do not upload, redistribute, contact matches or expose unexpected relationships. If permission is unclear, continue documentary research only.

## Design the test

1. Define the documentary question and rival relationships first. Draw paths from each tester to proposed common ancestors. Record generation counts, possible half relationships, unknown intervening links and multiple shared lines.
2. Select appropriate evidence. Autosomal matches can inform several branches. Y-DNA tests a direct paternal transmission path where applicable. Mitochondrial DNA follows the maternal line. Check X inheritance paths before interpreting a match. A compatible lineage alone cannot identify a unique ancestor.
3. Record provider, date, total shared centimorgans, segment count, longest segment, platform adjustments, thresholds and available comparison tools. Mark unavailable data. Cite the relationship-range reference and version actually consulted. Report overlapping possibilities, assumptions and limitations. Never derive a unique relationship from cM alone.
4. Cluster authorized shared matches, using the Leeds Method where suitable. Record selection criteria, anchor relatives, unassigned matches and overlapping groups. Shared matching alone does not establish a shared segment.
5. Build documentary descendancy trees for candidate ancestors. Verify every intervening link and distinguish inferred match trees from sourced ones. Look for independent descendant branches, alternate common ancestors, pedigree collapse and endogamy.
6. Where segment data and consent permit, record genome build, chromosome, start, end, cM and comparison pairs. For triangulation verify all participants match one another over the same overlapping segment. Use known relatives for phasing and chromosome mapping. Mark unassigned segments. Do not infer a particular ancestor from overlap alone.
7. Compare competing full, half and multiple relationship models. If using probabilities, document the tool, version, priors, dependencies and sensitivity to assumptions. Avoid treating related testers as independent. Consider random noninheritance and platform limits before interpreting a missing match.

## Deliver privately

Provide a match table, candidate paths, documentary support, contrary results, limitations and the least intrusive next test. Do not promote a relationship solely on DNA. If unexpected parentage emerges, suspend dissemination, check sample identity and alternate explanations, then report discreetly to the authorized researcher. Never imply relatives consented by appearing in a match list.

## Optional offline match analysis

Only after obtaining explicit authorization for this analysis, normalize a permitted autosomal match list locally. Do not request raw genotype files. Confirm authority over every included kit and the retention plan before processing. Record the question, scope, permitted outputs and deletion date separately. Keep this restricted input and all match-level outputs outside the atlas, GEDCOM, general backups, public repository and ordinary reports. Use unrelated aliases, never identifying kit numbers. A flag records an existing decision and cannot confer permission.

```json
{"consent":true,"scope":"Fictional training comparison","retention":"Discard after test","matches":[{"id":"M1","cm":225,"shared":["M2"],"anchor":true,"ancestor_ids":["A1"],"citations":["E1"]},{"id":"M2","cm":141,"shared":["M1"],"ancestor_ids":["A1"],"citations":["E2"]}]}
```

Run `python3 research.py dna PRIVATE.json` only in an authorized private environment. Redirect output to an authorized restricted destination if retention is allowed. Without Python follow these same steps manually.

- Compare observed totals against selected overlapping [Shared cM Project 4.0 ranges](https://dnapainter.com/tools/sharedcmv4). C means cousin, R means generations removed. These empirical intervals are neither exhaustive nor probabilities. Recheck current reference, provider adjustments, age, endogamy, half and double relationships.
- Follow [Dana Leeds’ selection guidance](https://www.danaleeds.com/which-matches/). The helper starts with 90–400 cM inclusive. Set exclude true for known two-grandparent matches or unsuitable cases. Inspect missing comparisons before drawing conclusions. Assign each highest ungrouped match and its direct shared matches to a group. Preserve overlap, singletons and excluded or unassigned matches. Never assume exactly four groups.
- Correlate repeated ancestor_ids and anchor paths with the original citations. Treat them as hypotheses. Compare independent descendant lines, document gaps and prioritize unassigned branches. An unverified match tree alone cannot support a new parent. Ask separately before any later sharing, external upload or contact. Respect refusals, expiry and withdrawal.

## Check repeated ancestors and three-way segment overlaps locally

After consent and documentary review, run `python3 scripts/review.py pedigree request.json` on a private pseudonymous file. Example with fictional identifiers and half-open base-pair intervals follows.

```json
{"consent":true,"scope":"test shared paths","retention":"session","subject":"A","parents":{"A":["B","C"],"B":["D"],"C":["D"],"D":[]},"trio":["A","B","C"],"segments":[["A","B","b37",3,20,100],["A","C","b37",3,30,110],["B","C","b37",3,10,80]]}
```

Include every parent as a key. Use only documented biological links for this calculation. Omit trio and segments for path counts alone. Multiple paths may reflect one earlier repeated ancestor. Compare only like builds on autosomes. Intersections require all three pairs. Examine phasing, cM, SNP density and endogamy independently. Keep these results local and separate from public exports.
