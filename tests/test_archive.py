"""Release checks for the interactive archive."""
import json
from locked_fixture import unlock
from pathlib import Path
import unittest
from zipfile import ZipFile

ROOT=Path(__file__).resolve().parents[1]
DIST=ROOT/'downloads'
SLUG='ai-genealogy-research-assistant'
HTML=(ROOT/'skills'/SLUG/'assets/atlas.html').read_text(encoding='utf8')

def luminance(rgb):
    values=[int(rgb[i:i+2],16)/255 for i in (0,2,4)]
    linear=[c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4 for c in values]
    return sum(k*c for k,c in zip((.2126,.7152,.0722),linear))

class Archive(unittest.TestCase):
    def test_text_contrast(self):
        for fg,bg in [('183634','f5f6f2'),('526762','ffffff'),('955222','ffffff'),
                      ('ffffff','104b46'),('16534c','dbefea'),('83481f','f8e5ca'),
                      ('e1efeb','104b46'),('645951','faf8f3')]:
            lo,hi=sorted([luminance(fg),luminance(bg)])
            self.assertGreaterEqual((hi+.05)/(lo+.05),4.5,(fg,bg))

    def test_keyboard_and_motion(self):
        for token in ('prefers-reduced-motion:reduce','aria-expanded','Skip to content',
                      'aria-label="Zoom in"', 'aria-label="Magnify image"', 'ArrowLeft',
                      'aria-label="Residence sequence"', 'forced-colors:active','@media print'):
            self.assertIn(token,HTML)

    def test_demo_only(self):
        demo=(DIST/'FamilyAtlas-Demo.html').read_text(encoding='utf8')
        self.assertNotIn('Clara',demo)
        demo,assets=unlock(demo,'Vale-Demo-Test-2026')
        self.assertIn('id="jurisdictions" type="application/json">[]',demo)
        self.assertTrue((DIST/'boundaries.js').is_file())
        records=json.loads(demo.split('id="records" type="application/json">')[1].split('</script>')[0])
        self.assertEqual(records['revision'],'Fictional demonstration')
        self.assertEqual(len(records['people']),9)
        self.assertEqual(sum('href' in a for a in records['media']),2)
        self.assertNotIn('data:image/svg+xml',HTML)
        prefix,tail=HTML.split('const geography=',1)
        compact=prefix+'const geography={}; // end geography'+tail.split('; // end geography',1)[1]
        self.assertEqual(demo.split('<script>')[1],compact.split('<script>')[1])

    def test_release_template(self):
        with ZipFile(DIST/(SLUG+'.zip')) as z:
            self.assertEqual(z.read(SLUG+'/assets/atlas.html').decode().strip(),HTML.strip())
