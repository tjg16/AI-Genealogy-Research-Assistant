from pathlib import Path
from unittest import TestCase
from zipfile import ZipFile
from tools.release_notes import notes

ROOT = Path(__file__).resolve().parents[1]


class ReleaseTests(TestCase):
    def test_distribution_labels(self):
        version = (ROOT / 'VERSION').read_text().strip()
        readme = (ROOT / 'README.md').read_text()
        self.assertIn('Current version ' + version, readme)
        self.assertIn('### Choose a download', notes())
        with ZipFile(ROOT / 'downloads/research-templates.zip') as forms:
            count = sum(name.startswith('templates/') for name in forms.namelist())
            self.assertIn(f'Get {count} research templates', readme)
        sections = len((ROOT / 'modules/order.txt').read_text().split())
        self.assertIn(f'All {sections} sections', readme)
        with ZipFile(ROOT / 'downloads/ai-genealogy-research-assistant.zip') as skill:
            data = skill.read('ai-genealogy-research-assistant/SKILL.md').decode()
            self.assertIn(f'version: "{version}"', data)
            guide = (ROOT / 'GENEALOGY.md').read_text()
            self.assertTrue(guide.splitlines()[0].endswith('v' + version))
            self.assertIn('assets/guides/',data)
            self.assertEqual(sections,sum('/assets/guides/' in name for name in skill.namelist()))
