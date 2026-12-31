"""Renders the films and stills into renders/, which git ignores. scripts/compose.py turns those into the files in art/.

    blender -b --factory-startup --python blender/render_all.py -- hero vantage          # only these
    blender -b --factory-startup --python blender/render_all.py -- hero --draft .2 .6     # small, quick pictures of two moments

A film picks up where it stopped: frames that are already there are left alone, unless you add --again.
"""
import argparse
import json
import sys
import time
from pathlib import Path

import bpy

ROOT = Path(__file__).parent.parent
sys.path[:0] = [str(ROOT / "blender"), str(ROOT / "scripts")]
sys.dont_write_bytecode = True
OUT = ROOT / "renders"

import hero, missions, places, worlds  # noqa: E401, F401  each registers its films
from stage import FILMS


def shoot(path, samples, scale):
    scene = bpy.context.scene
    scene.cycles.samples, scene.render.resolution_percentage, scene.render.filepath = samples, round(scale * 100), str(path)
    began = time.time()
    bpy.ops.render.render(write_still=True)
    print(f"RENDERED {path.relative_to(ROOT)} in {time.time() - began:.1f}s", flush=True)


def main():
    ask = argparse.ArgumentParser()
    ask.add_argument("names", nargs="*")
    ask.add_argument("--cut")
    ask.add_argument("--again", action="store_true")
    ask.add_argument("--draft", type=float, nargs="+", help="moments of the loop, 0 to 1")
    want = ask.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    for name in want.names or FILMS:
        plan = FILMS[name]
        for cut in [want.cut] if want.cut else plan["cuts"]:
            folder = OUT / f"{name}-{cut}"
            folder.mkdir(parents=True, exist_ok=True)
            size = plan["size"][cut] if isinstance(plan["size"], dict) else plan["size"]
            moment = plan["make"](cut)
            (folder / "film.json").write_text(json.dumps({k: plan[k] for k in ("seconds", "rate", "melt")}))
            scene = bpy.context.scene
            scene.render.resolution_x, scene.render.resolution_y = size
            if want.draft:
                for t in want.draft:
                    if moment:
                        moment(t)
                    shoot(OUT / f"try/{name}-{cut}-{t:g}.png", 24, .6)
            elif moment:
                count = round(plan["seconds"] * plan["rate"])
                for i in range(count + round(plan["melt"] * plan["rate"])):
                    path = folder / f"{i:03}.png"
                    if want.again or not path.exists():
                        moment(i / count)
                        shoot(path, plan["samples"], 1)
            elif want.again or not (folder / "still.png").exists():
                shoot(folder / "still.png", plan["samples"], 1)


main()
