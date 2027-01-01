# Research memory, briefs and safe tree changes

When a project has a saved log, check it before repeating work. Maintain one private journal per project in 10_StructuredData/Casework.json alongside the working Atlas.json. Preserve existing search logs, project IDs, case permissions and the master tree. Bring older searches across only after checking their actual scope. The journal supplements the [research loop](RESEARCH_LOOP.md) and [evidence review](VERIFICATION.md). Never copy family records into the skill installation.

## Run a request

With Python 3.9 or later, put one request object in request.json in that data directory. From the skill directory run `python3 research.py case /path/to/10_StructuredData/request.json`. Substitute the actual path. The helper reads and writes locally. It prints JSON except for Markdown briefs. Keep requests, responses, temporary lease tokens and backups private. Remove tokens from request files after use. No new account or internet connection is needed.

Without file access, use the same fields in the conversation and return a draft handoff. State that memory, locking and recovery are unavailable. Never claim persistence based on chat alone.

## Record a search

The first successful log or claim creates the journal. Here is a fictional batch.

```json
{"action":"log","entries":[
  {"id":"E1","kind":"search","question":"Q1","person":"P1","portal":"county","collection":"Probate index","query":"Vale","scope":"North district 1810 to 1820","method":"index","strategy":"surname","result":"zero","minutes":6,"next":"Inspect estate packets","share":true},
  {"id":"E2","kind":"fact","question":"Q1","person":"P1","surname":"Vale","location":"North district","summary":"Ada is named as a daughter of Rowan Vale.","grade":"Probable","citation":"Estate book 2, folio 7","share":true}
]}
```

Use unique entry IDs. All entries in a batch pass or none are stored. Each entry can carry person ID, surname, location, question ID, next action and a Boolean share flag. Use short stable IDs for portals. Never enter credentials, cookies, raw DNA data, session URLs or SSNs. Facts can describe relationships. Record source locators and the actual grade. A logged fact alone cannot change the tree.

Search results are found (citation required), zero, partial or blocked. Include the collection revision when known. Keep OCR, index, visual and thumbnail methods separate. Record incomplete coverage as partial. A zero result remains a search outcome. For a proposed negative inference set negative and complete to true, method to visual, result to zero and gaps to none. Supply pages, survival, expectation and variants as text. The helper rejects incomplete declarations. The researcher must still verify completeness, record creation, survival, indexing, eligibility and competing explanations. It does not inspect the images itself.

## Plan the next batch

Use `{"action":"status"}` to inspect current repository states, exclusions, hypotheses and lease expirations. Submit tasks to the case queue before starting a batch.

```json
{"action":"queue","tasks":[{"task":"T1","question":"Q1","access":"free","portal":"county","collection":"Probate index","query":"Vale","scope":"North district 1810 to 1820","method":"index"}]}
```

The example repeats E1. Check the prior entry before retrying. The comparison folds case and spaces in portal, collection, query, scope, method and revision. Only completed searches suppress repeats. Use the actual changed scope or revision when reopening. Check partial work before resuming. The existing free-first queue handles cost and access. Apply the [browser rules](AUTOMATION.md) throughout.

* **Efficiency.** Use `{"action":"stats"}` for attempts, minutes, hits, blocks and misses by question and strategy. After two misses with no hit, consider an associate, another record series or another locality. A hit measures retrieval only.
* **Access.** Log a portal entry with id, kind portal, key matching the portal ID and status available, login, restricted, cooldown or offline. For cooldown add retry as a future ISO time with offset. A due retry prompts a manual access check. Only a new available entry clears the hold. No background requests or automated retries. Honor both this project hold and the [shared provider limits](AUTOMATION.md). Clearing one leaves the other in force.
* **Namesakes.** Log kind exclude with id, question, candidate ID, status excluded, reason and citation. Set candidate on proposed tasks. A later entry with the same question and candidate, new ID, status reopened and new grounds restores eligibility. Keep the original explanation. The exclusion only applies to the specific identity question.
* **Predictions.** Log kind hypothesis with id, key, question, claim, rival, test, expected and status open. Give each rival its own stable key. Use identical test wording across predictions for the same record. Run `{"action":"tests","question":"Q1"}`. More distinct predicted outcomes rank first. Review wording, availability and independence before choosing. Update with the same key, a fresh ID, observation, citation and status supported, weakened or unresolved. No automatic promotion to proved.
* **Coordination.** Before concurrent work, use `{"action":"claim","task":"T1","minutes":45}` on the same local filesystem. Use one stable ID per task. Only one worker can hold that ID for 1 to 480 minutes. Include task and returned token on the final log batch to release atomically, or use `{"action":"release","task":"T1","token":"returned value"}`. Expired leases can be reclaimed. Unscoped logs are for independent work. A lease is coordination between cooperating writers, not a cross-device lock. Use one designated writer for synced folders. Do not run manual edits or restores concurrently. After a crash inspect .case-writer and the data revision before clearing an abandoned empty lock.

## Navigate image sets

```json
{"action":"log","entries":[{"kind":"film","id":"M1","key":"Film1-A","series":"North district register","anchors":[{"year":1810,"frame":200,"locator":"folio 32"},{"year":1820,"frame":300,"locator":"folio 88"}]}]}
```

Use `{"action":"frame","key":"Film1-A","year":1813}`. Start near image 230 and verify the page and neighbors. Keep one key per chronological run, collection and edition. Use one dated landmark per year. Split at gaps, reversals and changes of series. The tool rejects extrapolation. When revising, log the full corrected set with the same key and a new entry ID. Never cite an estimate as an inspected image.

## Prepare a portable brief

`/brief person P1`, `/brief surname Vale`, `/brief location North district` and `/brief question Q1` are conversational shortcuts. Convert them to requests such as `{"action":"brief","field":"person","value":"P1"}`. Match a single field exactly after case and space normalization. Prepare concise fact entries for relevant family links, dates and sources. Include search coverage, current exclusions, predictions and next steps. Only explicitly reviewed entries with share set to true are eligible. An unshared replacement hides the earlier decision. Review the Markdown before any transfer. Save to a fresh report path when requested. This is a selected handoff, not the entire tree. Never upload it automatically.

## Preview and apply a tree change

Work on a reviewed Atlas.json copy only. The original GEDCOM, scanned sources and other files remain untouched. Run `{"action":"audit"}` to get its base SHA-256 and missing media. Compare sources and show the exact changes before approval.

```json
{"action":"preview","base":"replace with audit digest","revision":"r2","reason":"Estate book 2, folio 7","changes":[{"op":"add","group":"sources","id":"S20","record":{"id":"S20","title":"North district estate book 2"}}]}
```

Use add or replace on people, families, sources or media. A replacement is the entire record. Compare all fields, retaining existing evidence and unresolved alternatives. Inspect the preview digest, affected IDs and missing media. Apply the normal permission rules. To commit the reviewed version, change action to apply and include approved equal to the proposed digest. A different base or proposed result stops the write. Keep the reason and returned hashes in the change log.

The tool checks references, duplicate IDs, birth-parent cycles and simple dated birth/death contradictions. It cannot resolve disputed identities or interpret uncertain dates. It stages one snapshot, verifies a checkpoint, replaces the file atomically and restores the prior bytes if postchecks fail without another edit. For later recovery, run `python3 research.py restore /path/to/Atlas.json BASE_DIGEST` with the saved base. Recheck citations, run audit again and rebuild the atlas after acceptance. Use the existing export checks for GEDCOM. This operation does not update external trees.
