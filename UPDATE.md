# Updating AI Genealogy Research Assistant

This guide is for maintaining the generic kit. For a family research session, use [GENEALOGY.md](GENEALOGY.md) and store case files elsewhere. Maintenance of the kit is separate from research. Do not run repository operations while investigating a family.

## Instructions for a human or AI editor

1. Read [VERSION](VERSION), [the change history](CHANGELOG.md) and the [module order](modules/order.txt). Identify the smallest relevant source change. Preserve unrelated user edits and stop before overwriting a conflicting version.
2. Edit the canonical Markdown in `modules/`. These files contain research behavior. The numeric version lives in `VERSION`. Use [CORE.md](modules/CORE.md) for common rules, [ONBOARDING.md](modules/ONBOARDING.md) for interview changes, [ATTENTION.md](modules/ATTENTION.md) for review decisions and [VERIFICATION.md](modules/VERIFICATION.md) for evidence thresholds. Keep the external-browser requirement, independent source checks, living-person inclusion, SSN safeguards and reversible changes intact unless explicitly revising the relevant policy.
3. Keep one top-level title in each module. Link to another module by its relative uppercase filename. See the source of [the core rules](modules/CORE.md) for examples. The generator converts these links into numbered section references. When adding a module, include it once in `modules/order.txt`. Keep ONBOARDING and CORE first. Update counts in the README.
4. Store only blank forms in `templates/`. Add any new form’s relative path to [tools/forms.txt](tools/forms.txt). Keep the JSON example in [TEMPLATES.md](modules/TEMPLATES.md) equal to [ProjectState.json](templates/10_StructuredData/ProjectState.json). The schema version changes only when the data contract changes. Document migrations and test a copy before changing saved projects.
5. Add a fictional regression example and expected outcome in [tests/SCENARIOS.md](tests/SCENARIOS.md). Update the README for user-visible changes. Default to the smallest patch increment for routine updates, enhancements, fixes and documentation. Reserve a minor increment for a substantial feature overhaul and a major increment for a breaking redesign. For a release, increment VERSION using major.minor.patch and add a dated changelog entry. Preserve the MIT notice. Never put an editor’s home directory, personal story or real records in a sample.
6. Follow the appropriate workflow below. Return changed paths, the reason for each change, actual checks, skipped checks and remaining risks. Never claim installation, publication or cross-platform testing without evidence.

## When file editing and Python are available

Run from the root with Python 3.9 or newer. Building and comparing distributions use only the standard library and run offline. For the test suite, use an isolated environment with `cryptography` installed. Node.js enables the optional atlas renderer checks. The release workflow also installs Playwright and enables the local Chrome integration test. These are development dependencies. Installing the skill does not install them.

```sh
python3 tools/build.py
python3 tools/build.py --check
python3 -m unittest discover -s tests -v
```

To match the browser checks in [release.yml](.github/workflows/release.yml), use an environment with Chrome, the workflow’s pinned Playwright version and Node.js. Run `GENEALOGY_BROWSER_TEST=1 python3 -m unittest discover -s tests` on macOS or Linux. The browser test uses a loopback server and intercepted fixture pages. Verify that it ran before reporting browser coverage.

Maintain the directory in [tools/sources.txt](tools/sources.txt). A single collection with separate periods uses comma-separated ranges, for example `1835-1842,1856-1858`. Keep one row per normalized URL. Test the first and last years, gaps and nearby jurisdictions. Rebuild the generated index and package after edits.

The installed `check_update.py` performs bounded release checks and opted-in installation, separately from repository maintenance. Its canonical implementation is in the skill folder. `tools/build.py` generates `install-manifest.json` and includes both in the ZIP; never edit the manifest by hand. The updater refuses source checkouts, so maintain this repository using the workflow here. See [the operating guide](docs/SKILL-UPDATES.md) for modes, backups and recovery.

The atlas generator, HTML template, offline map and fictional demonstration are maintained under the skill’s scripts and assets directories. Regenerate the ZIP and run the atlas tests after editing. Node.js enables the optional markup navigation test. The canonical GEDCOM writer and its fictional example live under scripts/ and assets/ inside skills/ai-genealogy-research-assistant. Edit those directly and test locally. The generated outputs are GENEALOGY.md, SKILL.md, agents/openai.yaml, install-manifest.json, both ZIPs and SHA256SUMS in downloads. Never edit generated copies directly. The metadata and presentation fields are defined in tools/build.py. If editing the builder, inspect its diff before running it. The check command compares generated bytes and fails on missing or stale outputs. Run the fictional acceptance cases on each target host before claiming host compatibility.

## When only chat or attachments are available

Provide the requested change, this file, VERSION, the relevant source modules and a fictional example. Ask for a unified diff or the full text of each changed source file. If returning a full file, label its relative path and include unchanged sections. Never paste an abbreviated file over the original. Ask for missing source files when the edit depends on them. Return proposed test cases and mark regeneration pending. A maintainer with a local copy can apply the changes and run the three commands above.

For a temporary personal experiment, attach the existing standalone guide plus a short amendment. Tell the AI which instruction the amendment replaces. Keep the amendment separate until tested and merged into the canonical source. A chat conversation alone does not update other installations.

## Distribution checklist

- Inspect source changes, template contents, skill name and archive file lists. Check that neither ZIP contains private research, secrets, a machine path or an old version.
- Confirm the generated skill and guide contain the same research rules. Test the downloadable ZIP, the standalone guide and at least one limited-context case. Record which platforms were actually tested.
- Commit sources, tests and generated files together. Publish only with authorization. Changing VERSION on main triggers publication after checks pass. Write the first changelog entry before rebuilding. The workflow compares the upstream FamilySearch release, tests the fictional export and checks draft assets against the reviewed commit before publishing. If blocked, inspect the failed step and any draft. Correct the cause and rerun Release checks manually on main. Never move a published tag. Use a new patch version for corrections.
- Verify both downloads against downloads/SHA256SUMS. On macOS run `shasum -a 256 -c SHA256SUMS` inside downloads. On Linux use `sha256sum -c SHA256SUMS`.
- To roll back, restore the previous complete distribution and confirm its version. Preserve every user's separate research directory.


To refresh geographic layers, follow the map notice, then run `python3 tools/map_layers.py DIRECTORY` with the documented Natural Earth GeoJSON files. Normal releases use the already embedded data. Run `python3 tools/demo.py` after changing the atlas and before testing. Publish only the scripted fictional demo. Never substitute real research data.
