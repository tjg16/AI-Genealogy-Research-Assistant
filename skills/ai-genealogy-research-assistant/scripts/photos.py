"""Local handoff to the optional AI Photo Restoration Assistant 1.x CLI."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess


def checksum(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for part in iter(lambda: f.read(1024 * 1024), b""):
            h.update(part)
    return h.hexdigest()


def executable():
    override = os.environ.get("GENEALOGY_PHOTO_RESTORE")
    if override:
        path = Path(override).expanduser()
        if path.is_absolute() and path.is_file() and os.access(path, os.X_OK):
            return str(path)
        raise ValueError("GENEALOGY_PHOTO_RESTORE must name an installed executable by absolute path")
    command = shutil.which("photo-restore")
    if command:
        return command
    for path in (Path.home() / ".local/bin/photo-restore",
                 Path.home() / "Library/Application Support/AI Photo Restoration/venv/bin/photo-restore"):
        if path.is_file() and os.access(path, os.X_OK):
            return str(path)
    raise ValueError("Install AI Photo Restoration Assistant 1.x and its local models, or set GENEALOGY_PHOTO_RESTORE")


def restore(project, original, *, reviewed=False, options=()):
    if not reviewed:
        raise ValueError("Review rights, privacy, identifiers and image contents before restoration")
    root = Path(project).resolve(strict=True)
    photos = root / "04_Photographs"
    candidate = Path(original)
    source = candidate if candidate.is_absolute() else root / candidate
    if not source.is_file() or source.resolve() != source or not source.is_relative_to(photos):
        raise ValueError("Choose an unlinked original file under the project's 04_Photographs")
    rel = source.relative_to(photos)
    if any(p.casefold() == "13_ssn_originals" for p in source.parts) or rel.parts[0].casefold() == "restored":
        raise ValueError("Restricted source or existing derivative")
    if source.suffix.lower() not in {".jpg", ".jpeg", ".png", ".tif", ".tiff", ".heic", ".heif", ".webp", ".bmp"}:
        raise ValueError("Select a supported photograph")
    dest = photos / "Restored" / rel.parent / (source.name + "-restored.jpg")
    if dest.resolve() != dest or os.path.lexists(dest):
        raise ValueError("Linked or existing destination. Review the previous result before proceeding.")
    tool = executable()
    version = subprocess.run([tool, "--version"], capture_output=True, text=True,
                             check=True, timeout=30).stdout.strip()
    if not re.fullmatch(r"1\.\d+\.\d+", version):
        raise ValueError("This integration supports AI Photo Restoration Assistant 1.x")
    before = checksum(source)
    result = subprocess.run([tool, "genealogy", str(root), str(source), "--reviewed", *options],
                            capture_output=True, encoding="utf-8", errors="replace", check=True,
                            env=dict(os.environ, PYTHONIOENCODING="utf-8"))
    report = json.loads(result.stdout)
    if (not isinstance(report, dict) or report.get("version") != version
            or report.get("source") != source.relative_to(root).as_posix()
            or report.get("file") != dest.relative_to(root).as_posix()
            or report.get("source_sha256") != before or checksum(source) != before
            or dest.resolve() != dest or not dest.is_file() or report.get("sha256") != checksum(dest)):
        raise ValueError("Unverified restoration. Inspect the source and destination before retrying.")
    with dest.open("rb") as f:
        if f.read(3) != b"\xff\xd8\xff":
            raise ValueError("Invalid JPEG signature")
    return dict(source=report["source"], source_sha256=before, file=report["file"],
                sha256=report["sha256"], version=version, review_required=True,
                colorized=bool(report.get("colorized")), reconstruction=bool(report.get("reconstruction")),
                description="Private restored derivative. Cite the original. Review before display.")


def main(argv):
    p = argparse.ArgumentParser(prog="research.py restore-photo", description=__doc__)
    p.add_argument("project", type=Path)
    p.add_argument("original", type=Path, help="Absolute or project-relative path under 04_Photographs")
    p.add_argument("--reviewed", action="store_true", required=True)
    choices = ("faithful", "enhanced", "reconstructed", "archival")
    p.add_argument("--mode", choices=choices, default="faithful")
    flags = ("colorize", "bw", "orient", "glare", "stains", "denoise", "no-auto-repair")
    for flag in flags:
        p.add_argument("--" + flag, action="store_true")
    p.add_argument("--stroke", type=int, nargs=5, action="append")
    a = p.parse_args(argv)
    options = ["--mode", a.mode]
    options.extend("--" + f for f in flags if getattr(a, f.replace("-", "_")))
    for stroke in a.stroke or []:
        options.extend(["--stroke", *map(str, stroke)])
    try:
        print(json.dumps(restore(a.project, a.original, reviewed=a.reviewed, options=options), indent=2))
    except subprocess.SubprocessError:
        p.error("Local restoration failed. Check the installed models and treatment, then inspect the destination before retrying.")
    except (OSError, ValueError) as exc:
        p.error(str(exc) if isinstance(exc, ValueError) else "Could not access the local tool or photo files.")
