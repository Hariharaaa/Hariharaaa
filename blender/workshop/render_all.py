"""Renders the films and stills into renders/, which Git ignores. scripts/compose.py turns those into the files in art/.

    blender -b --factory-startup --python blender/workshop/render_all.py -- hero vantage          # only these
    blender -b --factory-startup --python blender/workshop/render_all.py -- hero --draft .2 .6     # small, quick pictures of two moments
    blender -b --factory-startup --python blender/workshop/render_all.py -- hero --cut tall

A film picks up where it stopped: frames that are already there are left alone, unless you add --again.
"""
import argparse
import fcntl
import importlib
import json
import sys
import time
from pathlib import Path

import bpy

ROOT = Path(__file__).parents[2]
sys.path[:0] = [str(ROOT / "blender/workshop"), str(ROOT / "scripts")]
sys.dont_write_bytecode = True
OUT = ROOT / "renders/workshop"  # ignored by git. Frames are kept, so a stopped render carries on where it was

from animation import FILMS  # noqa: E402

for scenes in ("hero", "vantage", "levee", "finotch", "projects", "blockchain", "achievements", "resume", "places", "closing"):
    if (ROOT / f"blender/workshop/{scenes}.py").exists():
        importlib.import_module(scenes)  # each registers its films


def shoot(path, samples, scale):
    scene = bpy.context.scene
    scene.cycles.samples, scene.render.resolution_percentage, scene.render.filepath = samples, round(scale * 100), str(path)
    with open(OUT / "one-at-a-time.lock", "w") as turn:  # two pictures at once don't fit in the memory of most graphics cards
        fcntl.flock(turn, fcntl.LOCK_EX)
        began = time.time()
        bpy.ops.render.render(write_still=True)
    print(f"RENDERED {path.relative_to(ROOT)} in {time.time() - began:.1f}s", flush=True)


def main():
    ask = argparse.ArgumentParser()
    ask.add_argument("names", nargs="*")
    ask.add_argument("--cut")
    ask.add_argument("--again", action="store_true")
    ask.add_argument("--draft", type=float, nargs="+", help="moments of the loop, 0 to 1")
    ask.add_argument("--check", action="store_true", help="only try every pose, without a picture")
    ask.add_argument("--scale", type=float, default=.6)
    ask.add_argument("--samples", type=int)
    want = ask.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    for name in want.names or FILMS:
        plan = FILMS[name]
        for cut in [want.cut] if want.cut else plan["cuts"]:
            folder = OUT / f"{name}-{cut}"
            folder.mkdir(parents=True, exist_ok=True)
            size = plan["size"][cut] if isinstance(plan["size"], dict) else plan["size"]
            moment = plan["make"](cut)
            (folder / "film.json").write_text(json.dumps({k: plan[k] for k in ("seconds", "rate")}))
            scene = bpy.context.scene
            scene.render.resolution_x, scene.render.resolution_y = size
            count = round(plan["seconds"] * plan["rate"])
            if not want.draft:
                for i in range(count):  # every pose is tried before the first picture, so a joint that can't get there stops it now
                    moment(i / count)
                print(f"{name}-{cut}: all {count} poses can be reached", flush=True)
            if want.check:
                continue
            if want.draft:
                for t in want.draft:
                    moment(t)
                    shoot(OUT / f"try/{name}-{cut}-{t:g}.png", want.samples or 24, want.scale)
                continue
            for i in range(count):
                path = folder / f"{i:03}.png"
                if want.again or not path.exists():
                    moment(i / count)
                    shoot(path, want.samples or plan["samples"], 1)


main()
