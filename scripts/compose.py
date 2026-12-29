"""Turns the renders into the files the README and the site show: sets the type, adds the glow, saves WebP.

    python3 scripts/compose.py                 # everything that has been rendered
    python3 scripts/compose.py hero levee      # only these

Needs Blender and Google Chrome, and renders/ filled by blender/render_all.py. The scheduled workflows never run it.
"""
import json
import os
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from draw_posters import COVERS

ROOT = Path(__file__).parent.parent
RENDERS = ROOT / "renders"
CHROME = os.environ.get("CHROME", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
BLENDER = os.environ.get("BLENDER") or shutil.which("blender") or "/Applications/Blender.app/Contents/MacOS/Blender"


def photograph(job):
    """The type is drawn by svgkit from the same outlines as every other drawing, then photographed on a clear background."""
    if job.get("clear"):
        return job
    page, out = RENDERS / f"type/{job['file']}.html", RENDERS / f"type/{job['file']}.png"
    page.write_text(f"<!doctype html><style>body{{margin:0}}svg{{display:block}}</style>{job['type']}")
    subprocess.run([CHROME, "--headless=new", "--hide-scrollbars", "--default-background-color=00000000", f"--user-data-dir={RENDERS}/type/chrome-{job['file']}",
                    f"--window-size={job['size'][0]},{job['size'][1]}", f"--screenshot={out}", page.as_uri()], check=True, capture_output=True, timeout=60)
    shutil.rmtree(RENDERS / f"type/chrome-{job['file']}", ignore_errors=True)
    return {**job, "type": str(out)}


def develop(hand, jobs):
    """One Blender works through its share of the pictures."""
    plan = RENDERS / f"type/jobs-{hand}.json"
    plan.write_text(json.dumps(jobs))
    done = subprocess.run([BLENDER, "-b", "--factory-startup", "--python-exit-code", "1", "--python", ROOT / "blender/finish.py", "--", plan], capture_output=True, text=True)
    if done.returncode:
        raise SystemExit(done.stdout[-1500:] + done.stderr[-1500:])
    return "\n".join(line for line in done.stdout.splitlines() if line.startswith("SAVED"))


def main():
    wanted = sys.argv[1:] or list(COVERS)
    (RENDERS / "type").mkdir(parents=True, exist_ok=True)
    jobs = [job for name in wanted for theme in ("dark", "light") for job in COVERS[name](theme, RENDERS)]
    with ThreadPoolExecutor(4) as pool:
        jobs = list(pool.map(photograph, jobs))
    hands = min(4, len(jobs), max(1, (os.cpu_count() or 2) // 2))
    with ThreadPoolExecutor(hands) as pool:
        for output in pool.map(develop, range(hands), [jobs[i::hands] for i in range(hands)]):
            print(output)


if __name__ == "__main__":
    main()
