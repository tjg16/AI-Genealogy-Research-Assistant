"""Optional maintainer benchmark. Runs on synthetic data and packaged instructions only."""
from pathlib import Path
import json
import subprocess
import sys
import tiktoken

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT/'skills/ai-genealogy-research-assistant'
sys.path.insert(0,str(SKILL))
from scripts.workflow import Project, dispatch

encoding = tiktoken.get_encoding('o200k_base')


def count(text):
    return len(encoding.encode_ordinary(text))


def compare(label,baseline,current):
    print(f'| {label} | {baseline:,} | {current:,} | {(1-current/baseline)*100:.1f}% |')


def compact(value):
    return json.dumps(value,ensure_ascii=False,separators=(',',':'))


entry = count((SKILL/'SKILL.md').read_text())
old = count(subprocess.check_output(['git','show','v4.9.0:skills/ai-genealogy-research-assistant/SKILL.md'],
                                    cwd=ROOT).decode())
print('| Input | Baseline tokens | Scoped tokens | Reduction |')
print('|---|---:|---:|---:|')
compare('Entry alone',old,entry)
core = ['ONBOARDING','CORE','PRIVACY']
sizes = {p.stem:count(p.read_text()) for p in (SKILL/'assets/guides').glob('*.md')}
for title,extra in [('Start research',[]),('Check a claim',['VERIFICATION','QUALITY_ASSURANCE']),
                    ('Plan a branch',['WORKFLOW','CASEWORK','RESEARCH_LOOP','AUTOMATION']),
                    ('Check all modules',list(set(sizes)-set(core)))]:
    compare(title,old,entry+sum(sizes[k] for k in core+extra))
data = json.loads((SKILL/'assets/atlas-example.json').read_text())
project = Project(data)
compare('Fictional tree versus P1 packet',count(compact(data)),
        count(compact(dispatch(project,dict(action='packet',person='P1',limit=5)))))
