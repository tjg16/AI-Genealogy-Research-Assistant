"""Check published skill releases; install only on explicit opt-in. Python 3.9+."""
import argparse
import ast
from datetime import datetime, timezone
import hashlib
import io
import json
import math
import os
from pathlib import Path
import re
import shutil
import stat
import tempfile
import time
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener
import uuid
from zipfile import BadZipFile, ZipFile

SKILL = 'ai-genealogy-research-assistant'
REPOSITORY = 'tjg16/AI-Genealogy-Research-Assistant'
API = 'https://api.github.com/repos/' + REPOSITORY + '/releases/latest'
RELEASES = 'https://github.com/' + REPOSITORY + '/releases'
PACKAGE = SKILL + '.zip'
MANIFEST = 'install-manifest.json'
TTL = 24 * 60 * 60
FAILURE_TTL = 60 * 60
MAX_PACKAGE = 32 * 1024 * 1024
MAX_EXPANDED = 64 * 1024 * 1024
MODES = ('notify', 'auto', 'off')
ALLOWED_HOSTS = {'api.github.com', 'github.com', 'release-assets.githubusercontent.com',
                 'objects.githubusercontent.com'}
RESEARCH_MARKERS = {'FamilyTree.html', 'Atlas.json', 'ProjectProfile.md', 'ResearchPlan.md',
                    'SessionHandoff.md', 'NeedsAttention.md', 'ResearchDashboard.md'}


class UpdateError(ValueError):
    pass


def require(condition, message):
    if not condition:
        raise UpdateError(message)


def version(value):
    require(isinstance(value, str) and re.fullmatch(r'v?\d+\.\d+\.\d+', value),
            'Expected a stable major.minor.patch version')
    return tuple(int(part) for part in value.lstrip('v').split('.'))


def installed_version(root):
    text = (root / 'SKILL.md').read_text(encoding='utf-8')
    require(re.search(r'^name: ' + re.escape(SKILL) + r'\s*$', text, re.M),
            'This is not an installation of this skill')
    found = re.search(r'^  version: "(\d+\.\d+\.\d+)"\s*$', text, re.M)
    require(found, 'Installed skill version is missing')
    version(found[1])
    return found[1]


def allowed_url(url):
    parsed = urlsplit(url)
    require(parsed.scheme == 'https' and parsed.hostname in ALLOWED_HOSTS
            and not parsed.username and not parsed.password and parsed.port in (None, 443),
            'Unexpected release download location')


