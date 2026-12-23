import json
import sys
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1] / 'skills/ai-genealogy-research-assistant'
sys.path.insert(0, str(SKILL / 'scripts'))
import export_gedcom as ged


class GedcomExport(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.output = Path(folder.name) / 'sample.ged'
        self.data = json.loads((SKILL/'assets/example.json').read_text(encoding='utf-8'))

    def test_family_and_sources(self):
        counts = ged.export(self.data, self.output)
        self.assertEqual(counts, {'INDI': 3, 'FAM': 1, 'SOUR': 1, 'OBJE': 0})
        raw = self.output.read_bytes()
        self.assertTrue(raw.startswith(b'\xef\xbb\xbf0 HEAD\n1 GEDC\n2 VERS 7.0.18\n'))
        self.assertTrue(raw.endswith(b'0 TRLR\n'))
        text = raw.decode('utf-8-sig')
        self.assertIn('1 NAME Zoë /Sample/', text)
        self.assertIn('1 NOTE @@Example\n2 CONT Second line\n2 CONT\n2 CONT Last line', text)
        self.assertIn('2 SOUR @S1@\n3 PAGE Sheet 2, row 8', text)
        self.assertIn('1 FAMC @F1@\n2 PEDI BIRTH', text)
        self.assertEqual(text.count('1 FAMS @F1@'), 2)
        self.assertIn('1 CHIL @I3@', text)
        self.assertIn('2 DATE 29 FEB 1904', text)
        with self.assertRaises(FileExistsError):
            ged.export(self.data, self.output)
        self.assertEqual(raw, self.output.read_bytes())

    def test_dates(self):
        for v in ['1900', 'FEB 1900', 'BEF 1 JAN 1900', 'ABT 1903', 'FROM 1900 TO 1904',
                  'BET 1901 AND 1903', 'EST 1881', 'AFT 1890', 'CAL 2000', 'TO 1945']:
            self.assertEqual(ged.date(v), v)
        for v in ['29 FEB 1900', '2/3/04', '31 APR 1900', '1900-01-15', 'BET 1910 AND 1909']:
            with self.assertRaises(ValueError):
                ged.date(v)

    def test_no_silent_loss(self):
        for key,value in [('other', {}), ('notes', ['test\x00']), ('id','I2'),
                          ('names',['Invalid\n0 TRLR']), ('citations',[{'source':'I3'}]),
                          ('events',[{'tag':'BIRTH'}]), ('media',['O1']),
                          ('notes',['Possible number 000-00-0000'])]:
            with self.subTest(key=key), self.assertRaises(ValueError):
                ged.export(dict(self.data,people=[dict(self.data['people'][0], **{key:value})]
                               +self.data['people'][1:]), self.output)
            self.assertFalse(self.output.exists())
        with self.assertRaises(ValueError):
            json.loads('{"id":"I1","id":"I2"}', object_pairs_hook=ged.unique_object)

    def test_cycle_and_dangling_relative(self):
        for person in ['I1','I2','I3','MISSING']:
            self.data['families'][1:] = [dict(id='F2',wife='I3',children=[{'person':person}])]
            with self.assertRaises(ValueError):
                ged.export(self.data,self.output)
            self.assertFalse(self.output.exists())

    def test_media_and_other_relationships(self):
        self.data['families'][0]['children'][0]['pedigree'] = 'ADOPTED'
        self.data['families'].append(dict(id='F2',wife='I2',children=[dict(person='I3',pedigree='FOSTER')]))
        entry = dict(id='O1',file='record.txt',mime='text/plain',title='Example')
        self.data['media'] = [entry]
        self.data['people'][0]['media'] = ['O1']
        with self.assertRaises(ValueError):
            ged.export(self.data, self.output)
        (self.output.parent/'record.txt').write_text('Sample')
        entry['file'] = '../record.txt'
        with self.assertRaises(ValueError):
            ged.export(self.data, self.output)
        entry['file'] = 'record.txt'
        self.assertEqual(ged.export(self.data, self.output)['OBJE'], 1)
        text = self.output.read_text(encoding='utf-8-sig')
        for expected in ('1 OBJE @O1@', '1 FILE record.txt\n2 FORM text/plain',
                         '2 PEDI ADOPTED', '2 PEDI FOSTER'):
            self.assertIn(expected,text)

    def test_read_back(self):
        raw = ged.render(self.data, self.output.parent)
        for broken in (raw.replace(b'@I1@ INDI',b'@IX@ INDI'), raw.replace(b'1 FAMC @F1@\n',b''),
                       raw.replace(b'2 VERS',b'3 VERS'), raw[:-8]):
            with self.assertRaises(ValueError):
                ged.check_output(broken)
