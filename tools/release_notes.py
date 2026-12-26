"""Emit just the current changelog entry and stable download instructions."""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]

def notes():
    version=(ROOT/'VERSION').read_text().strip()
    entry=(ROOT/'CHANGELOG.md').read_text(encoding='utf8').split('\n## ',2)[1]
    heading,body=entry.split('\n',1)
    if heading.split()[0]!=version or not re.fullmatch(r'\d+\.\d+\.\d+',version) or not body.strip():
        raise ValueError('Set VERSION and write a matching first changelog entry')
    return body.strip()+"""

### Choose a download

- **ai-genealogy-research-assistant.zip** includes the installable skill, version checker, installation manifest, local tools and fictional examples.
- **GENEALOGY.md** works in assistants that accept long Markdown instructions.
- **research-templates.zip** contains blank project forms.
- **FamilyAtlas-Demo.html** opens offline with fictional records. Save **boundaries.js** beside it for maps. The fictional demo password is `Vale-Demo-Test-2026`.
- **SHA256SUMS** verifies both ZIPs.

Keep research outside the installation. Back up customizations before updating. GitHub’s source archives are for contributors."""

if __name__=='__main__':
    print(notes())
