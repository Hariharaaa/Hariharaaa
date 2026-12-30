"""Checks everything GitHub will show. Run: python3 scripts/validate.py

    python3 scripts/validate.py --links   also opens every outside link (slow, needs a network)
"""
import gzip
import json
import re
import subprocess
import sys
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
import zlib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).parent.parent
problems = []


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
    if 'class="film"' in body and ".film{display:none}" not in body:
        problems.append(f"{name}: its film keeps playing when a visitor asks for less motion")
    if len(body) > 1_000_000:
        problems.append(f"{name}: {len(body) // 1000} KB, keep it under 1000")


def check_page(path):
    text = path.read_text()
    anchors = set(re.findall(r'<a name="([^"]+)"', text)) | {slug(h) for h in re.findall(r"^#+ (.+)$", text, re.M)}
    links = re.findall(r'(?:href|src|srcset)="([^"]+)"', text) + re.findall(r"\]\(([^)\s]+)\)", text)
    for link in links:
        if link.startswith("#"):
            if link[1:].removeprefix("user-content-") not in anchors:
                problems.append(f"{path.name}: nothing is called {link}")
        elif "/raw/main/" in link and not (ROOT / link.split("/raw/main/")[1]).exists():
            problems.append(f"{path.name}: {link} points at a file that isn't here")
        elif not re.match(r"https?:|mailto:", link) and not (path.parent / link.split("#")[0]).exists():
            problems.append(f"{path.name}: {link} does not exist")
    for tag in re.findall(r"<img\b[^>]*>", text):
        if "alt=" not in tag:  # alt="" is fine for pure decoration
            problems.append(f"{path.name}: an image has no alt text: {tag[:80]}")
    return {link for link in links if link.startswith("http")}


def check_pictures(path):
    """What a visitor downloads before opening anything. GitHub sends drawings compressed, so that is how they are weighed."""
    text = path.read_text()
    first, inside, summary = "", 0, 0  # a closed section shows its summary and nothing else
    for part in re.split(r"(</?(?:details|summary)\b[^>]*>)", text):
        inside += part.startswith("<details") - part.startswith("</details")
        summary += part.startswith("<summary") - part.startswith("</summary")
        if inside == 0 or inside == 1 and summary:
            first += part
    weigh = lambda src: len(gzip.compress((path.parent / src).read_bytes(), 6)) if (path.parent / src).exists() else 0
    pictures = [re.findall(r'<source media="([^"]+)" srcset="([^"]+)"', p) + re.findall(r'<(img) src="([^"]+)"', p) for p in re.findall(r"<picture>.*?</picture>|<img\b[^>]*>", first)]
    for view in ("desktop, dark", "desktop, light", "phone, dark", "phone, light"):
        true = {"img", *(("(max-width: 1011px)",) if "phone" in view else ()), *(("(prefers-color-scheme: light)",) if "light" in view else ())}
        shown = {next(src for media, src in p if set(media.split(" and ")) <= true) for p in pictures}  # the first source that fits, as a browser picks it
        total = sum(weigh(src) for src in shown)
        print(f"First load, {view}: {total / 1e6:.2f} MB")
        if total > 5e6:
            problems.append(f"{path.name}, {view}: {total / 1e6:.1f} MB before anyone opens a section, keep it under 5")
    for file in sorted(ROOT.glob("assets/**/*.svg")):
        if str(file.relative_to(ROOT)) not in text:
            problems.append(f"{file.relative_to(ROOT)}: nothing shows it")
    for file in sorted([*ROOT.glob("art/*"), *ROOT.glob("assets/**/*.webp")]):
        head = file.read_bytes()[:12]
        whole = head[4:12] in (b"ftypavis", b"ftypavif") if file.suffix == ".avif" else head[:4] == b"RIFF" and head[8:] == b"WEBP" and int.from_bytes(head[4:8], "little") + 8 == file.stat().st_size
        if not whole:
            problems.append(f"{file.relative_to(ROOT)}: not a whole picture")


def check_projects():
    data = json.loads((ROOT / "data/projects.json").read_text())
    for m in data["missions"]:
        for kind in (".webp", ".avif", "-light.webp", "-light.avif"):
            if not (ROOT / f"art/{m['id']}{kind}").exists():
                problems.append(f"{m['name']}: no picture at art/{m['id']}{kind}")
    for p in data["featured"]:
        ids = {n["id"] for n in p["flow"]["nodes"]}
        for a, b, *_ in p["flow"]["edges"]:
            if not {a, b} <= ids:
                problems.append(f"{p['name']}: the diagram joins {a} to {b}, and one of them is missing")
    listed = data["featured"] + data["more"]
    return {p["url"] for p in listed if "url" in p} | {url for p in listed for _, url in p["links"]} | {url for m in data["missions"] for _, _, url in m["buttons"]}


def check_private():
    """The resume on this page is the copy without a phone number. Keep it that way."""
    text = (ROOT / "data/resume.html").read_text()
    pdf = next(ROOT.glob("assets/resume/*.pdf")).read_bytes()
    parts = [pdf]
    for packed in re.findall(rb"stream\r?\n(.*?)endstream", pdf, re.S):
        try:
            parts.append(zlib.decompress(packed))
        except zlib.error:
            pass  # a font or a picture, stored another way
    if re.search(r"(?:\d[ -]?){10,}", re.sub(r'(?:https?|mailto):[^"<]+', "", text)) or "tel:" in text or any(b"tel:" in part for part in parts):
        problems.append("the resume seems to have a phone number in it")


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
    check_private()
    urls = check_page(ROOT / "README.md") | check_page(ROOT / "docs/MAINTAINING.md") | check_projects()
    if subprocess.run([sys.executable, ROOT / "scripts/build_readme.py", "--check"]).returncode:
        problems.append("README.md is behind data/. Run: python3 scripts/build_readme.py")
    if "--links" in sys.argv:
        with ThreadPoolExecutor(12) as pool:
            for url, answer in pool.map(open_link, sorted(urls)):
                print(answer, url)
                if answer in (303, 403, 429, 999) or "CERTIFICATE_VERIFY_FAILED" in str(answer):  # some servers leave out a certificate that browsers fetch themselves
                    print("    this site only answers a real browser, so open it by hand")
                elif answer != 200:
                    problems.append(f"{url} answered {answer}")
    print("\n".join(problems) or f"All good: {len(svgs)} drawings, {len(urls)} outside links listed")
    sys.exit(bool(problems))
