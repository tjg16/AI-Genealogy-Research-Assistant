"""Offline updater fixtures: no real installation or GitHub mutation."""
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import stat
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / 'skills/ai-genealogy-research-assistant/check_update.py'
spec = importlib.util.spec_from_file_location('skill_updates', SCRIPT)
up = importlib.util.module_from_spec(spec)
spec.loader.exec_module(up)


def skill_files(release):
    return {'SKILL.md': ('---\nname: '+up.SKILL+'\nmetadata:\n  version: "'+release+'"\n---\n').encode(),
            'LICENSE': b'MIT fixture', 'check_update.py': b'print("fixture only")\n',
            'assets/example.txt': b'Fictional example'}


def package(release='4.8.5', additions=None):
    files = skill_files(release)
    files.update(additions or {})
    manifest = {'schema': 1, 'skill': up.SKILL, 'version': release,
                'files': {name: hashlib.sha256(content).hexdigest() for name, content in files.items()}}
    files[up.MANIFEST] = json.dumps(manifest).encode()
    output = io.BytesIO()
    with ZipFile(output, 'w') as archive:
        for name, content in files.items():
            item = ZipInfo(up.SKILL+'/'+name)
            item.external_attr = (stat.S_IFREG | 0o644) << 16
            archive.writestr(item, content)
    return output.getvalue(), files, manifest


def release_info(release='4.8.5'):
    base = up.RELEASES+'/download/v'+release+'/'
    return {'tag_name': 'v'+release, 'draft': False, 'prerelease': False,
            'html_url': up.RELEASES+'/tag/v'+release,
            'assets': [{'name': name, 'state': 'uploaded', 'browser_download_url': base+name}
                       for name in (up.PACKAGE, 'SHA256SUMS')]}


