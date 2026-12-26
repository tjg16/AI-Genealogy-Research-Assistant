from pathlib import Path
import json
import sys
import tempfile
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'skills/ai-genealogy-research-assistant'))
from records import acquire, Project


class RecordReuse(unittest.TestCase):
    def test_reuse_without_input(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            source=root/'extract.txt'
            url='https://example.org/register/one'
            self.assertFalse(acquire(root,url)['hit'])
            source.write_text('Vale '+'0'*9)
            first=acquire(root,url,source)
            source.unlink()
            self.assertNotIn('extract',first)
            saved=acquire(root,url,source,show=True)
            self.assertTrue(saved['hit'])
            self.assertEqual(saved['dateRead'],first['dateRead'])
            self.assertEqual(saved['fingerprint'],first['fingerprint'])
            self.assertEqual(saved['extract'],'Vale [SSN redacted]')
            with self.assertRaises(ValueError):
                acquire(root,url+'?id='+'0'*9)
            entry=next((root/'.record-cache').glob('*.json'))
            self.assertNotIn('0'*9,entry.read_text())
            entry.write_text(json.dumps(dict(saved,extract='changed')))
            with self.assertRaises(ValueError):
                acquire(root,url)

    def test_family_citations(self):
        data=dict(people=[dict(id='P1')],sources=[dict(id='S1')],
                  families=[dict(id='F1',husband='P1',citations=[dict(source='S1',page='1')],
                                 events=[dict(tag='MARR')])])
        self.assertFalse(any(i['field']=='events/0' for i in Project(data).issues))
