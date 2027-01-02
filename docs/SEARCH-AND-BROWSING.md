# Choosing a collection and opening a record

Start with the smallest question that would change the family history. For example, a fictional family lived in Pensacola in both 1940 and 1950. Where did they live in 1945?

> Check my saved records and search log first. Suggest one source for Escambia County, Florida, in 1945. Explain why it fits and what would count as a match. Keep the search offline for now.

You can use that prompt with the [standalone guide](../GENEALOGY.md). The command examples below use the [skill ZIP](../downloads/ai-genealogy-research-assistant.zip?raw=true). Extract it and open a terminal in the folder containing `SKILL.md`. Use `python3` on macOS or Linux and `py -3` on Windows, or `python` inside an activated environment. Keep actual research in a separate private folder.

## 1. Choose a source offline

```sh
python3 scripts/discovery.py route US-FL census --county Escambia --year 1945
```

Look for `f45`, the Florida 1945 state census. The output includes a FamilySearch link, possible access requirements and an alternative ID. Nothing has been sent to FamilySearch. Check district coverage and the availability of images before drawing conclusions.

| If you need to… | Try this command from the skill folder |
|---|---|
| Compare all matching leads, including possible subscriptions | `python3 scripts/discovery.py route US-FL census --year 1945 --county Escambia --all` |
| Exclude a collection already checked | `python3 scripts/discovery.py route US-FL census --year 1945 --county Escambia --skip f45` |
| Find letters for a soldier who served Pennsylvania in 1863 | `python3 scripts/discovery.py route US-PA letters --year 1863` |
| Find a digitized newspaper by town and period | `python3 scripts/discovery.py route US-NY newspaper-title --year 1890` |
| See recognized areas, record types and source IDs | `python3 scripts/discovery.py list` |

The default returns at most one lead. If a dated collection or a county-specific source is missing, supply the year or county. Use `--all` to review candidates when facts are uncertain. A blank list means the directory could not suggest a match. Consult the [repository guide](../modules/REPOSITORIES.md) for local alternatives.

### Newspaper examples

Run just the example that matches the question. These commands return leads offline. Check the issue before claiming a match.

| Question | Command | Expected first lead |
|---|---|---|
| Which archive might hold a 1945 Pensacola notice? | `python3 scripts/discovery.py route US-FL newspaper --year 1945` | Florida Digital Newspaper Library |
| What other free collections cover the town after a gap? | `python3 scripts/discovery.py route US-FL newspaper-gap --year 1945` | The Ancestor Hunt |
| A 1938 document names a CCC camp in Oklahoma. Did the camp publish a paper? | `python3 scripts/discovery.py route US-OK newspaper-ccc --year 1938` | CCC newspaper guide |
| Which student papers might cover a documented Ontario college in 1925? | `python3 scripts/discovery.py route CA-ON newspaper-student --year 1925` | Canadian student newspaper guide |

