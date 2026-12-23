# Contributing

Start with [the update guide](UPDATE.md). Open a change for one problem at a time. Describe the question, the current response, the expected response and what evidence distinguishes them. Use invented names, places and dates. Never post a live family file, screenshot, session link or identifying information.

For a new regional research method, specify the jurisdiction, dates of coverage, access limits and why the source helps separate rival explanations. Cite the official catalog where available. Keep rules usable in other regions. Do not copy restricted records into the repository.

For an implementation change, include a reproducible test. For an instruction change, provide a fictional scenario, expected behavior and an example of a failure. Report the platform you actually tested and any capabilities it lacked. Review generated files and checksums. Submit source and matching outputs together.

If a private record is exposed, avoid quoting it in an issue. Use a private reporting channel offered by the repository owner. Contributions are distributed under [MIT](LICENSE).

## Release verification

For atlas changes, regenerate the fictional demo, run the gallery workflow and inspect the captured core views and record reader before replacing docs/images. Run python3 tools/check_gedcom.py with authenticated GitHub CLI for upstream validation. For offline testing, pass --tables with the directory containing the official substructures.tsv and cardinalities.tsv. Only the online check detects a new upstream version.
