# Research workspace and recovery

Use paths relative to the user-selected project root. Keep the owner’s identity out of filenames, commands, sample paths and default labels. Use portable project and record IDs. Keep subjects’ names inside authorized research data and preserve original source filenames in the source register after checking for SSNs. Use relative paths in logs and exports. Never embed a device username.

Root files are FamilyTree.html, ProjectProfile.md, ResearchPlan.md, ResearchDashboard.md, NeedsAttention.md and SessionHandoff.md. Copy blank templates only when needed. Map existing equivalents without moving original files. A conversation-only project can return these sections inline.

| Relative folder | Contents |
|---|---|
| 01_FamilyTree | Original GEDCOM snapshots, working data and accepted tree |
| 02_Individuals | Stable person IDs, profiles and timelines |
| 03_OriginalRecords | Document scans, complete PDFs, register pages, clippings, certificates and other documentary files grouped by record type and asset ID |
| 04_Photographs | Portraits, family photos, grave marker photos and albums. Keep original images separate from derivatives and identification notes. |
| 05_Transcriptions | Raw OCR, verified text and translations |
| 06_ResearchLogs | SearchLog.md, AccessLog.md, Coverage.md and locality notes |
| 07_EvidenceAndCitations | SourceRegister.md, Evidence.md and asset inventory |
| 08_ConflictsAndHypotheses | Conflicts.md, BrickWalls.md, candidate comparisons and rejected hypotheses |
| 09_ProofsAndReports | Proofs, biographies and research reports |
| 10_StructuredData | Atlas.json, validated JSON or SQLite, schema, ID mappings and ProjectState.json |
| 11_Exports | Dated research copies, handoffs, validation and loss manifests |
| 12_Backups | Snapshots, checksums, restore records and reversal maps |
| 13_SSN_Originals | Only necessary unredacted originals containing SSNs. Exclude this folder from ordinary copies and exports. |
| 14_OtherMedia | Permitted recordings, interviews, videos and other person-linked media grouped by type and asset ID |

Classify by content. A census page saved as a JPEG belongs with documents. A portrait belongs with photographs. Store transcriptions and OCR under 05_Transcriptions and link them to the original. Use these folders or their mapped equivalents under the active research root. Create missing subfolders as needed within the authorized root. Keep actual research files out of the skill, source repository, template distribution and unrelated projects.

A folder name provides no access control. If protected storage is unavailable, do not copy SSN-bearing originals. Keep one source of truth per dataset. Generate reports from it and note the revision. Follow [data structure](DATA_MODEL.md). Record any existing folder mapping once.

## Before and after a write


1. Confirm path, file identity, current revision and write authority. Preserve any unrelated work. For a new case, inventory originals and calculate SHA-256 digests.
2. Protect any SSN-bearing backup under the SSN rules. Before modifying a GEDCOM, register, database or master log, take a consistent snapshot under 12_Backups. Use UTC timestamp with seconds, unique revision suffix and original filename. For an active database use a transaction-safe backup mechanism. Verify the snapshot opens and matches expected contents.
3. Produce a proposed semantic diff including affected people, links, assertions, citations, sensitivity changes and rollback steps. Recheck the base revision immediately before applying. Stop affected writes on drift.
4. Stage changes on a copy. Run [checks](QUALITY_ASSURANCE.md). Use one writer and an atomic replacement or transaction. Reopen the result and record its digest, actual changes and test outcomes. Never replace an original export.
5. Maintain an independent protected backup in an approved location. Test restoration to a separate directory periodically and before migrations. Verify digests, counts, relationships and sample media. Record the last successful restore and unresolved exceptions.

If write access is unavailable, return proposed changes and handoff text. Do not claim persistence.
