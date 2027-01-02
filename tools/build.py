"""Build or check the portable distributions. No network, credentials or dependencies."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import re
from urllib.parse import parse_qsl, urlsplit
from zipfile import ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
NAME = "AI Genealogy Research Assistant"
ID = "ai-genealogy-research-assistant"


def read(path):
    return (ROOT / path).read_text(encoding="utf-8").rstrip() + "\n"


def check(condition, message):
    if not condition:
        raise ValueError(message)


def archive(files):
    buf = io.BytesIO()
    with ZipFile(buf, "w") as out:
        for name, data in sorted(files.items()):
            info = ZipInfo(name, (2026, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            out.writestr(info, data)
    with ZipFile(buf) as test:
        check(test.testzip() is None and set(test.namelist()) == set(files), "ZIP error")
    return buf.getvalue()


def source_key(address):
    parts = urlsplit(address)
    query = sorted((k, v) for k, v in parse_qsl(parts.query, keep_blank_values=True)
                   if not k.lower().startswith("utm_") and k.lower() not in {"mc_cid", "mc_eid", "fbclid", "gclid"})
    return parts.netloc.lower().removeprefix("www."), parts.path.rstrip("/"), tuple(query)


def directory():
    rows = []
    seen = {}
    for line in read("tools/sources.txt").splitlines():
        if line.startswith("#"):
            continue
        key,name,host,areas,period,types,method,alt,*county = line.split("|")
        ranges = []
        for span in period.split(",") if period != "*" else []:
            check(re.fullmatch(r"[0-9]+(-[0-9]+)?", span), f"Bad date range for {key}")
            years = list(map(int, span.split("-")))
            check(years[0] <= years[-1] and (not ranges or ranges[-1][1] < years[0]),
                  f"Invalid or overlapping date ranges for {key}")
            ranges.append([years[0], years[-1]])
        check(re.fullmatch(r"[a-z0-9.-]+(?:/[^ ]*)?",host), "Bad host")
        locator = source_key("https://" + host)
        check(locator not in seen, f"Duplicate source URL for {key} and {seen.get(locator)}")
        seen[locator] = key
        rows.append(dict(id=key,name=name,url="https://"+host,areas=areas.split(),
                         county=county[0] if county else "",years=ranges[0] if ranges else [],
                         types=types.split(),method=method,
                         access=method if method in {"subscription","mixed","account","manual"} else "public lead",
                         login={"account":"may require account","subscription":"required"}.get(method,"verify"),
                         download="check item rights",last_checked=None,alternative=alt))
        if len(ranges) > 1:
            rows[-1]["additional_years"] = ranges[1:]
    keys = {r["id"] for r in rows}
    check(len(keys)==len(rows) and all(r["alternative"] in keys - {r["id"]} for r in rows), "Check source IDs")
    return rows


def render():
    version = read("VERSION").strip()
    check(re.fullmatch(r"\d+\.\d+\.\d+", version), "Use a numeric major.minor.patch version")
    order = read("modules/order.txt").split()
    modules = {p.stem: read(p) for p in (ROOT / "modules").glob("*.md")}
    check(len(order) == len(set(order)) and set(order) == set(modules), "Check modules/order.txt")
    check(order[:2] == ["ONBOARDING", "CORE"], "Keep the first two entry points stable")
    check(all(s.startswith("# ") for s in modules.values()), "Every module needs a title")
    state = json.loads(read("templates/10_StructuredData/ProjectState.json"))
    sample = re.search(r"```json\n(.*?)\n```", modules["TEMPLATES"], re.S)
    check(sample and json.loads(sample[1]) == state, "State form differs from its example")
    license_text = read("LICENSE")
    title = f"# {NAME} · v{version}"
    contents, sections = [], []
    for number, key in enumerate(order, 1):
        def link(match):
            label, dest = match.groups()
            check(dest in order, f"Broken module reference {dest}")
            return f"{label} (section {order.index(dest) + 1})"
        text = re.sub(r"\[([^\]]+)\]\(([A-Z_]+)\.md\)", link, modules[key])
        check(text.count("```") % 2 == 0, f"Unclosed code block in {key}")
        check(not re.search(r"\]\((?!https?://)", text), f"Nonportable link in {key}")
        contents.append(f"{number}. {text.splitlines()[0][2:]}")
        sections.append(text.replace("# ", f"# {number}. ", 1).strip())
    rows = directory()
    directory_text = ["## Collection index", "Area · search years (verify local survival) · collection · record types · alternate ID"]
    for r in rows:
        spans = [r["years"], *r.get("additional_years", [])]
        years = ", ".join("–".join(map(str, sorted(set(span)))) for span in spans) or "check dates"
        directory_text.append(f"- {' '.join(r['areas'])} {r['county']} · {years} · [{r['name']}]({r['url']}) ({r['id']}, {r['method']}) · {' '.join(r['types'])} · {r['alternative']}")
    sections.append("\n".join(directory_text))
    intro = ("Trace family lines, compare cited records, preserve documents and explore historical maps. Analyze authorized DNA matches or export FamilySearch GEDCOM 7 on request. Prefer public, free and no-cost government sources. Use paid access only when needed. At startup, check for published skill updates using section 1, then follow its interview and the research rules in section 2. "
             "Use only the relevant sections. All instructions are included. "
             "Keep project data outside the distribution. Never claim unavailable capabilities.")
    guide = "\n\n".join([title, intro, "\n".join(contents), *sections,
                          "## Distribution license", license_text])
    header = f"""---
