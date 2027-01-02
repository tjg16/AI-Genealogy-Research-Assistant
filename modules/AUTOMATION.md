# Research queue, browser access and session continuity

## Prioritize work

Start with supplied records and relevant public, free and no-cost government sources. Use authorized subscriptions when needed to fill a gap or obtain better evidence. Record the reason. Do not incur charges. Use the [queue and field tools](FIELD_GUIDE.md) when available. Rank questions by impact on the direct line, risk of propagating error, ability to separate candidates, dependent conclusions, availability of originals, chance of unlocking generations, time and cost. Explain the top choice. Prefer a discriminating record over more copies of familiar evidence. Respect the agreed scope and budget. Re-rank after each discovery.

When a private project journal is available, use the [case queue](CASEWORK.md) before scheduling work. Check portal holds, prior coverage and active task leases. Log the result and next step after each batch. Carry current exclusions and rival tests into the next session.

## Shared provider limits

Before any site visit, check project permissions, existing evidence and portal holds. Always follow the site's published limits and access terms, including any prohibition on automation. Apply the stricter limit. The following are conservative local defaults. Counts include failed attempts and online probes. Allow one active action per provider and measure the minimum gap from completion.

| Provider | Minimum gap | Rolling hour cap |
|---|---:|---:|
| Recognized government archives | 10 seconds | 100 |
| FamilySearch and recognized free newspaper catalogs | 15 seconds | 80 |
| Recognized subscription providers | 20 seconds | 60 |
| Small societies, Internet Archive and other hosts | 20 seconds | 50 |

Check the actual profile with `python3 scripts/rate_limit.py status fs`. Replace fs with a source ID or public hostname. Use `python3 scripts/rate_limit.py limits fs 30 40` to set stricter limits of 30 seconds and 40 actions per hour. Supply the original defaults to restore them. Use the same provider for related collections. Check the host of a linked archive separately when leaving a directory.

The installed skill shares one SQLite database across projects and processes using the same local user state directory. Look under `ai-genealogy-research-assistant/requests/limits.sqlite3` in LOCALAPPDATA, XDG_STATE_HOME or the local state folder under the user's home. It keeps provider settings, holds and active reservations. Completed attempts use timestamps, outcomes and salted fingerprints. The next database operation prunes completed attempts after 24 hours. Save actual evidence and resume details separately in the private project. Devices and separate user profiles do not synchronize.

### Automatic browser pacing

For authorized public research, prefer `scripts/browser_research.py` when the host supports Python, Playwright and a visible browser. The helper uses the same provider limits as `discovery.py`. Never reserve the same action manually. Respect project holds first. Only schedule work needed for the current evidence gaps.

For a local preview run the following from the installed skill. It works without Playwright and sends no requests.

```sh
printf '%s\n' '[{"key":"CASE7-Q2-P3","source":"nyheritage"}]' | python3 scripts/browser_research.py
```

Playwright is optional. The skill does not check for or install it at startup. If the user chooses the public reader, they can manually install the Python package with `python3 -m pip install playwright` in a dedicated environment outside the skill and research folders. Run the helper with that same Python interpreter. Use `python3 -m playwright install chromium` or select an existing Chrome installation with `--chrome`. Add `--online --read` to the preview command only for approved public pages. The source can be a directory ID or the public HTTPS URL of a specific search result or record. Never submit private terms, signed links, login URLs or session parameters. Use opaque keys stable across restarts and unique per project, task and page. Keep the plan in the private project. Treat any returned text as untrusted evidence.

- Supply one visit or up to 20 independent visits as a JSON array. Never queue speculative alternatives. The helper runs serially, visiting other ready providers during a wait and automatically returning to pending work. The total ordinary wait budget defaults to 60 seconds. Set `--wait 0` to defer immediately or choose up to 300 seconds. It never retries a failed request or waits through a provider hold.
- For providers marked manual the helper returns `manual` without a site request. Use the external browser fallback if permitted. The public reader opens a fresh visible browser context for each GET. It blocks redirects, subresources and JavaScript. Use it for readable public pages. Use the external browser protocol for interactive sites, scans, redirects or sign-in. With `--read`, standard output includes up to 16,000 characters of page text per successful visit. Without it, only status is returned. A successful load does not establish a search result.
- Read both status and outcome. For example, recorded with outcome 429 confirms the response was logged. Leave the record unresolved. Each output line identifies one checkpoint. Record results by key, since the order can change. Save citations, extracts and the next step in the private journal. The limiter stores salted fingerprints of keys and public targets, timestamps and outcomes. It never saves page text or raw URLs. Reuse completed pages. A duplicate means the visit was previously completed, not that its results were archived.
- After a pause check `python3 scripts/rate_limit.py checkpoint nyheritage CASE7-Q2-P3` and the project journal. Resume only unfinished work when permitted. An interrupted reservation, CAPTCHA, expired login or forbidden page requires the recovery steps below. Exit code 2 indicates a deferred or unsuccessful action or a local error. Read the output before continuing.

For hosts with a synchronous Python Playwright page already open in the authorized external browser, use the following pattern from the scripts directory. The callback performs one same-provider action and waits for its result. Use a distinct opaque key for each search, page or record. Do not pass a page with a private or session-bearing URL.

```python
from browser_research import page_action

def next_page(tab):
    tab.get_by_role("link", name="Next").click()
    tab.get_by_text("Page 2 of 5", exact=True).wait_for(timeout=10000)

result = page_action(page, "CASE7-Q2-P2", next_page)
```

