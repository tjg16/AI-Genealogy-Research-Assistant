# Context budget for 4.10.0

A normal research start uses 5,498 instruction tokens when the host reads the compact entry and three startup guides once. The complete 4.9.0 skill took 30,314 tokens before case material. The improvement depends on selective reading.

| Input | Baseline tokens | Scoped tokens | Reduction |
|---|---:|---:|---:|
| Entry alone | 30,314 | 838 | 97.2% |
| Start research | 30,314 | 5,498 | 81.9% |
| Check a claim | 30,314 | 8,158 | 73.1% |
| Plan a branch | 30,314 | 11,150 | 63.2% |
| Check all modules | 30,314 | 32,306 | -6.6% |
| Fictional tree versus P1 packet | 775 | 110 | 85.8% |

## What was measured

These are direct o200k_base counts of UTF-8 text, summed per input. The baseline is the Git tag v4.9.0. The first comparison isolates discovery cost. Start research adds ONBOARDING, CORE and PRIVACY. Checking a claim also adds VERIFICATION and QUALITY_ASSURANCE. Planning adds WORKFLOW, CASEWORK, RESEARCH_LOOP and AUTOMATION to startup. The last comparison uses compact JSON for the nine-person fictional atlas and its five-finding P1 packet. A packet points to supporting records and omits unrelated material. It cannot replace the records for verification.

These measurements exclude host prompts, messages, tool wrappers, calls, images, answer generation and cache discounts. They model input sizes, not bills or observed usage in a live investigation. Reading everything now costs 6.6% more. Hosts that always load every file will miss the savings.

## Working rules

1. Start with the entry and relevant modules. Refer to a module again only when the question changes or a detail is missing.
2. Use a person packet, the latest handoff and the relevant source IDs. Inspect an original once, preserving its exact page and transcription for later checks.
3. Group relatives sharing a record and use the journal to avoid duplicate searches. Avoid pasting whole registers, base64 images, unrelated biographies or entire previous conversations.
4. For a summary read the first page with its total. For full checks follow every nextOffset. Never truncate a conflicting reading, failed check or citation to meet a budget.
5. Measure a real session separately if the host exposes token usage. Keep input, output, repeated reads, unresolved questions and verified findings distinct.

## Reproduce

From a source checkout with the v4.9.0 tag, run `python3 tools/context_report.py` with the optional tiktoken package and o200k_base encoding available. Only the maintainer benchmark uses this dependency. The installed assistant remains standard-library only. No family data is sent to a model.
