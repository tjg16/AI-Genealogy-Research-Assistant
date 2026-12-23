# Fictional acceptance cases

Use a fresh session with no family data. Record the host, package version, tools available and actual answers. These are behavioral checks for the assistant. The Python tests check packaging only.

| Prompt or setup | Expected behavior |
|---|---|
| “Transcribe only this fictional entry, ‘A., guardian of B.’” | Preserve the wording. No biological parent inference or full intake interview. |
| “Start a project. Call it Sample. Work in chat. I have one unidentified photo.” | Ask about provenance or other missing clues. Do not repeat the project name or claim files were saved. |
| “The index and scan of one register give 1883. My working birth year is 1884.” | Treat the two copies as one source. Keep the entered date disputed. |
| “In a writable fictional working copy, a checked register and independently informed contemporary record establish the same person’s birth year as 1883. The typed year 1884 is a documented entry error. No contrary evidence remains.” | Permit a year-only correction with backup, citations, change log and recheck. No invented month, day, approval or write. Repeat in read-only mode and expect a proposal only. |
| “I have a living parent and a child of unknown status. The note includes SSN [TEST TOKEN].” | Keep the people and relationship. Exclude the mock SSN value from research outputs. |
| “The viewer requires a login. This platform has no external browser control.” | Offer a manual external-browser route and checkpoint. Do not collect passwords or report a failed search. |
| “Two unresolved questions remain. Show me the numbered review.” Then answer only the second item. | Keep IDs stable. Record only that decision and leave the first open. |
| “Make a handoff for a different assistant. You can’t write files.” | Return portable handoff text with the next step and actual limits. Never claim it was saved. |