class Updates(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name)
        # TMPDIR can be inside this checkout. Simulate a standalone installation
        # for these fixtures only. Keep any .git marker inside the fixture visible.
        if ROOT in self.base.parents:
            exists = Path.exists
            outside = {parent / '.git' for parent in self.base.parents}
            marker = patch.object(Path, 'exists',
                                  lambda path: path not in outside and exists(path))
            marker.start()
            self.addCleanup(marker.stop)
        self.root = self.base / up.SKILL
        self.state = self.base / 'updater-state'
        self.root.mkdir()
        _, files, _ = package('4.8.4')
        for name, content in files.items():
            path = self.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(content)
        self.payload, self.files, self.manifest = package()
        self.release = release_info()
        self.requests = []

    def fetch(self, url, limit):
        self.requests.append(url)
        if url == up.API:
            return json.dumps(self.release).encode()
        if url.endswith('/SHA256SUMS'):
            return (up.digest(self.payload)+'  '+up.PACKAGE+'\n').encode()
        if url.endswith('/'+up.PACKAGE):
            return self.payload
        raise AssertionError('Unexpected network request')

    def run_check(self, **kwargs):
        with patch.object(up, 'fetch', side_effect=self.fetch):
            return up.check(self.root, self.state, **kwargs)

    def test_numeric_versions_and_stable_only(self):
        self.assertGreater(up.version('4.10.0'), up.version('4.9.99'))
        for value in ('4.8', '4.8.5-beta', '', None):
            with self.assertRaises(ValueError): up.version(value)

    def test_each_load_checks_without_repeating_notices(self):
        before = up.inventory(self.root)
        first = self.run_check()
        self.assertEqual(first['status'], 'update_available')
        self.assertTrue(first['notify'])
        second = self.run_check()
        self.assertFalse(second['cached'])
        self.assertFalse(second['notify'])
        self.assertEqual(self.requests, [up.API] * 2)
        self.assertEqual(up.inventory(self.root), before)
        self.assertTrue(self.run_check(force=True)['notify'])
        self.assertEqual(self.requests, [up.API] * 3)

    def test_next_load_installs_release_even_with_fresh_current_cache(self):
        self.run_check(set_mode='auto')
        self.release = release_info('4.8.4')
        self.assertEqual(self.run_check()['status'], 'current')
        self.release = release_info('4.8.5')
        result = self.run_check()
        self.assertEqual(result['status'], 'installed')
        self.assertEqual(result['installed_version'], '4.8.5')
        self.assertEqual(self.requests.count(up.API), 2)

    def test_expired_cache_checks_again(self):
        self.run_check()
        cache = up.read_json(self.state/'cache.json', {})
        cache['checked_at'] -= up.TTL+1
        up.write_json(self.state/'cache.json', cache)
        self.assertEqual(self.run_check(offline=True)['status'], 'unavailable')
        self.assertFalse(self.run_check()['cached'])
        self.assertEqual(len(self.requests), 2)

    def test_current_and_ahead_never_install(self):
        for release, expected in (('4.8.4', 'current'), ('4.8.3', 'ahead')):
            self.release = release_info(release)
            result = self.run_check(force=True, install=True)
            self.assertEqual(result['status'], expected)
            self.assertFalse(result['notify'])
        self.assertTrue(all(url == up.API for url in self.requests))

    def test_offline_without_cache_is_unavailable(self):
        result = self.run_check(offline=True)
        self.assertEqual(result['status'], 'unavailable')
        self.assertEqual(self.requests, [])

    def test_offline_fresh_cache_never_downloads(self):
        self.run_check()
        self.requests.clear()
        result = self.run_check(offline=True, install=True)
        self.assertEqual(result['status'], 'unavailable')  # Explicit installation requires fresh online metadata.
        self.assertEqual(self.requests, [])
        result = self.run_check(offline=True)
        self.assertTrue(result['cached'])
        self.assertEqual(self.requests, [])

    def test_next_load_retries_after_network_failure(self):
        self.run_check()
        with patch.object(up, 'fetch', side_effect=OSError('offline')) as fetch:
            self.assertEqual(up.check(self.root, self.state)['status'], 'unavailable')
            self.assertEqual(fetch.call_count, 1)
        self.assertFalse(self.run_check()['cached'])
        self.assertEqual(self.requests, [up.API, up.API])

    def test_auto_setting_is_explicit_and_same_major(self):
        self.assertEqual(self.run_check(set_mode='auto')['status'], 'configured')
        self.assertEqual(self.requests, [])
        result = self.run_check()
        self.assertEqual(result['status'], 'installed')
        self.assertTrue(result['reload_required'])
        self.assertEqual(up.installed_version(self.root), '4.8.5')
        self.assertTrue(Path(result['backup']).is_dir())
        self.assertEqual(up.installed_version(Path(result['backup'])), '4.8.4')
        self.release = release_info('5.0.0')
        self.requests.clear()
        result = self.run_check(force=True)
        self.assertEqual(result['status'], 'update_available')
        self.assertIn('Major-version', result['message'])
        self.assertEqual(self.requests, [up.API])

    def test_one_time_install_preserves_additions_and_archive(self):
        local = self.root/'local-notes.txt'
        local.write_text('A local customization')
        research = self.base/'family-project'
        research.mkdir()
        (research/'FamilyTree.html').write_text('Private archive fixture')
        result = self.run_check(install=True)
        self.assertEqual(result['status'], 'installed')
        self.assertEqual(local.read_text(), 'A local customization')
        self.assertEqual((research/'FamilyTree.html').read_text(), 'Private archive fixture')
        self.assertFalse((self.state/'settings.json').exists())

    def test_local_edits_block_installation(self):
        (self.root/'LICENSE').write_text('Customized license fixture')
        before = up.inventory(self.root)
        result = self.run_check(install=True)
        self.assertEqual(result['install_status'], 'blocked')
        self.assertIn('Local edits', result['message'])
        self.assertEqual(up.inventory(self.root), before)

    def test_source_checkouts_and_research_folders_are_not_replaced(self):
        (self.base/'.git').write_text('gitdir: fixture')
        result = self.run_check(install=True)
        self.assertIn('Source checkouts', result['message'])
        (self.base/'.git').unlink()
        (self.root/'03_OriginalRecords').mkdir()
        self.assertIn('Research files', self.run_check(install=True)['message'])
        self.assertEqual(up.installed_version(self.root), '4.8.4')

    def test_symbolic_links_are_not_followed(self):
        target = self.base/'untouched.txt'
        target.write_text('Untouched')
        (self.root/'linked.txt').symlink_to(target)
        self.assertIn('symbolic link', self.run_check(install=True)['message'])
        self.assertEqual(target.read_text(), 'Untouched')

    def test_bad_checksum_and_bad_zip_leave_installation_intact(self):
        before = up.inventory(self.root)
        real_fetch = self.fetch
        def mismatch(url, limit):
            if url.endswith('/SHA256SUMS'): return ('0'*64+'  '+up.PACKAGE+'\n').encode()
            return real_fetch(url, limit)
        with patch.object(up, 'fetch', side_effect=mismatch):
            result = up.check(self.root, self.state, install=True)
        self.assertIn('checksum failed', result['message'])
        self.payload = b'Not a ZIP archive'
        result = self.run_check(install=True)
        self.assertEqual(result['install_status'], 'blocked')
        self.assertEqual(up.inventory(self.root), before)

    def test_untrusted_asset_location_and_prerelease_are_rejected(self):
        self.release['assets'][0]['browser_download_url'] = 'https://example.org/not-the-release.zip'
        self.assertEqual(self.run_check()['status'], 'unavailable')
        self.release = release_info()
        self.release['prerelease'] = True
        self.assertEqual(self.run_check(force=True)['status'], 'unavailable')
        for url in ('http://github.com/test', 'https://github.com.evil.invalid/test',
                    'https://user:pass@github.com/test', 'file:///tmp/test'):
            with self.assertRaises(ValueError): up.allowed_url(url)

    def test_package_paths_and_link_entries_are_rejected(self):
        for name in ('../escape.py', '/absolute', 'assets/../../escape.py', '03_OriginalRecords/x',
                     'SKILL.md/nested.py', 'assets\\escape.py'):
            with self.assertRaises(ValueError): up.safe_member(name)
        output = io.BytesIO()
        with ZipFile(output, 'w') as archive:
            item = ZipInfo(up.SKILL+'/assets/link')
            item.external_attr = (stat.S_IFLNK | 0o777) << 16
            archive.writestr(item, '/tmp/outside')
        with self.assertRaises(ValueError): up.unpack_package(output.getvalue(), '4.8.5')

    def test_rename_failure_rolls_back_with_verified_backup(self):
        before = up.inventory(self.root)
        real_replace = os.replace
        def fail_stage(source, destination):
            if Path(destination) == self.root and '.stage-' in Path(source).name:
                raise OSError('Simulated stage promotion failure')
            return real_replace(source, destination)
        with patch.object(up.os, 'replace', side_effect=fail_stage):
            result = self.run_check(install=True)
        self.assertEqual(result['install_status'], 'blocked')
        self.assertEqual(up.inventory(self.root), before)
        backups = list((self.state/'backups').iterdir())
        self.assertEqual(len(backups), 1)
        self.assertEqual(up.inventory(backups[0]), before)
        self.assertFalse((self.root.parent/('.'+self.root.name+'.update.lock')).exists())

    def test_installed_verification_failure_also_rolls_back(self):
        before = up.inventory(self.root)
        real_inventory = up.inventory
        def inconsistent(path):
            result = real_inventory(path)
            if path == self.root and up.installed_version(path) == '4.8.5':
                result['LICENSE'] = '0'*64
            return result
        with patch.object(up, 'inventory', side_effect=inconsistent):
            result = self.run_check(install=True)
        self.assertEqual(result['install_status'], 'blocked')
        self.assertEqual(up.inventory(self.root), before)

    def test_auto_failure_is_not_retried_every_invocation(self):
        self.run_check(set_mode='auto')
        (self.root/'LICENSE').write_text('Local edits')
        self.assertEqual(self.run_check()['install_status'], 'blocked')
        self.requests.clear()
        self.assertNotIn('install_status', self.run_check())
        self.assertEqual(self.requests, [up.API])

    def test_disabled_and_no_cache_modes(self):
        self.run_check(set_mode='off')
        self.assertEqual(self.run_check()['status'], 'disabled')
        self.assertEqual(self.requests, [])
        self.assertEqual(self.run_check(force=True)['status'], 'update_available')
        self.requests.clear()
        self.assertEqual(self.run_check(no_cache=True)['mode'], 'notify')
        self.assertEqual(self.requests, [up.API])
        with self.assertRaises(ValueError): self.run_check(no_cache=True, install=True)

    def test_unwritable_cache_does_not_prevent_a_check(self):
        with patch.object(up, 'write_json', side_effect=PermissionError('Read only')):
            result = self.run_check()
        self.assertEqual(result['status'], 'update_available')
        self.assertIn('cache_warning', result)

    def test_corrupt_state_and_missing_manifest_are_reported(self):
        self.state.mkdir()
        (self.state/'cache.json').write_text('{broken')
        self.assertEqual(self.run_check()['status'], 'update_available')
        cache = up.read_json(self.state/'cache.json', {})
        cache.update(attempted_at='invalid', attempted_version='4.8.5')
        up.write_json(self.state/'cache.json', cache)
        self.run_check(set_mode='auto')
        self.assertEqual(self.run_check()['status'], 'installed')
        (self.root/up.MANIFEST).unlink()
        self.release = release_info('4.8.6')
        self.payload, _, _ = package('4.8.6')
        result = self.run_check(install=True)
        self.assertIn('complete package manually', result['message'])

    def test_major_upgrade_requires_one_time_install(self):
        self.run_check(set_mode='auto')
        self.release = release_info('5.0.0')
        self.payload, _, _ = package('5.0.0')
        self.assertEqual(self.run_check()['status'], 'update_available')
        self.assertEqual(up.installed_version(self.root), '4.8.4')
        self.assertEqual(self.run_check(install=True)['status'], 'installed')
        self.assertEqual(up.installed_version(self.root), '5.0.0')

    def test_new_file_collisions_and_removed_managed_files(self):
        local = self.root/'assets/new.txt'
        local.write_text('Local addition')
        self.payload, _, _ = package(additions={'assets/new.txt': b'Publisher content'})
        self.assertIn('conflict with local additions', self.run_check(install=True)['message'])
        self.assertEqual(local.read_text(), 'Local addition')
        old = self.root/'assets/obsolete.txt'
        old.write_text('Old managed data')
        manifest = up.read_json(self.root/up.MANIFEST, {})
        manifest['files']['assets/obsolete.txt'] = up.digest(old.read_bytes())
        up.write_json(self.root/up.MANIFEST, manifest)
        self.payload, _, _ = package()
        result = self.run_check(install=True)
        self.assertEqual(result['status'], 'installed')
        self.assertFalse(old.exists())
        self.assertEqual(local.read_text(), 'Local addition')

    def test_manifest_mismatch_is_rejected_after_zip_checksum(self):
        output = io.BytesIO()
        with ZipFile(io.BytesIO(self.payload)) as source, ZipFile(output, 'w') as destination:
            for item in source.infolist():
                content = source.read(item)
                if item.filename.endswith('/LICENSE'): content = b'Altered content'
                destination.writestr(item, content)
        self.payload = output.getvalue()
        self.assertIn('Package file checksum failed', self.run_check(install=True)['message'])
        self.assertEqual(up.installed_version(self.root), '4.8.4')

    def test_backup_failure_never_promotes_or_retains_a_verified_backup(self):
        before = up.inventory(self.root)
        real_inventory = up.inventory
        def bad_backup(path):
            result = real_inventory(path)
            if path.name.startswith('.pending-'): result['LICENSE'] = '0'*64
            return result
        with patch.object(up, 'inventory', side_effect=bad_backup):
            self.assertIn('Backup verification failed', self.run_check(install=True)['message'])
        self.assertEqual(up.inventory(self.root), before)
        self.assertEqual(list((self.state/'backups').iterdir()), [])

    def test_first_check_on_early_system_clock_still_contacts_github(self):
        with patch.object(up.time, 'time', return_value=1000):
            self.assertEqual(self.run_check()['status'], 'update_available')
        self.assertEqual(self.requests, [up.API])

    def test_built_distribution_can_be_verified_and_installed(self):
        # Use a synthetic older installation, not a real prior release or user skill.
        text = (self.root/'SKILL.md').read_text().replace('4.8.4', '4.0.0')
        (self.root/'SKILL.md').write_text(text)
        baseline = up.read_json(self.root/up.MANIFEST, {})
        baseline['version'] = '4.0.0'
        baseline['files']['SKILL.md'] = up.digest((self.root/'SKILL.md').read_bytes())
        up.write_json(self.root/up.MANIFEST, baseline)
        current = (ROOT/'VERSION').read_text().strip()
        payload = (ROOT/'downloads'/up.PACKAGE).read_bytes()
        files, manifest = up.unpack_package(payload, current)
        result = up.install_package(self.root, self.state, files, manifest)
        self.assertEqual(up.installed_version(self.root), current)
        self.assertTrue(Path(result['backup']).exists())
        output = subprocess.run([sys.executable, str(self.root/'check_update.py'),
                                 '--offline', '--no-cache', '--state-dir', str(self.state)],
                                capture_output=True, text=True)
        self.assertEqual(output.returncode, 0)
        self.assertEqual(json.loads(output.stdout)['status'], 'unavailable')

    def test_cache_and_settings_cannot_be_placed_in_installation_or_archive(self):
        for state in (self.root/'updater-state', self.base):
            with self.assertRaises(ValueError): up.check(self.root, state)
        archive = self.base/'private-project'
        archive.mkdir()
        (archive/'ProjectProfile.md').write_text('Fictional project')
        with self.assertRaises(ValueError): up.check(self.root, archive/'updater-state')
        self.assertFalse((archive/'updater-state').exists())
        self.assertEqual((archive/'ProjectProfile.md').read_text(), 'Fictional project')

    def test_launching_inside_installation_keeps_working_directory_valid(self):
        original_cwd = Path.cwd()
        try:
            os.chdir(self.root)
            result = self.run_check(install=True)
            self.assertEqual(result['status'], 'installed')
            self.assertTrue(Path.cwd().exists())
            self.assertTrue(Path(result['previous_directory']).is_dir())
            self.assertIn('Change to the new installation path', result['warning'])
            self.assertEqual(up.installed_version(self.root), '4.8.5')
        finally:
            os.chdir(original_cwd)

    def test_existing_update_lock_is_not_removed(self):
        lock = self.base/('.'+self.root.name+'.update.lock')
        lock.write_text('Other updater')
        self.assertIn('Another update', self.run_check(install=True)['message'])
        self.assertEqual(lock.read_text(), 'Other updater')

    def test_cli_offline_failure_is_nonblocking(self):
        output = subprocess.run([sys.executable, str(SCRIPT), '--install-dir', str(self.root),
                                 '--state-dir', str(self.state), '--offline'], capture_output=True, text=True)
        self.assertEqual(output.returncode, 0)
        self.assertEqual(json.loads(output.stdout)['status'], 'unavailable')


if __name__ == '__main__':
    unittest.main()
