"""Checks everything GitHub will show. Run: python3 scripts/validate.py

    python3 scripts/validate.py --links   also opens every outside link (slow, needs a network)
"""
import json
import re
import subprocess
import sys
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).parent.parent
problems = []
SITE_ONLY = ("kavrix-", "finotch-", "dusk-", "world-", "storm")  # pictures the README has no use for


def slug(heading):
    return re.sub(r"[^\w\- ]", "", heading.strip().lower()).replace(" ", "-")


def check_svg(path):
    """An SVG has to parse, stay under GitHub's size limit, and carry nothing that runs or loads from outside."""
    body, name = path.read_text(), path.relative_to(ROOT)
    try:
        root = ET.fromstring(body)
    except ET.ParseError as error:
        return problems.append(f"{name}: not valid XML ({error})")
    for el in root.iter():
        tag = el.tag.split("}")[-1]
        if tag in ("script", "foreignObject", "iframe"):
            problems.append(f"{name}: has a <{tag}>")
        for key, value in el.attrib.items():
            key = key.split("}")[-1]
            if key.startswith("on") or (key in ("href", "src") and not value.startswith(("#", "data:"))):
                problems.append(f"{name}: {key}={value[:40]!r} is not allowed")
    if re.search(r"@import|url\(\s*['\"]?(?!['\"]?#)", body):
        problems.append(f"{name}: loads something from outside")
    if "@keyframes" in body and "prefers-reduced-motion" not in body:
        problems.append(f"{name}: moves, but ignores prefers-reduced-motion")
    if len(body) > 250_000:
        problems.append(f"{name}: {len(body) // 1000} KB, keep it under 250")


def check_page(path):
    text = path.read_text()
    anchors = set(re.findall(r'<a name="([^"]+)"', text)) | {slug(h) for h in re.findall(r"^#+ (.+)$", text, re.M)}
    links = re.findall(r'(?:href|src|srcset)="([^"]+)"', text) + re.findall(r"\]\(([^)\s]+)\)", text)
    for link in links:
        if link.startswith("#"):
            if link[1:].removeprefix("user-content-") not in anchors:
                problems.append(f"{path.name}: nothing is called {link}")
        elif not re.match(r"https?:|mailto:", link) and not (path.parent / link.split("#")[0]).exists():
            problems.append(f"{path.name}: {link} does not exist")
    if re.search(r"^<a [^>]*><picture>", text, re.M):  # Markdown puts a <p> inside, and the browser then ignores every <source>
        problems.append(f"{path.name}: start linked pictures with <p>, or the theme and phone versions never load")
    for tag in re.findall(r"<img\b[^>]*>", text):
        if "alt=" not in tag:  # alt="" is fine for pure decoration
            problems.append(f"{path.name}: an image has no alt text: {tag[:80]}")
    return {link for link in links if link.startswith("http")}


def check_pictures(path):
    """What a visitor downloads before opening anything: the first matching source of every picture, in each theme and width."""
    text = re.sub(r"<details.*?</details>", "", path.read_text(), flags=re.S)
    for theme in ("dark", "light"):
        for wide in (True, False):
            total = 0
            for picture in re.findall(r"<picture>.*?</picture>", text, re.S):
                fits = [src for media, src in re.findall(r'media="([^"]+)" srcset="([^"]+)"', picture) if theme in media and (wide or "min-width" not in media)]
                if not fits:
                    problems.append(f"{path.name}: a picture has no {theme} version")
                    continue
                total += (path.parent / fits[0]).stat().st_size if (path.parent / fits[0]).exists() else 0
            print(f"First load, {theme}, {'desktop' if wide else 'phone'}: {total / 1e6:.2f} MB")
            if total > 5e6:
                problems.append(f"{path.name}: {total / 1e6:.1f} MB before anyone opens a section, keep it under 5")
    for file in sorted(ROOT.glob("assets/**/*.webp")):
        head = file.read_bytes()[:12]
        if head[:4] != b"RIFF" or head[8:] != b"WEBP" or int.from_bytes(head[4:8], "little") + 8 != file.stat().st_size:
            problems.append(f"{file.relative_to(ROOT)}: not a whole WebP file")
        if file.name not in path.read_text() and not any(file.name.startswith(name) for name in SITE_ONLY):
            problems.append(f"{file.relative_to(ROOT)}: nothing shows it")


def check_projects():
    data = json.loads((ROOT / "data/projects.json").read_text())
    urls = {p["url"] for p in data["featured"] + data["more"] if "url" in p}
    for p in data["featured"]:
        ids = {n["id"] for n in p["flow"]["nodes"]}
        for a, b, *_ in p["flow"]["edges"]:
            if not {a, b} <= ids:
                problems.append(f"{p['name']}: the diagram joins {a} to {b}, and one of them is missing")
        if not (ROOT / f"assets/projects/{p['id']}-dark.webp").exists():
            problems.append(f"{p['name']}: no cover at assets/projects/{p['id']}-dark.webp")
    return urls | {url for p in data["featured"] + data["more"] for _, url in p["links"]}


def open_link(url):
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (link check)"})
    for attempt in range(2):
        try:
            with urllib.request.urlopen(request, timeout=20) as reply:
                return url, reply.status
        except urllib.error.HTTPError as error:
            return url, error.code
        except OSError as error:
            answer = str(error)
    return url, answer


if __name__ == "__main__":
    svgs = sorted(ROOT.glob("assets/**/*.svg")) + sorted(ROOT.glob("site/*.svg"))
    for svg in svgs:
        check_svg(svg)
    check_pictures(ROOT / "README.md")
    urls = check_page(ROOT / "README.md") | check_page(ROOT / "docs/MAINTAINING.md") | check_projects()
    if subprocess.run([sys.executable, ROOT / "scripts/build_readme.py", "--check"]).returncode:
        problems.append("README.md is behind data/. Run: python3 scripts/build_readme.py")
    if "--links" in sys.argv:
        with ThreadPoolExecutor(12) as pool:
            for url, answer in pool.map(open_link, sorted(urls)):
                print(answer, url)
                if answer in (303, 403, 429, 999):
                    print("    this site only answers a real browser, so open it by hand")
                elif answer != 200:
                    problems.append(f"{url} answered {answer}")
    print("\n".join(problems) or f"All good: {len(svgs)} drawings, {len(urls)} outside links listed")
    sys.exit(bool(problems))
