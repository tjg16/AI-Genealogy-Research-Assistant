# AI Genealogy Research Assistant

Trace a family line, check a disputed relationship, or make sense of a folder full of historical records. This open-source kit gives an AI assistant a research method, a way to document evidence, and a place to record what still needs work.

**[Download the skill](downloads/ai-genealogy-research-assistant.zip?raw=true) · [Read the standalone guide](GENEALOGY.md) · [Download 22 blank forms](downloads/research-templates.zip?raw=true) · [See what changed](CHANGELOG.md)**

This is a set of instructions and templates. You can start with a single document or a half-remembered name. You don’t need a subscription, a GEDCOM file, a GitHub account or Python to use the research instructions.

## Start in two minutes

1. Choose **one** setup below. If you’re unsure, open [GENEALOGY.md](GENEALOGY.md), download the raw file and attach it to a new chat.
2. Copy this prompt and replace the example with your own question. Keep your research outside this public repository.
3. Review the first search plan. Tell the assistant which family clues are recollections and which come from documents. If something is unknown, say so.

> Use AI Genealogy Research Assistant for this session. I want to identify the parents of someone who appears in a marriage register around 1890. I have a photo of the entry. Start with what the record actually says, ask only for missing details and show me the strongest next search. Work in chat until I choose a folder.

### Choose the format your AI supports

| Available feature | What to use | How to start |
|---|---|---|
| Skill ZIP import | [Skill ZIP](downloads/ai-genealogy-research-assistant.zip?raw=true) | Import this ZIP using your app’s skill manager. Select AI Genealogy Research Assistant. |
| Folder-based Agent Skills | [Skill directory](skills/ai-genealogy-research-assistant/) | Copy the entire `ai-genealogy-research-assistant` directory into the host’s configured skills location. Keep the folder name intact. |
| File attachments or project knowledge | [Standalone Markdown](GENEALOGY.md) | Attach the file, ask the assistant to follow it and confirm the version it can see. |
| Text-only chat or small context | [Core](modules/CORE.md), [interview](modules/ONBOARDING.md) and [SSN handling](modules/PRIVACY.md) | Paste these sections into chat. Add the relevant [specialist modules](modules/) when needed. |
| Only one skill file is retained | [SKILL.md](skills/ai-genealogy-research-assistant/SKILL.md) | Supply the whole file, including its opening metadata. All 19 sections are embedded. |

For ChatGPT, Claude, Gemini, Microsoft Copilot, Grok and other assistants, choose the route your current account and app actually offer. Native skill support, context limits, browser access and file permissions vary. If a ZIP is rejected, extract it and use the Markdown route. GitHub’s **Download ZIP** contains the entire source project and is intended for contributors.

The display name is **AI Genealogy Research Assistant**. The portable identifier is `ai-genealogy-research-assistant`. Hosts that accept explicit skill mentions may use `$ai-genealogy-research-assistant`. Other hosts may show the identifier in place of the display name.

### Check your setup without personal data

> Using only this fictional example, a register says “Person A, guardian of Person B.” Does that establish biological parentage? Tell me which version of the guide you used. Do not browse or save anything.

A good answer records guardianship as stated, keeps biological parentage unresolved, suggests a record that might identify the parents and offers to review the outstanding uncertainty. If the assistant claims to have checked a real record, ask it to identify what it actually inspected. More examples are in [the practice cases](tests/SCENARIOS.md).

## What happens during a project

The interview adapts to your goal. A single transcription can start immediately. For a larger case, the assistant asks about the destination, the first person or document, approximate dates and places, existing research, available collections, language and boundaries. It accepts partial answers. A typed folder path alone does not grant access.

| You can ask | What you should receive |
|---|---|
| “Start with this census page.” | A transcription, uncertain readings, household relationships as recorded and an exact locator when available. |
| “Are these two people the same?” | A side-by-side comparison of dates, relatives, addresses and conflicting evidence before any merge. |
| “Verify the tree.” | A read-only audit of duplicates, dates, unsupported relationships, citations and missing files. |
| “Find supporting documents.” | Prioritized searches, original images where permitted, provenance and an account of unsuccessful searches. |
| “Research this service history.” | Separate timelines for the individual and unit, with gaps clearly marked. |
| “What needs attention?” | A short list of tasks that genuinely need your input. |
| “Create a handoff.” | The current question, verified conclusions, open conflicts, files, access gaps and exact next step. |

See [all example requests](modules/COMMANDS.md). These are conversational prompts. No special command syntax is necessary.

### How evidence changes the tree

A public tree can supply a lead. An index, the image it describes and a tree copying the index all point back to one record. The assistant traces these dependencies before deciding how much weight to give them.