name: {ID}
description: Research family history using free sources first, verify cited records, preserve documents and images, restore family photographs, explore family stories and generation gaps, map historical borders, analyze authorized DNA matches and export GEDCOM 7. Use for new or returning genealogy projects.
license: MIT
metadata:
  version: "{version}"
---

"""
    routes = '\n'.join(f"- {key} · {modules[key].splitlines()[0][2:]}" for key in order)
    skill = header + read("tools/entry.md").replace("{{ROUTES}}", routes)
    ui = f"""interface:
  display_name: "{NAME}"
  short_description: "Research ancestry, preserve records and explore family stories"
  default_prompt: "Use ${ID} to start or resume my genealogy research and identify the next record to check."
"""
    folder = f"skills/{ID}/"
    outputs = {"GENEALOGY.md": guide, folder + "SKILL.md": skill, folder + "agents/openai.yaml": ui}
    outputs = {p: s.encode("utf-8") for p, s in outputs.items()}
    outputs[folder+"assets/sources.json"] = (json.dumps(rows,ensure_ascii=False,indent=2)+"\n").encode()
    install = {p.removeprefix("skills/"): data for p, data in outputs.items() if p.startswith(folder)}
    for key in order:
        name = f"assets/guides/{key}.md"
        outputs[folder + name] = modules[key].encode()
        install[f"{ID}/{name}"] = outputs[folder + name]
    for asset in ("check_access.py", "check_update.py", "scripts/export_gedcom.py", "assets/example.json",
                  "scripts/build_atlas.py", "assets/atlas.html", "assets/land.path",
                  "assets/atlas-example.json", "assets/MAP-NOTICE.md", "research.py", "scripts/casework.py", "scripts/workflow.py", "scripts/publication.py", "scripts/editions.py", "scripts/locked.py", "scripts/discovery.py", "scripts/rate_limit.py", "scripts/browser_research.py", "scripts/review.py", "scripts/photos.py", "assets/lock.html", "records.py", *(f"boundaries-{i:02}.txt" for i in range(8))):
        install[ID + "/" + asset] = read(folder + asset).encode("utf-8")
    install[ID + "/LICENSE"] = license_text.encode()
    manifest = {"schema": 1, "skill": ID, "version": version,
                "files": {name.removeprefix(ID + "/"): hashlib.sha256(data).hexdigest()
                          for name, data in sorted(install.items())}}
    manifest_bytes = (json.dumps(manifest, indent=2, sort_keys=True) + "\n").encode()
    outputs[folder + "install-manifest.json"] = manifest_bytes
    install[ID + "/install-manifest.json"] = manifest_bytes
    forms = {}
    for rel in read("tools/forms.txt").splitlines():
        check(re.fullmatch(r"[A-Za-z0-9_/]+\.(md|json)", rel), "Unsafe template path")
        p = ROOT / "templates" / rel
        check(not p.is_symlink() and (ROOT / "templates") in p.resolve().parents, "Unexpected link")
        forms["templates/" + rel] = read(p).encode()
    check(len(forms) == len(set(forms)) and len(forms) == len(read("tools/forms.txt").splitlines()), "Duplicate form")
    outputs["downloads/" + ID + ".zip"] = archive(install)
    outputs["downloads/research-templates.zip"] = archive({**forms, "LICENSE": license_text.encode()})
    outputs["downloads/SHA256SUMS"] = "".join(
        f"{hashlib.sha256(data).hexdigest()}  {Path(path).name}\n"
        for path, data in sorted(outputs.items()) if path.endswith(".zip")).encode()
    readme = read("README.md")
    for pattern, label in [
        (r"Current version \d+\.\d+\.\d+", f"Current version {version}"),
        (r"Get \d+ research templates", f"Get {len(forms)} research templates"),
        (r"All \d+ sections", f"All {len(order)} sections"),
    ]:
        readme, count = re.subn(pattern, label, readme)
        check(count == 1, f"Expected one README label for {label}")
    outputs["README.md"] = readme.encode()
    return outputs


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Report drift without writing files")
    args = parser.parse_args()
    changes = []
    for rel, data in render().items():
        path = ROOT / rel
        check(ROOT in path.resolve().parents and not path.is_symlink(), "Unsafe output")
        current = path.read_bytes() if path.exists() else None
        if current and not rel.endswith(".zip"):
            current = current.replace(b"\r\n", b"\n")
        if current != data:
            changes.append(rel)
            if not args.check:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(data)
    if changes and args.check:
        raise SystemExit("Stale or missing files: " + ", ".join(changes))
    print("Updated " + ", ".join(changes) if changes else "All generated files match.")


if __name__ == "__main__":
    main()
