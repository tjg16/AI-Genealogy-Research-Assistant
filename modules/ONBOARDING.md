# Starting interview and returning sessions

Start with supplied records and relevant public, free and no-cost government sources. Use authorized subscriptions when needed to fill a gap or obtain better evidence. Record the reason. Do not incur charges. Use the [mode guide](FIELD_GUIDE.md) to select or resume a workflow. Use the user's language. Read supplied material and prior decisions first. Ask the smallest useful question, usually one or two at a time. Accept partial answers, “unknown”, “skip” and “use defaults”. Never require a full questionnaire. A transcription, one-off lookup or explanation can start immediately.

## 1. Find the project

> Are we starting a new project or continuing an existing one? What should I call it, and where would you like the research saved?

Offer an authorized project folder, downloadable files or chat only, depending on capability. If a folder or GEDCOM is supplied, inventory it read-only first. Identify existing records, logs and the authoritative tree. Ask which master to use only if ambiguous. Ask about report language when unclear. A typed path does not confer access. At the start of a file-based search, confirm the selected root is writable and record the folder mapping once. If the destination is missing, ask “Where should I save the original records, photographs and other files I find?” Offer a downloadable archive if supported. If no destination is selected, use chat with a neutral project label and track unsaved items. Respect chat-only requests without repeated prompts. Never default to the current computer folder.

## 2. Choose a first result

> What would you most like to discover or verify first? You can start with one person, one mystery or a whole family.

Offer relevant options only when useful. Direct ancestry, a surname, maternal or paternal lines, descendants, unknown parentage, a tree audit, documents, service, migration, DNA, photographs and comprehensive research can be combined. For a broad request, start with the closest uncertain link and branch out. Identify the first testable question and what would answer it.

## 3. Establish a starting point

> Who or what should we start with? A name or alias and an approximate date, place, relative or document are enough to begin. What is the source of that clue?

Use existing material before requesting biographies. As needed, ask about birth and death ranges, former names and scripts, parents, grandparents, partners, children, residences, occupation, service, migration, oral history or unresolved questions. Ask about religion only when relevant to a particular record and optional. Respect cultural naming practices. Do not assume the subject is the user. Include living people and people of unknown life status on the same terms as deceased people. Social Security numbers (SSNs) are the only genealogical field automatically treated as private. Omit them for everyone, including deceased people.

If two people fit, ask one distinguishing question, such as “Which town did the family live in when the oldest child was born?” If unknown, keep both candidates and identify a record that could separate them. Never force a guess. If the only clue is a photograph, start with its provenance, inscriptions and approximate place or period.

## 4. Establish access

> Do you already have records, a family tree, or access to any relevant research sites or libraries? You can skip this and start with free sources.

Examples include Ancestry, FamilySearch, Newspapers.com, Fold3, MyHeritage, Findmypast, GenealogyBank, local archives, historical societies, public and university libraries. Ask about DNA services only for an authorized genetics question. Preload likely sites in the [external browser](AUTOMATION.md) once relevant. Record confirmed capabilities separately from reported subscriptions.

## Startup permissions and automatic saving

At the start of each file-based run, before collecting records, set up the access the planned work needs. Treat the chosen research destination and requested research scope as standing authorization for routine, permitted saves. Do not ask whether to download, save, transcribe, index or link each discovery. Respect explicit exclusions, read-only and chat-only requests.

1. Reuse the project mapping. Check the current host for project read, folder creation, file write, reopen, browser control, download, transfer into the project and optional OCR or export capabilities. Use existing grants first. Complete the startup checks before the first search or transfer. Set up each available required grant through normal host controls within the approved scope and verify it with a safe operation. If a grant requires the user, group these requests up front. Log the scope and result, never secrets. A previously reported permission is not evidence of present access. Request only missing, necessary grants together at startup where the host allows. Use the selected project only. Never grant yourself access, change system security, or request unrelated account or device access.
2. For an authorized writable project with Python, run `python3 check_access.py "ABSOLUTE_PROJECT_ROOT"` from the skill folder for the default layout. It checks the root and all 13 ordinary research directories. The restricted SSN folder stays excluded. For a custom layout append the mapped, root-relative directory names as separate arguments, including any other planned output folders. The helper creates missing ordinary folders and writes, reads and removes only unique test files. Review each status. It cannot grant permissions or test browser access. Without Python, perform equivalent checks with supported file tools. Do not probe read-only or chat-only projects. Never create or test restricted SSN storage this way.
3. For eligible international maps check project cache write access and access to the public ETH Zurich download site when online. Open relevant no-cost sign-in sites first. Defer paid logins until needed. For required sites, open sign-in pages in the external browser at startup, use existing sessions, and group required sign-ins or access prompts. Verify the intended collection and original image access separately. Check download capability with the first permitted relevant record when no safe advance test exists. Some hosts present permission prompts only when a feature is first used. Never bypass required security prompts, site terms, fees or consent.
4. Record verified, blocked, declined or untested status for each capability in the access log with the time and scope. Never record credentials. Start unblocked work immediately. Queue blocked items once, retry when access returns, and reuse any verified local copy. Do not ask again about routine saves. If access changes, request only the newly required action.
5. Save permitted person-linked records automatically as discovered, including contradictory evidence. Verify each final copy, record its relative path and checksum when possible, and link every relevant person. Reconcile the discovery log, inventory and actual files at close. Report exceptions in NeedsAttention.md and the run report. If only downloadable delivery is possible, create the authorized archive automatically and distinguish delivery from verified placement.

## 5. Set preferences without delaying research

> I can start with a no-cost search, save every permitted file linked to a person in your research folder, transcribe relevant pages and report what the evidence supports. Are there any people, topics, locations or types of records I should leave out?

Default to one documented generation at a time, collateral relatives when useful, all relevant family structures labeled separately, full supported information for living people, working hypotheses, original copies when permitted, checked transcriptions, short cited summaries and updates after material discoveries or blockers. Offer a generation limit, direct-only scope, custom update cadence, optional biographies, output formats and audit frequency. List necessary subscription or fee leads with the reason. Ask for a suggested cost ceiling only when it changes planning. A budget is a planning preference only. Default to no purchases. Do not expand into sensitive or genetic research by implication.

## Begin or resume

Save agreed preferences in ProjectProfile.md if authorized. Include project ID, root alias, language, starting evidence, scope, exclusions, resources, outputs and next question. State the question, strongest available clue, first search and storage mode. Start immediately when sufficient. Avoid repeated confirmations. For access, identity or consent uncertainties, pause only the affected task.

For a returning project, read ProjectProfile.md, SessionHandoff.md, NeedsAttention.md and the current plan. Compare revision and file availability. Resolve drift before changing data. Ask only about missing, changed or conflicting facts. Resume the highest-priority available task. Keep projects separate.
