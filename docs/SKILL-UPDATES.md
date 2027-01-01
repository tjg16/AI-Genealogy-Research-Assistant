# Skill version checks and installation

The installed skill's startup instructions invoke `check_update.py` before new or resumed research. The Python 3.9+ helper uses only the standard library. Without Python, agents with web access can compare their metadata version with the official latest-release API and provide a manual download link. A host can ignore skill instructions or lack the required tools; a launcher that runs the helper before loading the skill is the stronger enforcement option.

## Commands

Run from the installed `ai-genealogy-research-assistant` directory:

```sh
python3 check_update.py
python3 check_update.py --force
python3 check_update.py --set-mode auto
python3 check_update.py --set-mode notify
python3 check_update.py --set-mode off
python3 check_update.py --install
python3 check_update.py --offline
python3 check_update.py --no-cache
```

`--set-mode` only saves the preference. Auto mode applies on later checks and installs newer stable releases within the current major version. Major releases require an explicit one-time `--install`. Off mode skips checks unless the user explicitly invokes `--force` or `--install`. Notify mode, the default, never installs. `--no-cache` ignores saved preferences and performs a notify-only check without state writes; it cannot be combined with installation. `--offline` never requests the network and only uses a successful cached result less than 24 hours old. An explicit `--install` requires fresh online release metadata.

The helper returns one JSON object and exits successfully for unavailable maintenance checks so it does not block a research launcher. Agents should show update notices only when `notify` is true, continue quietly for `current` or `ahead`, and avoid claiming a current version for `unavailable`. A successful installation reports `installed`, `backup` and `reload_required`. An available update with a blocked installation retains `update_available` and reports `install_status: blocked` with the reason. A repeated failed auto-install is suppressed for 24 hours unless forced.

Every enabled online invocation checks GitHub, including the next load after a failed request. A successful lookup provides an offline snapshot for 24 hours. Repeated notices for the same release and attempts to reinstall a blocked release are suppressed for 24 hours. A newer release is eligible immediately. `--force` overrides those safeguards and disabled checks for that invocation. Checks compare numeric version components, so 4.10.0 follows 4.9.0. Only published stable releases from the configured official repository are accepted. No family information is included in requests.

## Optional browser tools

Updating the skill replaces its managed files. It does not install Playwright, Chrome, Chromium or Python dependencies. Keep the optional browser environment outside the installation. The [browser walkthrough](SEARCH-AND-BROWSING.md) includes an offline preview and manual setup.

The research limiter shares provider cooldowns across projects using the same local user state directory. Updater settings are separate and specific to each installation. Keep the limiter state in place during an upgrade. Use the [recovery steps](../modules/AUTOMATION.md#browser-fallback-and-recovery) if a browser task was interrupted.

## State and preferences

The default state root is `LOCALAPPDATA`, then `XDG_STATE_HOME`, then `~/.local/state`, followed by `ai-genealogy-research-assistant` and an installation-path identifier. It contains `settings.json`, `cache.json` and `backups/`. State stays outside the installation so a package update preserves the preference. Another installation path gets separate settings. A custom `--state-dir` must remain outside the installation and research archive. Do not copy updater state into a public repository.

Downloaded archives are held in memory with size limits. Settings and cache writes use staged replacement. The helper never reads credentials, changes host security settings, creates accounts, updates Git checkouts or publishes anything. A read-only or chat-only research session must respect its actual network and write scope; agents can use `--no-cache`, `--offline`, read-only web lookup or report the check unavailable as appropriate.

## Installation and local customizations

The release ZIP contains an `install-manifest.json` generated with per-file SHA-256 checksums. The helper checks the package against the release's `SHA256SUMS`, validates manifest and member paths, rejects linked/encrypted or oversized archive members, and parses Python sources without executing them. These checks verify integrity from the official HTTPS release source; the package is not independently signed.

A missing or modified managed file blocks automatic replacement. Unknown added files are preserved unless a new package file would overwrite them. Symlinks, source checkouts, research folders in the installation, incompatible manifests, conflicting additions and concurrent-update locks require manual handling. Keep genealogical records outside the skill. The updater only replaces the installation; it does not migrate research data.

Before a replacement the helper creates and verifies a complete backup, stages the new installation beside the old directory, rechecks that the original has not changed, and swaps directories. It verifies the installed result and restores the previous directory if promotion or verification fails. The installation path can be briefly absent during the two-step directory swap; run this before research tools start. Concurrent writers, open-file restrictions or operating-system errors can prevent replacement or recovery. A verified backup is retained, and the helper reports a recovery location if automatic rollback cannot finish. Failed checks never justify deleting a customization or bypassing a lock.

## Recovery

Close tools using the affected skill. Retain the reported verified backup and any `.previous-*` or `.failed-*` sibling directory until recovery is confirmed. If the old installation was restored automatically, compare its metadata version and files with the backup before retrying. If manual restoration is needed, move the failed installation aside and copy the entire verified backup into the original installation path; do not merge it with a partial update. Leave the separate research archive untouched.

After restoration, run `python3 check_update.py --set-mode notify` before another ordinary startup check if you want to stop automatic installation. Investigate local edits or access failures before explicitly retrying with `--force`. Never remove an update lock until its owning update process has stopped.

## First upgrade and host reload

Copies older than 4.8.4 do not contain this helper or its manifest. Install the complete new release package manually once; do not copy only `SKILL.md` or only the helper. A manually uploaded skill or pasted Markdown guide can still require replacement through its host interface. After installation, reload the skill or start a new session before claiming that new instructions are active. For automated launchers, invoke the helper by its absolute path from outside the installation. If it is launched inside the installation, the old working directory is retained and reported as `previous_directory` to avoid invalidating the calling shell. Change to the new installation path before another check, and remove the retained old directory only after no tools are using it. No background scheduler or host launcher is installed by this package.

## Upgrade from 4.14.0 to 5.x

The older allowlist rejects records.py in the 5.x package. Leave the installed verifier intact. After approving the major upgrade, use the current release's updater from a trusted checkout or a freshly verified, separately unpacked release ZIP. Launch from outside the installed directory, using its actual absolute path.

```sh
python3 /path/to/verified/ai-genealogy-research-assistant/check_update.py --install-dir /path/to/installed/ai-genealogy-research-assistant --install --force
```

The updater checks the latest stable package and the installed manifest, verifies a backup and reports the result. Keep that backup, verify the new version and reload the skill. If local changes block installation, preserve them for review. Do not remove package files or relax verification.
