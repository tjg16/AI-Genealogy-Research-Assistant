# Preserve documents and photographs

## Restore family photographs

When the user requests restoration, repair or enhancement of a family photograph, automatically choose [AI Photo Restoration Assistant](https://github.com/tjg16/AIPhotoRestorationAssistant). Apply the same route to an authorized restoration step in a larger task. Discovery, cataloging, matching, OCR and publication do not by themselves authorize restoration.

1. Confirm the intended project and master. Check copying rights, project permissions and [privacy](PRIVACY.md), including visible identifiers, metadata and handwritten margins. Never process a restricted or unreviewed original. Use the existing permitted master under 04_Photographs. Do not create another master just to run the tool.
2. After review run `python3 research.py restore-photo PROJECT 04_Photographs/A012.tif --reviewed` from the installed genealogy skill. Substitute the project root and project-relative master. The flag records that you completed review. Never ask the user to choose the tool or repeat permission already given. Use faithful treatment by default. Only colorize, change the historical tone or reconstruct missing detail when authorized. For selected scratches use repeated `--stroke X1 Y1 X2 Y2 WIDTH`. For advanced treatments follow the companion skill's genealogy workflow with the same safeguards. The separate `research.py restore` command rolls back structured data.
3. For a standalone photo outside the archive, use the companion's local `photo-restore restore` command directly after the same checks. Never silently import the photo. If the local engine, permission, models or evidence of a safe source are missing, report the specific gap and leave that photo pending. No external processor, automatic download or alternate output.
4. Verify exactly one high-quality JPG per source in 04_Photographs/Restored for project photos. Check the result against the original, including faces and writing. Do not overwrite, generate variants, save a sidecar or rerun on the derivative. If a previous result exists, compare it with the existing inventory before reuse. If a check fails, report the issue and withhold the result from display.
5. Return the verified path, source and derivative checksums, treatment and tool version. If inventory edits are in scope, link the derivative to its master asset ID in the existing inventory with date, reviewer, credit and rights. Label inferred details and colors. Cite the master for facts. Keep restoration separate from identification, tree edits, atlas inclusion and publication.

## Save at discovery

Routine saves are automatic. Do not ask for individual download, copy, indexing or linking approvals. Resolve missing access at startup. If a provider or host requires a later prompt, pause only that operation. Never mark a pending file saved.

1. For every person in scope, preserve **all** permitted linked evidence, including conflicting sources, collateral relatives, group photographs, obituaries, yearbook pages, letters, certificates, maps, attachments, recordings and complementary pages. Save first, then analyze. A plausible but uncertain match belongs with a candidate ID and an explicit confidence note. Never present it as an established identification.
2. Check the provider’s copying terms and [SSN rules](PRIVACY.md) before storage. Download the highest-quality permitted file available. Prefer a complete original over a thumbnail. Include all relevant pages, continuation sheets, reverse sides and attachments. If only a permitted capture or excerpt can be saved, label it as a derivative and identify the missing original. Do not bypass restrictions.
3. Write the file into its [mapped project folder](WORKSPACE.md) promptly. If downloads land elsewhere, copy them to the final folder and verify that copy. Never rely on a cache, temporary link, Downloads folder or chat attachment as the project archive. Preserve existing user files. Avoid overwrites by using a unique asset ID and page or side suffix.
4. Reopen the final file. Confirm nonzero size, actual content, correct person or candidate, expected pages, readability or playback and integrity. A login page named like an image is a failed download. Record a checksum when supported. Identify partial sets and queue missing pages. Retry failed transfers using permitted methods.
5. Maintain one master per distinct file. Confirm exact duplicates by matching bytes or checksum before reusing a verified copy. Keep each source citation, including independent provenance. Never discard different annotations, resolutions or pages solely because filenames match. Link a shared item to **every** relevant profile in 02_Individuals and record each role and locator in 07_EvidenceAndCitations/Assets.md. Check links in both directions.
6. For example, save a census page once as `03_OriginalRecords/Census/D0042_p02.jpg`. Give each of three relatives a link to that same asset with their own line number. From a profile directly inside 02_Individuals the clickable relative path is `../03_OriginalRecords/Census/D0042_p02.jpg`. The inventory records the path relative to the project root. Ordinary profiles must never point to unredacted SSN-bearing originals.

## Headstones, memorials and obituaries

When memorial evidence is needed for an in-scope deceased person, check their Find a Grave memorial and relevant family links under the [repository workflow](REPOSITORIES.md). Preserve permitted headstone photographs, inscriptions, family markers, portraits, obituary images, death notices and relevant attachments as they are discovered. Do not settle for a memorial URL when a permitted image or document can be acquired. Prefer the full-resolution image; save the overall stone and readable close-ups when both are relevant. A shared marker or obituary is one asset linked to every identified person, with roles and inscription or article locators. Keep the obituary's original newspaper title, issue date, page, column and continuation pages, or funeral-home name, notice date and stable URL. Preserve a permitted full-page copy for context and identify any crop as a derivative.

Save headstone and portrait masters under `04_Photographs/` and obituary or memorial document masters under `03_OriginalRecords/`, using asset IDs and unique filenames. Record the memorial ID, individual memorial URL, related memorial IDs and displayed family links, image or photo ID, photographer or contributor, capture/access date, caption, credit, rights and any permission evidence in the source register and asset inventory. Save a permitted memorial-page capture or family-list excerpt with the source locator when useful. Distinguish a page capture from an original photograph and do not mistake user-entered memorial text for an inscription.

[Find a Grave's photo guidance](https://support.findagrave.com/hc/en-us/articles/53933391181843-Questions-about-Photos) encourages asking contributors for permission and crediting the source when permission is granted. Check the applicable terms and rights for each item. Permission to preserve a research copy does not automatically authorize public website republication. If a required permission is missing, retain the citation, contributor and precise missing action, and prepare a request for the user without sending it. Do not bypass copying restrictions or label a citation-only item as a saved image.

Reopen saved files, check legibility, record size and checksum where available, transcribe inscriptions and obituary text, and link the evidence to supported events and relationships. Add authorized display copies to the atlas media list with `file`, `people`, `citations` and an accurate `description` including credit; include the source's stable memorial or publication URL. Use JPG, PNG, WebP or PDF display copies where appropriate so person and source pages provide previews and zoom. Preserve masters separately, record derivative lineage, and keep pending images visible in the inventory and next-search queue.


## If saving is blocked

For each discovery record one outcome: **Saved and verified**, **Reused and verified**, **Partial**, **Pending** or **Citation only**. Keep an exact safe locator, person IDs, missing parts, reason, next action and last attempt. Use Citation only for prohibited copying or sources with no savable representation. Use Pending for temporary access, storage or validation failures. If authorized and available, provide a downloadable project archive with paths intact when direct writes fail. A delivered archive remains pending placement until confirmed. In chat-only sessions provide the inventory inline. Ask for human action through NeedsAttention.md only when required. Resume outstanding transfers on the next authorized run.

## Intake

Assign a permanent asset ID at acquisition. Apply the SSN rules before preservation. Retain unaltered sources containing SSNs only in protected storage. Record acquisition time, provider, stable locator, creator, collection, prior owner, chain of custody, rights, access conditions, person and event links, format, byte size and SHA-256 checksum. If copies are restricted, save a permitted citation and retrieval route instead.

Use descriptive names for working copies, such as D0042_1910_P002_Census_p02.jpg. Use YYYY-MM-DD, YYYY-MM, YYYY, circa-YYYY or undated at the known precision. Never invent a month or day. Use asset IDs for filenames. Record packet order and missing pages. Hash exact duplicates while retaining each acquisition path. Review visual near-duplicates before grouping.

## Read and transcribe

- Inspect the full page, headings, margins, reverse and neighboring entries. Compare letterforms with the same writer’s known words. Keep OCR separate from checked text.
- Replace SSNs with [SSN REDACTED] before saving text. Otherwise preserve spelling, capitalization, punctuation, line order and abbreviations. Use [?] for a doubtful reading, [illegible] for unreadable text, [torn] for loss and [blank] for an empty field. Mark editorial additions distinctly. Note long s, ditto marks, ult., inst., do., est. and dec’d. Expand only in a separate note.
- Link each excerpt to a page, line, column or image region. Preserve original language and literal translation separately from interpretation. Identify translator, review status and ambiguous terms.
- Recheck names, dates, negations and relationship terms against the original. If only OCR is available, say so. Request another reading when one character changes identity.

## Photographs and derivatives

Capture front, reverse, inscriptions, studio marks, mount, album position, photographer, owner, location and date range. Number people by row and position. Record each proposed ID, identifier, basis, date, conflicting identifications and confidence. Clothing, vehicles, architecture and signs provide bounds, rarely exact dates. Do not treat resemblance as verified identity.

Keep masters, lossless preservation copies where appropriate, transcriptions, translations, restorations, redacted copies, thumbnails and web derivatives separate. Record parent asset ID, operation, tool/version, time, reviewer and new hash for each. Label reconstructed or AI-enhanced detail. Never use invented pixels as evidence.

## Validate

Open each acquired file, verify page count and legibility, compare checksums on transfer and periodically recheck preserved copies. Quarantine mismatches, recover from a verified copy and log the event. Confirm the [storage rules](PRIVACY.md) for every derivative and linked record.

## Acquisition checklist for each discovery

When permitted and within scope, acquire the highest-quality available original representation. Inspect the full page, adjacent context and page sequence. Preserve permitted contextual pages with their own locators. Register the citation immediately. Verify legibility, record file size and compute SHA-256 where supported. Label missing checks as pending. Generate OCR locally when appropriate and available, then check critical readings against the source. Separate raw text from the corrected transcription. Extract claims and link the asset to every relevant person and event using role and confidence. Update the source register, coverage and remaining actions. For image restrictions use citation-only status and the shortest permitted explanation. Never treat a screenshot, restored copy or generated transcription as an original.