- **Hypothesis** holds competing candidates and speculative relationships.
- **Working** holds supported conclusions that still need review.
- **Verified** holds human-accepted conclusions. A person’s identity, each fact, each relationship and the overall path have separate assessments.

In an editable working copy, two or more independently verified sources can justify correcting an entered date if they establish the same person, event and replacement at the stated precision and resolve material conflicts. A read-only audit only proposes the change. Originals remain intact. The report records old and new dates, citations and the reason. Identity merges and parent changes still require separate review.

Every run ends with **What is still uncertain** and an invitation to review it. Reply “yes” for numbered options. You can answer “1A, 3B” and leave item 2 open. A saved handoff preserves the item mapping for the next session.

### Browser access and preservation

For sign-in sites the instructions call for an external browser. When available, the assistant can open relevant collections early and resume after you sign in. Enter passwords and verification codes directly on the site. If browser control is unavailable, the assistant should give you a safe route and request the smallest permitted excerpt or image. An inaccessible record stays an access gap.

The kit covers historical jurisdictions, collateral relatives, military service, authorized DNA analysis, handwriting, OCR, photos, source dependencies and stalled research. It provides procedures for GEDCOM 5.5.1, GEDCOM 7, GEDZIP, CSV, JSON, SQLite, Markdown, plain text and PDF. Actual conversions, browsing, backups and file writes require tools on the host. No crawler, database engine, unattended service or paid access is included.

## Keep your research separate

**Only the generic instructions, software and blank forms belong in this repository.** Never upload a family tree, filled form, DNA results, private correspondence, credentials or images of family documents to a public issue or pull request. A file ignored by Git is not an access control.

1. Choose a separate folder you control. Copy the [blank forms](templates/) you need there. Existing research folders can be mapped in place.
2. Start with [ProjectProfile.md](templates/ProjectProfile.md) and [ResearchPlan.md](templates/ResearchPlan.md). Use [NeedsAttention.md](templates/NeedsAttention.md) for human decisions and [ResearchDashboard.md](templates/ResearchDashboard.md) for progress.
3. Capture the results in the [run report](templates/09_ProofsAndReports/RunReport.md). Keep [SessionHandoff.md](templates/SessionHandoff.md) and [ProjectState.json](templates/10_StructuredData/ProjectState.json) for the next session. For chat-only work, save the equivalent text yourself.
4. To switch platforms, provide the same version of the guide, a reviewed handoff and only the source material needed for the next question. Reconfirm file and account access.

The research rules include living people and people of unknown life status. Social Security numbers are automatically excluded, including partial values and numbers belonging to deceased people. Review embedded images, metadata and OCR before sharing anything. The instructions cannot guarantee automatic redaction. Respect authorization, consent, copying restrictions and the limits of your chosen provider. The assistant must not publish research, edit online trees, contact relatives or purchase records.

## Update or customize

**Using a newer version:** check [VERSION](VERSION) and [CHANGELOG.md](CHANGELOG.md). Back up any custom instructions. Replace the old skill or attachment, start a fresh session and repeat the fictional test. If migrating from `genealogy-research`, disable the old entry after confirming the new one works. The identifier changed. Leave existing family data and completed forms in place. The project-state schema can stay at 4.2 until a data migration is required.

**Changing the instructions with any AI:** give it [UPDATE.md](UPDATE.md), the relevant files from [modules](modules/), and the change you want. An AI with file access can rebuild the distributions. A chat-only assistant can return a focused patch or complete replacement module. A maintainer must review and rebuild before distribution. The kit never updates itself silently.

> Read UPDATE.md. Change only the relevant source module for the following request. Preserve unrelated research rules and add a fictional test. If you can run tools, rebuild and report the checks. Otherwise return a patch with file paths and list the checks still needed.

### For maintainers

Use Python 3.9 or later with the standard library. From the project root run these commands, using `python` or `py -3` if appropriate.

```sh
python3 tools/build.py
python3 tools/build.py --check
python3 -m unittest discover -s tests
```

The builder reads the ordered modules, version, license and approved blank templates. It creates the standalone file, skill folder, two ZIPs and [SHA-256 checksums](downloads/SHA256SUMS) locally. It performs no network operations. Review the resulting diff before contributing. See [UPDATE.md](UPDATE.md) for release instructions and [CONTRIBUTING.md](CONTRIBUTING.md) for examples and reporting guidelines.

## License

[MIT](LICENSE) covers this kit, including its blank forms. Retain the copyright and permission notice when redistributing it. The license grants no rights to records, subscriptions or material obtained from other sources.
