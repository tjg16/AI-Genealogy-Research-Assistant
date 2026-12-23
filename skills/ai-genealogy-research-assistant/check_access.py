"""Test only the authorized project root and requested relative folders. Python 3.9+."""
import argparse
import json
from pathlib import Path, PureWindowsPath
import tempfile

DEFAULTS = ('01_FamilyTree', '02_Individuals', '03_OriginalRecords', '04_Photographs',
            '05_Transcriptions', '06_ResearchLogs', '07_EvidenceAndCitations',
            '08_ConflictsAndHypotheses', '09_ProofsAndReports', '10_StructuredData',
            '11_Exports', '12_Backups', '14_OtherMedia')


def check(root, folders=DEFAULTS):
    root = Path(root)
    if not root.is_absolute() or root.is_symlink() or not root.is_dir():
        raise ValueError('Select an existing absolute project directory')
    root = root.resolve(strict=True)
    if root.parent == root or root == Path.home().resolve() or (root/'.git').exists():
        raise ValueError('Select a dedicated research project, not a home, drive or repository')
    result = {}
    for key in ('.', *folders):
        try:
            path = root
            if key != '.':
                if not key or PureWindowsPath(key).drive or any(c in key for c in ':\\'):
                    raise ValueError('Unsafe mapping')
                for part in key.split('/'):
                    if part.lower() in ('', '.', '..', '13_ssn_originals', '.git'):
                        raise ValueError('Unsafe mapping')
                for part in key.split('/'):
                    path = path / part
                    if path.is_symlink() or root not in path.resolve().parents:
                        raise ValueError('Linked or external directory')
                    path.mkdir(exist_ok=True)
            # Use a unique temporary file and never modify existing research.
            with tempfile.NamedTemporaryFile(dir=path, prefix='.access-', delete=False) as probe:
                test = Path(probe.name)
            try:
                test.write_bytes(b'check')
                if test.read_bytes()!=b'check':
                    raise OSError('Readback failed')
            finally:
                test.unlink()
            result[key]='verified'
        except (ValueError, RuntimeError, OSError) as exc:
            result[key]='blocked: '+type(exc).__name__
    return result


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('project_root')
    parser.add_argument('folders',nargs='*',help='Mapped relative directories in place of defaults')
    args=parser.parse_args()
    try:
        statuses=check(args.project_root,args.folders or DEFAULTS)
    except (ValueError, OSError, RuntimeError) as exc:
        parser.error(type(exc).__name__+' checking the project folder')
    print(json.dumps({'storage':statuses,'site_access':'untested','permissions_changed':False}))
    raise SystemExit(int(any(v!='verified' for v in statuses.values())))