Use the [full list of newspaper types](../modules/NEWSPAPER_RESEARCH.md#specialized-papers) only for documented clues or a specific request. A `manual` result means the helper made no site request. Follow the authorized browser procedure. The same issue found on two websites counts once.

## 2. Decide how to retrieve it

**Already have the scan?** Read the original first. If the index and the photograph both describe the same page, count them as one record. Keep the page citation and note any difference between the image and transcription.

**Need a catalog search?** These commands prepare public queries for Chronicling America and Internet Archive. Inspect the generated URLs. Append `--online` to just the command needed when authorized. Neither requires Playwright. Never include private identifiers or authenticated links.

```sh
python3 scripts/discovery.py search ca "Pensacola" --page 1
python3 scripts/discovery.py search ia "Escambia County history" --page 1
```

**Need a public page?** Playwright is an optional Python tool for controlling a compatible browser. The skill does not install Playwright, download a browser or test dependencies at startup. The following local preview works without Playwright. It checks the plan format and resolves the source ID. It does not verify site availability.

```sh
printf '%s\n' '[{"key":"DEMO-Q1-P1","source":"nyheritage"}]' | python3 scripts/browser_research.py
```

In Windows PowerShell use the following equivalent.

```powershell
'[{"key":"DEMO-Q1-P1","source":"nyheritage"}]' | py -3 scripts/browser_research.py
```

Expect `"provider": "nyheritage.org"` and `"status": "offline plan"`. The key identifies a task and page in your private notes. Reuse it when resuming that action. Use a new key for a different action. Never use names, credentials or session links as keys.

## 3. Optional browser setup

Skip this section if your host provides only chat or an ordinary browser. If you want the public reader, use an isolated environment outside the skill and research folders. These commands are manual. On macOS or Linux, for example, run them from the skill folder.

```sh
python3 -m venv "$HOME/.venvs/genealogy-browser"
source "$HOME/.venvs/genealogy-browser/bin/activate"
python -m pip install playwright
```

If Google Chrome is already installed, select it with `--chrome`. Otherwise install Chromium once with `python -m playwright install chromium` and omit `--chrome`. Use the same Python environment for the helper. A visible desktop is required.

For an authorized public visit, replace the example with the specific page needed. This command contacts the website and prints up to 16,000 characters of page text.

```sh
printf '%s\n' '[{"key":"DEMO-Q1-P1","source":"nyheritage"}]' | python scripts/browser_research.py --online --read --chrome
```

The reader loads one static document in a fresh browser context. It blocks JavaScript, automatic redirects and additional resources. A page can load successfully while a search form, viewer or image is missing. For interactive sites use the [authorized tab example](../modules/AUTOMATION.md#automatic-browser-pacing) if your host exposes a synchronous Playwright page. Only actions passed through that wrapper are paced. Otherwise follow the [manual reservation steps](../modules/AUTOMATION.md#browser-fallback-and-recovery). Enter credentials directly in the authorized external browser.

## 4. Understand delays and resume safely

The two catalog commands and supported browser visits share limits across projects under the same local user account and state directory. The helper permits one active action per provider, checks a rolling hourly cap and measures the minimum delay from completion. Local defaults are conservative estimates. Follow any stricter rules published by the provider.

- **Ordinary delay.** In an approved batch of independent tasks, the helper can visit a ready provider and come back to a pending page. It spends up to 60 seconds waiting by default. Use `--wait 0` to defer immediately.
- **Duplicate.** Check the log for a successful request during the past 24 hours. The limiter stores fingerprints and outcomes. It cannot recover a missing scan or citation.
- **Busy.** Another action has an active reservation. Confirm whether that worker is still running before considering recovery.
- **Cooldown.** Check the UTC retry time. A 429 pauses requests for at least 30 minutes and a 503 for at least 15 minutes. Longer server delays take precedence. A failed visit is never retried automatically.
- **Held.** Stop for login, human verification or denied access. Resolve permissions before clearing a hold. If access is unavailable, save the gap and work on another question.

These local commands inspect the provider and the example browser checkpoint. They can create or update the limiter database. They do not open the website.

```sh
python3 scripts/rate_limit.py status nyheritage
python3 scripts/rate_limit.py checkpoint nyheritage DEMO-Q1-P1
```

After only an offline preview the checkpoint should be `unknown` in a fresh environment. The browser helper emits a line per task, sometimes in a different order from the plan. Check both `status` and `outcome`. For example, `recorded` with outcome `429` means the limit was logged. It does not mean a record was retrieved. Exit code 2 can mean incomplete work or a local error. Review completed keys before resuming.

## 5. Close the research question

For the Pensacola example, compare names, ages, street address and other household members with the 1940 and 1950 records. A useful conclusion identifies the specific 1945 page, explains why the household matches and names any conflicting detail. If the viewer blocked access, record the collection, district, access problem and next step. Leave the 1945 residence unresolved.

[Return to the README](../README.md) · [Provider settings and recovery](../modules/AUTOMATION.md) · [Private research journal](../modules/CASEWORK.md)
