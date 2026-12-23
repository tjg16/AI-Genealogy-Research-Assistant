import importlib.util
from pathlib import Path
import tempfile
import unittest

path=Path(__file__).resolve().parents[1]/'skills/ai-genealogy-research-assistant/check_access.py'
spec=importlib.util.spec_from_file_location('access',path)
access=importlib.util.module_from_spec(spec)
spec.loader.exec_module(access)


class Access(unittest.TestCase):
    def test_check_and_resume(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            record=root/'existing.txt'
            record.write_text('original')
            for i in range(2):
                result=access.check(root)
                self.assertEqual(set(result.values()),{'verified'})
                self.assertTrue((root/'03_OriginalRecords').is_dir())
                self.assertFalse(list(root.rglob('.access-*')))
            self.assertEqual(record.read_text(),'original')
            self.assertFalse((root/'13_SSN_Originals').exists())

    def test_restricted_and_mapped(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            result=access.check(root,['Records/Scans','../outside','13_SSN_Originals','/absolute','C:/drive'])
            self.assertEqual(result['Records/Scans'],'verified')
            self.assertFalse((root/'03_OriginalRecords').exists())
            self.assertEqual(sum(v.startswith('blocked') for v in result.values()),4)

    def test_blocked_destination(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            (root/'records').write_text('preserve')
            result=access.check(root,['records','photos'])
            self.assertTrue(result['records'].startswith('blocked'))
            self.assertEqual(result['photos'],'verified')
            self.assertEqual((root/'records').read_text(),'preserve')

    def test_link_escape(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            try:
                (root/'linked').symlink_to(root.parent,target_is_directory=True)
            except OSError:
                self.skipTest('Cannot create links on this host')
            self.assertTrue(access.check(root,['linked'])['linked'].startswith('blocked'))

    def test_repository_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            (root/'.git').mkdir()
            with self.assertRaises(ValueError):
                access.check(root)

    def test_default_coverage(self):
        self.assertEqual(len(access.DEFAULTS),13)
        self.assertEqual({int(p[:2]) for p in access.DEFAULTS},set(range(1,15))-{13})