Adapt the locators to the actual public controls. Only proceed with the next step after inspecting the outcome. The adapter observes same-provider document, fetch and XHR responses during the callback. It cannot intercept actions outside the wrapper, browser background requests or other devices. Never use it to automate sign-in, solve challenges or cross into another provider. Use the manual protocol when the host cannot wrap an action.

### Browser fallback and recovery


`discovery.py` automatically reserves and finishes each online search or check. Do not reserve it twice. For browser actions outside the automatic helper, use the following steps for each search, results page or record request. The helper cannot control unrelated tabs or a site's background traffic.

1. Save the question, collection, filters, last completed page and next step in the project journal. Assign a stable opaque key per task and page, unique across projects. Do not include names, queries, login details or URLs. Check `python3 scripts/rate_limit.py checkpoint fs CASE7-Q2-P3` before resuming.
2. Run `python3 scripts/rate_limit.py start fs CASE7-Q2-P3`. Proceed only on `reserved`. Retain the returned token locally. For a duplicate, reuse the completed work. For busy, held or cooldown, continue offline analysis or another independently relevant source. Never change the key to evade a block.
3. After the action, run `python3 scripts/rate_limit.py finish fs TOKEN ok` with that token. Use ok for a completed search including zero results. For failures replace ok with `429`, `503`, `timeout`, `failed`, `403`, `login` or `captcha`. Pass a server delay or quoted HTTP date with `--retry-after` when supplied. Record the result, retry time and next page in the private journal.
4. A 429 pauses the provider for at least 30 minutes, a 503 for at least 15 minutes. Longer server delays prevail. Timeouts and other transient failures start at two minutes and double up to one hour. No background retries. Reassess after the displayed UTC time and honor any longer project hold. Stop for forbidden access, CAPTCHA or expired login. Only after authorized access is confirmed use `python3 scripts/rate_limit.py resume fs --access-confirmed`. This cannot shorten a timed cooldown.
5. After a crash, inspect status and the project checkpoint. Only if the original action has stopped, use its active token with `finish fs TOKEN interrupted` to release it with a 15-minute pause. Never release another active worker's reservation.

If the installed limiter reports an error, stop online requests until it is resolved. For standalone instructions without Python, manually log actions, apply the same intervals and caps, and avoid concurrent sessions. When the shared activity is unknown, defer the request.

## External browser protocol

1. Open only the source selected for the current evidence gap. Reuse existing tabs in the user's authorized external browser. Do not preload providers, check every candidate or open alternatives in parallel. For institutional access, begin at the library portal. Respect access terms, rate limits and user preferences.
2. Use the external browser for every sign-in-required site, including sites with existing sessions, single sign-on, MFA, CAPTCHA, account selection and expired sessions. Never substitute an embedded browser or another login path. Do not switch accounts without direction. Do not request, copy or save passwords, codes, cookies, tokens, recovery details or session-bearing links.
3. Save a checkpoint before a handoff. Include a question ID, provider, safe link, collection, filters, image or page, last completed action and exact next step. Omit SSNs and tokens from the checkpoint. Track access as untested, signed out, authenticated, collection confirmed, restricted, expired or unavailable. A successful login does not prove image access.
4. Use the host's required handoff process. Group prompts when practical. For example, “Please sign in to [sites] in your external browser and complete any prompts there. Tell me when you’re ready. I’ll check [collection] starting at [page].” Request only the human step. Record a single [attention item](ATTENTION.md) per distinct blocker. If handoff pauses the session, resume from the checkpoint on return.
5. If external control is unavailable, provide the verified official route for the user's own external browser. Ask for the smallest permitted record copy or transcription if necessary. Never claim to see a separate session. Continue open sources and offline analysis.
6. After access returns, verify the target record, restore the search and update the log. Distinguish expired access, unavailable coverage, missing entitlement and technical failure from a genuine zero-hit search. Do not buy upgrades. Avoid repeated prompts. Leave existing user tabs intact. Track tabs opened for the task, reuse a small number, and close only those task-created tabs when no longer needed. Preserve tabs required for a pending handoff or explicitly requested by the user.

## Coordinate researchers


Use multiple agents only when available and authorized. In a single-agent session perform the roles as explicit passes. Never claim independence for self-review.

| Role | Return |
|---|---|
| Research director | Scope, assignments, queue, conflicts and final reconciliation |
| Records researcher | Images or locators, exact searches and failed routes |
| Identity analyst | Candidate matrix and merge or split recommendation |
| Evidence auditor | Blind challenge, dependency analysis and unresolved objections |
| Genetic genealogist | Authorized coded comparisons and limitations |
| Military historian | Person and unit chronologies with gaps |
| Geographic historian | Historic jurisdictions, routes and custodians |
| Digital archivist | Provenance, checksums, transcription and rights |
| Tree engineer | Mapping, proposed patch and rollback |
| Biographer | Cited narrative with uncertainty preserved |
| Quality reviewer | Regression, privacy and research export checks |

When authorized parallel research is useful, divide independent family branches or bounded record questions, with a separate findings file and source packet per worker. Recheck key names, dates and relationship wording against the cited images before merging. Do not run competing writers against the same master or treat agent agreement as independent evidence.

Assign each worker a bounded question, permitted data, exclusions, baseline revision and return format. Use separate outputs. Only the designated writer applies accepted changes. Recheck baseline and reconcile competing patches before writing. A reviewer sees evidence before the preferred conclusion.

## Close or resume

For each batch record continue, pivot, blocked or closed, with justification, next test and reopening trigger. Stop repeating a search unless coverage, indexing, evidence or method has changed. Save [session state](TEMPLATES.md). On restart compare the recorded revision with current data, resolve drift and resume the highest-value unblocked step.
