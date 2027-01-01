"""Integration contract, using only fictional assets."""
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
SLUG = 'ai-genealogy-research-assistant'
SKILL = ROOT / 'skills' / SLUG
spec = importlib.util.spec_from_file_location('photo_bridge', SKILL / 'scripts/photos.py')
photos = importlib.util.module_from_spec(spec)
spec.loader.exec_module(photos)


class PhotoBridge(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.root = Path(d.name).resolve()
        self.src = self.root / '04_Photographs/Album One/A012.tif'
        self.src.parent.mkdir(parents=True)
        self.src.write_bytes(b'fictional master')
        self.out = self.root / '04_Photographs/Restored/Album One/A012.tif-restored.jpg'

    def fake(self, args, **kwargs):
        if args[1:] == ['--version']:
            return subprocess.CompletedProcess(args, 0, '1.0.0')
        self.assertEqual(args[1:5], ['genealogy', str(self.root), str(self.src), '--reviewed'])
        self.out.parent.mkdir(parents=True)
        self.out.write_bytes(b'\xff\xd8\xfftest fixture')
        info = dict(version='1.0.0', source=self.src.relative_to(self.root).as_posix(),
                    source_sha256=photos.checksum(self.src), file=self.out.relative_to(self.root).as_posix(),
                    sha256=photos.checksum(self.out))
        return subprocess.CompletedProcess(args, 0, json.dumps(info))

    def test_roundtrip_and_collision(self):
        with patch.object(photos, 'executable', return_value='photo-restore'), patch.object(subprocess, 'run', self.fake):
            result = photos.restore(self.root, self.src.relative_to(self.root), reviewed=True)
            self.assertEqual(result['sha256'], photos.checksum(self.out))
            self.assertTrue(result['review_required'])
            self.assertEqual(self.src.read_bytes(), b'fictional master')
            self.assertEqual(len([p for p in self.root.rglob('*') if p.is_file()]), 2)
            for path in (self.src, self.out):
                with self.assertRaises(ValueError):
                    photos.restore(self.root, path, reviewed=True)

    def test_checks_before_processing(self):
        with patch.object(subprocess, 'run') as process:
            with self.assertRaises(ValueError):
                photos.restore(self.root, self.src)
            for name in ('outside.png', '04_Photographs/13_SSN_Originals/test.jpg',
                         '04_Photographs/Restored/test.jpg', '04_Photographs/notes.txt'):
                src = self.root / name
                src.parent.mkdir(exist_ok=True, parents=True)
                src.touch()
                with self.assertRaises(ValueError):
                    photos.restore(self.root, src, reviewed=True)
            process.assert_not_called()

    def test_tampered_result(self):
        def tamper(args, **kwargs):
            result = self.fake(args, **kwargs)
            if args[1] == 'genealogy':
                self.out.write_bytes(b'changed')
            return result
        with patch.object(photos, 'executable', return_value='photo-restore'), patch.object(subprocess, 'run', tamper):
            with self.assertRaisesRegex(ValueError, 'Unverified'):
                photos.restore(self.root, self.src, reviewed=True)

    def test_package_entry(self):
        with ZipFile(ROOT / 'downloads' / (SLUG + '.zip')) as z:
            z.extractall(self.root)
        installed = self.root / SLUG
        self.assertIn('restore-photo', (installed / 'SKILL.md').read_text(encoding='utf-8'))
        cmd = [sys.executable, str(installed / 'research.py'), 'restore-photo']
        self.assertEqual(subprocess.run(cmd + ['--help'], capture_output=True).returncode, 0)
        self.assertNotEqual(subprocess.run(cmd + [str(self.root), str(self.src)], capture_output=True).returncode, 0)
        self.assertFalse(self.out.exists())