class ReleaseRedirects(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        allowed_url(newurl)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def fetch(url, limit):
    allowed_url(url)
    request = Request(url, headers={'Accept': 'application/vnd.github+json' if url == API else '*/*',
                                    'User-Agent': 'AI-Genealogy-Research-Assistant-updater'})
    with build_opener(ReleaseRedirects()).open(request, timeout=8) as response:
        content = response.read(limit + 1)
    require(len(content) <= limit, 'Release response exceeds the size limit')
    return content


def release_info(raw):
    require(isinstance(raw, dict) and raw.get('draft') is False and raw.get('prerelease') is False,
            'Expected a published stable release')
    tag = raw.get('tag_name')
    version(tag)
    require(tag.startswith('v'), 'Unexpected release tag')
    page = RELEASES + '/tag/' + tag
    require(raw.get('html_url') == page, 'Unexpected release repository')
    assets = {}
    for item in raw.get('assets', []):
        name = item.get('name')
        if name in (PACKAGE, 'SHA256SUMS'):
            expected = RELEASES + '/download/' + tag + '/' + name
            require(name not in assets and item.get('browser_download_url') == expected
                    and item.get('state') == 'uploaded', 'Unexpected or incomplete release asset')
            assets[name] = expected
    return {'tag_name': tag, 'html_url': page, 'draft': False, 'prerelease': False,
            'assets': [{'name': name, 'browser_download_url': url, 'state': 'uploaded'}
                       for name, url in sorted(assets.items())]}


def read_json(path, default):
    require(not path.is_symlink(), 'Updater state must not be a symbolic link')
    try:
        return json.loads(path.read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return default


def write_json(path, data):
    require(not path.parent.is_symlink() and not path.is_symlink(),
            'Updater state must not be a symbolic link')
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    with tempfile.NamedTemporaryFile('w', dir=path.parent, encoding='utf-8', delete=False) as out:
        staged = Path(out.name)
        try:
            json.dump(data, out, sort_keys=True, indent=2)
        except BaseException:
            staged.unlink(missing_ok=True)
            raise
    try:
        os.replace(staged, path)
    finally:
        staged.unlink(missing_ok=True)


def default_state(root):
    base = Path(os.environ.get('LOCALAPPDATA') or os.environ.get('XDG_STATE_HOME')
                or str(Path.home() / '.local' / 'state'))
    key = hashlib.sha256(str(root).encode()).hexdigest()[:16]
    return base / SKILL / key


def safe_member(name):
    require(isinstance(name, str) and name and not any(c in name for c in '\\:\x00\r\n')
            and all(part not in ('', '.', '..') for part in name.split('/')),
            'Unsafe package path')
    first = name.split('/')[0]
    require('/' not in name or first in {'agents', 'assets', 'scripts'}, 'Unexpected nested package file')
    require(first in {'SKILL.md', 'LICENSE', 'check_access.py', 'check_update.py', 'research.py', 'records.py',
                      'agents', 'assets', 'scripts'} or re.fullmatch(r'boundaries-\d{2}\.txt', name),
            'Unexpected managed file')
    require(all(not part.startswith('.') for part in name.split('/')), 'Hidden package paths are not allowed')
    return name


def manifest_info(raw):
    require(isinstance(raw, dict) and raw.get('schema') == 1 and raw.get('skill') == SKILL,
            'Missing or incompatible installation manifest; install the complete package manually')
    version(raw.get('version'))
    files = raw.get('files')
    require(isinstance(files, dict) and 1 <= len(files) <= 1000, 'Invalid manifest file list')
    require({'SKILL.md', 'check_update.py', 'LICENSE'} <= set(files), 'Incomplete skill package')
    for name, digest in files.items():
        safe_member(name)
        require(isinstance(digest, str) and re.fullmatch('[0-9a-f]{64}', digest),
                'Invalid manifest checksum')
    return raw


def digest(content):
    return hashlib.sha256(content).hexdigest()


def unpack_package(payload, expected_version):
    require(len(payload) <= MAX_PACKAGE, 'Package exceeds the size limit')
    with ZipFile(io.BytesIO(payload)) as archive:
        members = archive.infolist()
        require(len(members) <= 1001 and len({item.filename for item in members}) == len(members),
                'Duplicate or excessive package entries')
        require(sum(item.file_size for item in members) <= MAX_EXPANDED,
                'Expanded package exceeds the size limit')
        files = {}
        for item in members:
            require(item.filename.startswith(SKILL + '/') and not item.is_dir(), 'Unexpected package root')
            name = item.filename[len(SKILL) + 1:]
            if name != MANIFEST:
                safe_member(name)
            mode = item.external_attr >> 16
            require(stat.S_IFMT(mode) in (0, stat.S_IFREG) and not item.flag_bits & 1, 'Non-regular or encrypted package entry')
            files[name] = archive.read(item)
    require(MANIFEST in files, 'Missing package manifest')
    manifest = manifest_info(json.loads(files[MANIFEST]))
    require(version(manifest['version']) == version(expected_version), 'Package version does not match the release')
    require(set(files) == set(manifest['files']) | {MANIFEST}, 'Package file list does not match its manifest')
    for name, expected in manifest['files'].items():
        require(digest(files[name]) == expected, 'Package file checksum failed: ' + name)
        if name.endswith('.py'):
            ast.parse(files[name].decode('utf-8'), filename=name)
    return files, manifest


def inventory(root):
    result, size = {}, 0
    for path in root.rglob('*'):
        require(not path.is_symlink(), 'Installation contains a symbolic link; use a manual update')
        if path.is_dir():
            continue
        require(path.is_file(), 'Installation contains a non-regular file')
        size += path.stat().st_size
        require(size <= MAX_EXPANDED and len(result) < 2000, 'Installation is too large for automatic replacement')
        result[path.relative_to(root).as_posix()] = digest(path.read_bytes())
    return result


def install_package(root, state, files, manifest):
    require(not root.is_symlink() and root.is_dir(), 'Installation must be an ordinary directory')
    require(not any((parent / '.git').exists() or (parent / '.git').is_symlink() for parent in (root, *root.parents)),
            'Source checkouts are not auto-installed; update them through their repository workflow')
    require(not state.is_relative_to(root) and not root.is_relative_to(state),
            'Updater state and installation must be separate directories')
    require(not any(path.name in RESEARCH_MARKERS or re.match(r'^\d{2}_', path.name)
                    for path in root.iterdir()), 'Research files must remain outside the installation')
    lock = root.parent / ('.' + root.name + '.update.lock')
    try:
        fd = os.open(lock, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    except FileExistsError:
        raise UpdateError('Another update is running; leave its lock intact')
    os.write(fd, str(os.getpid()).encode())
    os.close(fd)
    stage = previous = backup = backup_stage = outcome = None
    try:
        baseline = manifest_info(read_json(root / MANIFEST, {}))
        require(version(manifest['version']) > version(installed_version(root)), 'Automatic installation never downgrades a skill')
        require(version(baseline['version']) == version(installed_version(root)), 'Installed manifest version mismatch')
        original = inventory(root)
        require(not any(Path(name).name in RESEARCH_MARKERS or any(re.match(r'^\d{2}_', part) for part in Path(name).parts) for name in original), 'Research files must remain outside the installation')
        edited = [name for name, expected in baseline['files'].items() if original.get(name) != expected]
        require(not edited, 'Local edits or missing managed files block installation: ' + ', '.join(sorted(edited)))
        collisions = (set(manifest['files']) - set(baseline['files'])) & set(original)
        require(not collisions, 'New package files conflict with local additions: ' + ', '.join(sorted(collisions)))
        stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ') + '-' + uuid.uuid4().hex[:8]
        backup = state / 'backups' / (baseline['version'] + '-' + stamp)
        backup.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
        require(not backup.parent.is_symlink(), 'Backup directory must not be a symbolic link')
        backup_stage = backup.with_name('.pending-' + backup.name)
        shutil.copytree(root, backup_stage, symlinks=True)
        require(inventory(backup_stage) == original, 'Backup verification failed')
        os.replace(backup_stage, backup)
        backup_stage = None
        stage = Path(tempfile.mkdtemp(prefix='.' + root.name + '.stage-', dir=root.parent))
        shutil.copytree(root, stage, dirs_exist_ok=True, symlinks=True)
        for name in set(baseline['files']) - set(manifest['files']):
            (stage / name).unlink()
        for name, content in files.items():
            target = stage / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(content)
        expected_inventory = {name: value for name, value in original.items() if name not in baseline['files']}
        expected_inventory.update({name: digest(content) for name, content in files.items()})
        require(inventory(stage) == expected_inventory, 'Staged files or local additions failed verification')
        require(installed_version(stage) == manifest['version'], 'Staged skill version mismatch')
        require(all(digest((stage / name).read_bytes()) == expected
                    for name, expected in manifest['files'].items()), 'Staged installation verification failed')
        require(inventory(root) == original, 'Installation changed during preparation; retry after the other writer stops')
        previous = root.with_name('.' + root.name + '.previous-' + stamp)
        os.replace(root, previous)
        try:
            os.replace(stage, root)
            stage = None
            require(inventory(root) == expected_inventory, 'Installed files failed verification')
        except BaseException:
            if root.exists():
                failed = root.with_name('.' + root.name + '.failed-' + stamp)
                os.replace(root, failed)
                stage = failed
            try:
                os.replace(previous, root)
            except OSError as error:
                stage = None  # Retain both directories for manual recovery.
                raise UpdateError('Automatic rollback could not finish; verified backup retained at ' + str(backup)) from error
            previous = None
            raise
        # Preserve an old directory if another process changed it after the swap.
        warning = None
        retained_previous = None
        try:
            if inventory(previous) != original:
                warning = 'A concurrently changed previous directory was retained beside the installation'
                retained_previous = str(previous)
            elif Path.cwd().is_relative_to(previous.resolve()):
                warning = 'Previous directory retained because the updater was launched inside it. Change to the new installation path before cleanup or another update check.'
                retained_previous = str(previous)
            else:
                shutil.rmtree(previous)
        except (OSError, ValueError):
            warning = 'The previous directory was retained beside the installation because cleanup could not finish'
            retained_previous = str(previous)
        previous = None
        outcome = {'backup': str(backup), 'warning': warning, 'previous_directory': retained_previous, 'reload_required': True}
        return outcome
    finally:
        problems = []
        for directory in (stage, backup_stage):
            if directory and directory.exists():
                try:
                    shutil.rmtree(directory)
                except OSError:
                    problems.append('An unpromoted temporary directory was retained for manual cleanup')
        try:
            lock.unlink(missing_ok=True)
        except OSError:
            problems.append('The completed updater could not remove its lock; confirm it has stopped before cleanup')
        if outcome is not None and problems:
            outcome['warning'] = ' '.join(filter(None, [outcome['warning'], *problems]))


def elapsed(now, value):
    return now - value if type(value) in (int, float) and math.isfinite(value) else TTL


def check(root, state, force=False, offline=False, no_cache=False, install=False, set_mode=None):
    require(not root.is_symlink() and not state.is_symlink(), 'Installation and updater state must not be symbolic links')
    require(not (no_cache and install), 'Installation requires writable state for its backup')
    current = installed_version(root)
    if not no_cache:
        require(not state.is_relative_to(root) and not root.is_relative_to(state),
                'Updater state and installation must be separate directories')
        require(not any((parent / marker).exists() for parent in (state, *state.parents)
                        for marker in RESEARCH_MARKERS), 'Updater state must remain outside research archives')
    settings_path, cache_path = state / 'settings.json', state / 'cache.json'
    settings = read_json(settings_path, {}) if not no_cache else {}
    require(isinstance(settings, dict), 'Invalid updater settings')
    mode = settings.get('mode', 'notify')
    require(mode in MODES, 'Invalid update mode')
    if set_mode:
        require(set_mode in MODES, 'Invalid update mode')
        require(not no_cache, 'Saving an update preference requires writable updater state')
        write_json(settings_path, {'mode': set_mode})
        return {'status': 'configured', 'mode': set_mode, 'installed_version': current,
                'notify': False, 'message': 'Update preference saved. It applies on the next check.'}
    result = {'installed_version': current, 'mode': mode, 'notify': False, 'releases_url': RELEASES}
    if mode == 'off' and not (force or install):
        return dict(result, status='disabled', message='Automatic version checks are disabled.')
    now = time.time()
    cache = read_json(cache_path, {}) if not no_cache else {}
    if not isinstance(cache, dict):
        cache = {}
    age = elapsed(now, cache.get('checked_at', 0))
    fresh = 0 <= age < TTL
    info, from_cache = None, False
    if fresh and not (force or install):
        try:
            info = release_info(cache.get('release'))
            from_cache = True
        except (ValueError, TypeError, AttributeError):
            pass
    if info is None:
        if 'failed_at' in cache and not (force or install) and 0 <= elapsed(now, cache['failed_at']) < FAILURE_TTL:
            return dict(result, status='unavailable', cached=True, message='Update check was recently unavailable; continue with the installed skill or use --force to retry now.')
        if offline:
            return dict(result, status='unavailable', message='Update check unavailable offline; continue with the installed skill.')
        try:
            info = release_info(json.loads(fetch(API, 1024 * 1024)))
        except (OSError, ValueError, TypeError, AttributeError):
            if not no_cache:
                try:
                    cache['failed_at'] = now
                    write_json(cache_path, cache)
                except (OSError, ValueError):
                    pass
            return dict(result, status='unavailable', message='Update check unavailable; continue with the installed skill.')
        cache.pop('failed_at', None)
        cache.update(checked_at=now, release=info)
    latest = info['tag_name'].lstrip('v')
    result.update(latest_version=latest, release_url=info['html_url'], cached=from_cache, checked_at=cache.get('checked_at'))
    comparison = (version(latest) > version(current)) - (version(latest) < version(current))
    if comparison <= 0:
        result.update(status='current' if comparison == 0 else 'ahead',
                      message='Skill is current.' if comparison == 0 else 'Installed version is newer than the latest published release.')
    else:
        notify_age = elapsed(now, cache.get('notified_at', 0))
        notify = force or install or cache.get('notified_version') != latest or notify_age >= TTL
        result.update(status='update_available', notify=bool(notify),
                      message='Skill update available: ' + current + ' to ' + latest + '.')
        if notify:
            cache.update(notified_at=now, notified_version=latest)
        attempted = cache.get('attempted_version') == latest and 0 <= elapsed(now, cache.get('attempted_at', 0)) < TTL
        automatic = mode == 'auto' and version(latest)[0] == version(current)[0]
        should_install = install or (automatic and (force or not attempted))
        if should_install and offline:
            result.update(install_status='deferred', message=result['message'] + ' Installation needs network access.')
        elif should_install:
            cache.update(attempted_at=now, attempted_version=latest)
            try:
                assets = {item['name']: item['browser_download_url'] for item in info['assets']}
                require(PACKAGE in assets and 'SHA256SUMS' in assets, 'Release package or checksums are missing')
                sums = fetch(assets['SHA256SUMS'], 64 * 1024).decode('utf-8')
                expected = re.findall(r'^([0-9a-f]{64})  ' + re.escape(PACKAGE) + r'\s*$', sums, re.M)
                require(len(expected) == 1, 'Package checksum is missing or ambiguous')
                payload = fetch(assets[PACKAGE], MAX_PACKAGE)
                require(digest(payload) == expected[0], 'Downloaded package checksum failed')
                files, manifest = unpack_package(payload, latest)
                details = install_package(root, state, files, manifest)
                result.update(details, status='installed', installed_version=latest, notify=True,
                              message='Installed skill ' + latest + '. Reload the skill or start a new session before claiming the new instructions are active.')
            except (OSError, ValueError, KeyError, RuntimeError, BadZipFile) as error:
                result.update(install_status='blocked', notify=True,
                              message=result['message'] + ' Installation was not completed: ' + str(error))
        elif mode == 'auto' and version(latest)[0] != version(current)[0]:
            result['message'] += ' Major-version upgrades require an explicit one-time installation.'
    if not no_cache:
        try:
            write_json(cache_path, cache)
        except (OSError, ValueError):
            result['cache_warning'] = 'Updater cache could not be saved; checks and notices may repeat.'
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--install-dir', type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument('--state-dir', type=Path, help='Settings, 24-hour cache and verified backups, outside the installation')
    parser.add_argument('--force', action='store_true', help='Check now, bypassing cache and notification suppression')
    parser.add_argument('--offline', action='store_true', help='Use only a fresh cached result; never contact GitHub')
    parser.add_argument('--no-cache', action='store_true', help='Do not read or write updater state; notify-only')
    parser.add_argument('--install', action='store_true', help='Explicitly install the latest newer stable version once')
    parser.add_argument('--set-mode', choices=MODES, help='Save notify (default), auto (same major version) or off, without checking now')
    args = parser.parse_args()
    try:
        require(not (args.no_cache and args.install), 'Installation requires writable state for its backup')
        require(not args.install_dir.is_symlink(), 'Installation root must not be a symbolic link')
        root = args.install_dir.resolve(strict=True)
        raw_state = (args.state_dir or default_state(root)).expanduser()
        require(not raw_state.is_symlink(), 'Updater state must not be a symbolic link')
        state = raw_state.resolve()
        result = check(root, state, args.force, args.offline, args.no_cache, args.install, args.set_mode)
    except (OSError, ValueError, RuntimeError) as error:
        result = {'status': 'unavailable', 'notify': False,
                  'message': 'Update check unavailable: ' + str(error) + '. Continue with the installed skill.'}
    print(json.dumps(result, ensure_ascii=False, sort_keys=True))
    # An unavailable maintenance check must not prevent the host from researching.
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
