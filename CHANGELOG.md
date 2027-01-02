# Changelog

## 5.5.1 · 2027-01-02

- Use American units in replies, reports and atlas displays while preserving source measurements and exact quotations.
- Require a privacy and rights review and separate owner approval before publication. Check signed-out access to the site and its files before sharing links.

## 5.5.0 · 2027-01-01

- Expand the directory from 201 to 234 entries with regional newspaper archives, The Ancestor Hunt and specialized guides. Four archives require manual access review.
- Prefer direct newspaper collections. Use `newspaper-title` to find a title or host and `newspaper-gap` for missing coverage. Select specialty guides only for a relevant clue, such as a school, camp or community publication.
- Share pacing across The Ancestor Hunt pages and compare issue details before counting or downloading duplicate scans. See the [worked examples](https://github.com/tjg16/AI-Genealogy-Research-Assistant/blob/v5.5.0/docs/SEARCH-AND-BROWSING.md#newspaper-examples).

## 5.4.2 · 2027-01-01

- Check GitHub on every enabled online load or resume, including immediately after a failed check. Newly published stable versions can be detected on the next load.
- Keep the 24-hour offline snapshot, duplicate notice suppression and protection against repeated failed installation attempts. Existing update preferences and major-version approval rules are unchanged.

## 5.4.1 · 2027-01-01

- Start with a worked Florida census example and choose between the standalone guide, installed skill and optional browser tools.
- Follow the [search and browsing walkthrough](https://github.com/tjg16/AI-Genealogy-Research-Assistant/blob/v5.4.1/docs/SEARCH-AND-BROWSING.md) to preview searches offline, interpret results and resume after access problems.
- Clarify browser limitations, manual setup, private checkpoints and test dependencies. The research tools and dependency installation behavior are unchanged.

## 5.4.0 · 2027-01-01

- Automatically reserve and finish supported browser visits with the optional Playwright helper. Use public HTTPS pages or source IDs, or wrap a single action in an authorized synchronous Playwright tab.
- Work on another approved provider during short waits and resume pending visits within the wait budget. Stop for login, access restrictions and rate limits. Failed visits are never retried automatically.
- Preserve v5.3.0 cooldowns and active reservations. Suppress repeated public page visits for 24 hours using local fingerprints. Check progress by task key without saving browser content in the limiter.
- See [browser setup and limitations](https://github.com/tjg16/AI-Genealogy-Research-Assistant/blob/v5.4.0/modules/AUTOMATION.md#automatic-browser-pacing). The public reader handles static pages. Other browsers and standalone Markdown users still need manual pacing.

## 5.3.0 · 2027-01-01

- Coordinate research across projects on one computer. Online searches and checks share one active reservation per provider, minimum delays and rolling hourly limits. Use `scripts/rate_limit.py` to inspect or tighten a provider’s limits.
- Suppress repeat successful requests for 24 hours using local fingerprints. Keep raw queries and search results out of the limiter database.
- Honor server retry delays, pause on rate limits and outages, and increase the wait after repeated timeouts. Access restrictions require manual review. No background retries.
- Use browser reservations and checkpoints to resume after interruptions. Browser protection depends on following the guide. Standalone Markdown users track requests manually.

## 5.2.0 · 2027-01-01

- Choose from 201 sources, including collections for every US state, Washington, DC, and five territories. New guides cover Puerto Rico, Southern manuscripts, Civil War letters and digitized newspaper discovery.
- Check saved evidence first and open one relevant collection at a time. The skill no longer preloads research sites.
- The offline `discovery.py route` command now suggests at most one source by default. Use `--all` to restore the full candidate list and repeat `--skip ID` to exclude sources already checked.
- Reject duplicate source addresses during builds. The Florida militia rolls now use one ID, `flmuster`, with separate search periods for 1835–1842 and 1856–1858. Replace `flmuster2` and `flmuster3` with `flmuster` in saved commands.

## 5.1.0 · 2027-01-01

- Automatically route requested family photo repairs to [AI Photo Restoration Assistant](https://github.com/tjg16/AIPhotoRestorationAssistant) 1.x. Install its local runtime and models separately.
- Preserve each master and verify one private JPEG, both checksums and the engine version. Existing family projects and rollback commands remain compatible.

## 5.0.0 · 2026-12-31

- Choose collections by jurisdiction, year and record type. Search Chronicling America and Internet Archive with explicit online access. Check search failures against known records.
- Follow regional guides for US, Southern, British, Irish, European and global research. Explore alternate names, newspapers, changing boundaries and unindexed records.
- Compare independent transcriptions and GEDCOM revisions locally. Check Julian dates, media signatures, repeated ancestry paths and three-pair DNA segment intersections.
- Existing projects remain compatible. Back up customizations and explicitly install this major upgrade once.

## 4.14.0 · 2026-12-25

- Read life stories without interruption. Sources are numbered, listed once at the end and share their numbers with the facts beside the story.
- Show plain place names. Notes about approximate map pins become a small marker, with the full note on the place page. Places that differ only by that note share one page and are grouped under the right state or country.
- Shorten people cards to one relationship or home. Family figures show the ten largest entries, hide empty sections and use a menu to compare lives.
- Show distances in miles in family figures, migration and place pages. Weather guidance now asks for American units and keeps the source's own figure when it used another unit.
- Label graduation events in words. Existing Atlas.json files remain compatible.

## 4.13.1 · 2026-12-25

- Leave quoted or bracketed nicknames out when the ancestor fan shortens a long name, and keep suffixes such as Jr. with the surname.
- Keep space between the place trail and the buttons on profiles with a single dated event. Existing Atlas.json files remain compatible.

## 4.13.0 · 2026-12-25

- Redraw the ancestor fan. Names and years curve along the inner rings and read outward beyond them, long names wrap or shorten to fit, and each grandparent's line has its own shade.
- Point to, focus or select an ancestor to light the line back to the center and read it below the chart.
- Open the fan at the deepest recorded generation, up to five. Outline only the first missing ancestor on each line instead of filling whole rings with blank segments.
- Hide names too small to read until the reader zooms in. Print the fan on one landscape page. Existing Atlas.json files remain compatible.

## 4.12.0 · 2026-12-25

- Redesign the family atlas and website editions. Lifelines draws every dated life on one scale. Drag, use the slider or play the years to see who was living, their approximate age and where they were last recorded.
- Add an Explore page, a page for every recorded place, a family names index, a calendar of birthdays and anniversaries, and charts of lifespans and births.
- Rebuild person pages around a clickable life strip, a place trail, a facts sheet that marks which recorded events link to a source, grouped relatives, ages on the timeline and section links.
- Add Quick find across people, places, years, names and sources with the / key or Command/Control-K. Hover or focus a relative for a short preview.
- Replace the inverted dark mode with a designed dark palette. Show dates in plain words and leave the stored values unchanged.
- Give public editions a visitor presentation without research prompts, and accept an optional website title. Existing Atlas.json and Casework.json files remain compatible. No migration is required.

## 4.11.0 · 2026-12-25

- Follow dated migration stops, compare family statistics and overlapping lifetimes, and print illustrated four-part personal booklets.
- Add cited weather context, place histories and a photo workshop with reviewable candidate suggestions. Retain approved corrections across reimports with identity and field checks.
- Export separate offline website folders and ZIPs with selected private media or an allowlisted public edition. No automatic upload, outside enrichment service or migration required.
- Include a storytelling guide, updated demo, privacy tests and browser checks.

## 4.10.0 · 2026-12-24

- Introduce a compact skill entry point with on-demand guides, paged results and focused research packets. Retain the standalone guide and prior case files.
- Add branch planning, five research stages, gap prioritization, household batches, local-only work and reversible stage review.
- Check citations, age conflicts, relationships, dependencies and derivative sources. Draft cited biographies and inspect progress in the atlas.
- Screen staged publication files locally and check the release downloads in CI. Include fictional regression tests and a reproducible token analysis.

## 4.9.0 · 2026-12-24

- Add an optional local research journal, repeat detection, namesake exclusions, rival predictions, coverage checks and search efficiency summaries.
- Save dated film landmarks, coordinate local task leases and track repository access holds without background requests.
- Compile reviewed Markdown briefs by person, surname, location or question. Preview and apply guarded Atlas.json updates with checkpoints and automatic rollback.
- Include a blank journal, fictional exercises and offline package tests. Existing projects, queue files and Atlas snapshots remain compatible.

## 4.8.4 · 2026-12-23

- Check published stable skill releases at startup, with a 24-hour cache, daily same-version update notices, numeric version comparison and nonblocking offline/error behavior. Failed online checks back off for one hour.
- Add notify (default), explicitly opted-in automatic same-major installation, off and one-time install modes. Keep preferences and backups outside the installation and research archive, with no family data sent to GitHub.
- Verify official release locations, ZIP checksums, per-file installation manifests, package paths, versions and Python syntax. Preserve local additions, block modified managed files and source checkouts, and stage updates with verified backups and rollback on failed replacement.
- Package the updater and deterministic installation manifest. Document host reload requirements, manually uploaded skills, first-time upgrade limitations and launcher-based checks. Add offline tests for caching, opt-in installation, local edits, archive preservation, malformed packages, locking and rollback.

## 4.8.3 · 2026-12-23

- Introduce a welcoming atlas homepage, family-line and birth-year filters, and browser-saved favorites with a session fallback when storage is blocked.
- Extend the fan and expandable pedigree to eight ancestor generations, with fan zoom, person previews and recentering. Add conversational profiles and copyable profile links.
- Put images, PDFs and transcripts beside record summaries, supported facts, metadata, credits, related documents and transcription/translation panels. Preserve preview, zoom, rotation and image comparison controls.
- Add Stories and All events timeline views with source thumbnails, fixed-reference relationship labels, and generation-gap summaries with next-record plans, distinct-ancestor counts and cycle detection.
- Omit labeled grade, path and informant commentary from web data while retaining the source snapshot, original transcriptions and legitimate source locators.
- Expand international research routing, require Find a Grave individual and linked-family review, and preserve permitted headstone and obituary images with source links and credits. Clarify index-only evidence, indirect proof, generation-gap planning and task-created browser tab cleanup.
- Add fictional regression cases for rich record references, uncertain readings, alternate parentage, repeated ancestors, cycles, mobile reading, document controls and saved favorites. New display fields are optional; existing atlas snapshots continue to work.

## 4.8.2 · 2026-12-23

- Compare the fictional GEDCOM export against FamilySearch’s official 7.0.18 structure and cardinality tables. Stop publication when the upstream release changes until compatibility is reviewed.
- Show the family tree, fan, research dashboard and historical map in a guided tour. Add platform choices, example prompts, upgrade guidance and corrected counts for 25 templates and 21 sections.
- Generate version and count labels with the packages. Test changes and verify release downloads before publishing each new version.
- Refresh the assistant description and link the official GEDCOM repository. Existing projects need no migration.

## 4.8.1 · 2026-12-23

- Match international events against automatically downloaded, checksum-verified CShapes country and territory data. Preserve local overlays and the U.S. atlas. Report coverage gaps, support offline reuse and keep project information out of download requests.

## 4.8.0 · 2026-12-23

- Prefer public, free and no-cost government records before subscription fallback.
- Add ten research modes, offline queue and proof reviews, file history, OCR and media audits, and optional consent-based DNA match analysis.
- Add the Research and Kinship views, year and branch controls, modern comparison, international layer import and expanded family book.

## 4.7.3 · 2026-12-23

- Follow event dates through U.S. county, state and territory changes. Compare a year or switch to Census 2024 counties offline.
- Retain automatic permitted evidence saving and startup checks.

## 4.7.2 · 2026-12-23

- Added offline borders and reference labels, zoom and pan, selectable event layers, place summaries, source links and per-event coordinate checks.
- Extended startup checks to every ordinary project directory. Continue saving authorized documents automatically without per-record prompts.

## 4.7.1 · 2026-12-23

- Check scoped permissions at startup, save permitted evidence without repeated prompts and log exceptions. Added a local access checker and tests. Use patch increments for routine releases.

## 4.7.0 · 2026-12-23

- Added draggable ancestry, zoom, per-branch expansion, a responsive person panel and reduced-motion transitions.
- Added residence playback, image magnification and comparison, event-based biographies, printable profiles and a family book.
- Included a portable fictional tour and regression checks. The project data format remains compatible with 4.5.0.

## 4.6.0 · 2026-12-23

- Added a modern family archive with a focus panel, searchable places and dates, family groups, timelines, a linked source index and a media inventory.

## 4.5.0 · 2026-12-23

- Added a local FamilyTree.html refresh to the close of every research run. The Python helper bundles a traditional tree, fan chart, searchable people, linked records and an offline residence map.
- Added a fictional atlas snapshot, media validation, protected refresh behavior and navigation tests. The research-state schema remains unchanged.

## 4.4.0 · 2026-12-23

- Added a local Python writer for a documented subset of FamilySearch GEDCOM 7.0.18, a fictional input and export checks. The skill ZIP includes the helper. The project-state schema remains unchanged.
- Added checks for malformed dates, invalid references, missing media, accidental overwrites and unsupported data.

## 4.3.1 · 2026-12-23

- Require saving every permitted person-linked file in the selected project, verifying it at its final path and linking it from each relevant profile.
- Add routing for non-photo media, shared records, partial downloads and a per-run inventory check. Existing project folders can be mapped in place.

## 4.3.0 · 2026-12-23

- Renamed the skill to AI Genealogy Research Assistant. The new identifier is `ai-genealogy-research-assistant`.
- Distributed the same research guidance as a self-contained skill, standalone Markdown and 19 editable modules. Included 22 blank forms, a reproducible offline builder, checksums and test cases.
- Added cross-platform update instructions and the MIT license. Research rules and project-state schema remain compatible with 4.2.

## 4.2

Added numbered uncertainty review, saved responses and reversible working-date corrections based on independent evidence.

## 4.1

Included living people by default and added Social Security number handling.

## 4.0

Introduced the research-only workflow, external browser handoff, action list, dashboard, coverage tracking and portable project templates.
