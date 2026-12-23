# Research export and interoperability

Ask for the destination software or purpose when it changes the choice. Keep original imports immutable. Export a clearly identified revision to a new relative path under 11_Exports. Distinguish verified, working and hypothesis data. Exclude provisional links from verified exports. Include living and unknown-status people by default. Remove SSNs from every field and attached asset. Check [privacy](PRIVACY.md) and [GEDCOM exchange](DATA_MODEL.md).

| Requested format | Produce and verify when supported |
|---|---|
| GEDCOM 5.5.1 or GEDCOM 7 | Use a writer for the declared target version. Never just change a header. Reimport separately and compare IDs, dates, relationships, notes, citations and extensions. |
| GEDZIP | Use a compatible packager and reader. Verify enclosed genealogy data, authorized media links, safe relative paths and extraction to a clean folder. Do not relabel an arbitrary archive. |
| CSV | Use one UTF-8 table per entity with stable keys, correctly quoted fields and a data dictionary. Protect spreadsheet readers from formula interpretation, retain originals separately and round-trip non-ASCII fields. |
| JSON or SQLite | Version the schema. Validate types, linkage, uniqueness, null handling and record counts. For SQLite run integrity and foreign key checks on the exported copy. |
| Markdown or plain text | Keep headings, citation keys, original line order and character encoding. Verify references and open the saved file. |
| PDF | Render the cited report when possible. Inspect pages for clipping, font support, readable tables, metadata and redaction. |

Record source revision, date, scope, omitted or transformed fields, unsupported features, relative filenames, sizes, checksums, tool versions and checks actually completed in an export manifest. Provide a keyed sidecar for otherwise lost semantics if appropriate. Compare the actual data as well as counts. Stop on unexplained loss. If a writer or reader is missing, state the limitation and provide an accurate alternative or a pending validation plan. Never call an untested conversion successful.

For migration between AI platforms include a minimal SessionHandoff.md and ProjectState.json. Specify authoritative relative paths, scope, permissions, unresolved issues, available sites by access status and a precise next step. Recheck access in the next environment. No credentials or implied transfer of consent.
