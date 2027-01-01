import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import unittest
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
SLUG = 'ai-genealogy-research-assistant'


class Distribution(unittest.TestCase):
    def test_rebuild(self):
        subprocess.run([sys.executable, str(ROOT / 'tools/build.py'), '--check'], check=True)

    def test_skill(self):
        guide = (ROOT / 'GENEALOGY.md').read_text(encoding='utf-8')
        version = (ROOT / 'VERSION').read_text().strip()
        with ZipFile(ROOT / 'downloads' / (SLUG + '.zip')) as z:
            self.assertIsNone(z.testzip())
            self.assertEqual(set(z.namelist()), {SLUG + '/' + f for f in ('SKILL.md','check_access.py','check_update.py','install-manifest.json','LICENSE','agents/openai.yaml', 'scripts/export_gedcom.py', 'assets/example.json',
                'scripts/build_atlas.py', 'assets/atlas.html', 'assets/land.path',
                'assets/atlas-example.json', 'assets/MAP-NOTICE.md', "research.py", "scripts/casework.py", "scripts/workflow.py", "scripts/publication.py", "scripts/editions.py", "scripts/locked.py", "scripts/discovery.py", "scripts/rate_limit.py", "scripts/browser_research.py", "scripts/review.py", "scripts/photos.py", "assets/sources.json", "assets/lock.html", "records.py", *(f"assets/guides/{m.stem}.md" for m in (ROOT/"modules").glob("*.md")), *(f'boundaries-{i:02}.txt' for i in range(8)))})
            skill = z.read(SLUG + '/SKILL.md').decode()
            self.assertLess(len(skill),len(guide)//20)
            for module in (ROOT/'modules').glob('*.md'):
                self.assertIn(module.stem,skill)
                self.assertEqual(z.read(SLUG+'/assets/guides/'+module.name).decode(),module.read_text().rstrip()+'\n')
            self.assertIn('name: ' + SLUG + '\n', skill)
            self.assertIn('version: "' + version + '"', skill)
            self.assertIn('AI Genealogy Research Assistant', z.read(SLUG + '/agents/openai.yaml').decode())
            self.assertNotIn('](references/', skill)
            self.assertIn('What is still uncertain', guide)
            self.assertIn('NeedsAttention.md', guide)
            self.assertIn('SSN REDACTED', guide)
            self.assertIn('independently sourced', guide)

    def test_templates(self):
        expected = {p.relative_to(ROOT).as_posix() for p in (ROOT/'templates').rglob('*') if p.is_file()}
        with ZipFile(ROOT/'downloads/research-templates.zip') as z:
            self.assertEqual(set(z.namelist()), expected | {'LICENSE'})
            self.assertIsNone(z.testzip())
            state = json.loads(z.read('templates/10_StructuredData/ProjectState.json'))
            self.assertIsNone(state['project_id'])
            self.assertEqual(state['uncertainty_review']['numbered_items'], [])

    def test_links(self):
        for p in ROOT.rglob('*.md'):
            if p.relative_to(ROOT).parts[0] in ('private','research'):
                continue
            for link in re.findall(r'\]\(([^)]+)\)', p.read_text(encoding='utf-8')):
                if link.startswith(('https://', '#')):
                    continue
                self.assertTrue((p.parent / link.split('?')[0].split('#')[0]).exists(), (p,link))

    def test_downloads(self):
        sums = (ROOT/'downloads/SHA256SUMS').read_text().splitlines()
        self.assertEqual(len(sums), 2)
        for line in sums:
            digest, filename = line.split()
            self.assertEqual(hashlib.sha256((ROOT/'downloads'/filename).read_bytes()).hexdigest(), digest)

    def test_preservation_contract(self):
        with ZipFile(ROOT/'downloads/research-templates.zip') as forms:
            inventory = forms.read('templates/07_EvidenceAndCitations/Assets.md').decode()
            report = forms.read('templates/09_ProofsAndReports/RunReport.md').decode()
            person = forms.read('templates/02_Individuals/Person.md').decode()
        with ZipFile(ROOT/'downloads'/(SLUG + '.zip')) as package:
            guide = '\n'.join(package.read(n).decode() for n in package.namelist() if '/assets/guides/' in n)
        for status in ('saved and verified', 'reused and verified', 'partial', 'pending', 'citation only'):
            for document in (inventory, report, guide):
                self.assertIn(status, document.lower())
        self.assertIn('Relative file link', person)
        for folder in ('03_OriginalRecords', '04_Photographs', '14_OtherMedia'):
            self.assertIn(folder, guide)
        self.assertIn('Reopen the final file', guide)
