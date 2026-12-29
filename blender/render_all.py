"""Renders the pictures into renders/, which git ignores. scripts/compose.py turns those into the files the README shows.

    blender -b --factory-startup --python blender/render_all.py -- hero vantage        # only these
    blender -b --factory-startup --python blender/render_all.py -- hero --draft        # small and quick, to judge a change
"""
import argparse
import importlib
import json
import sys
import time
from pathlib import Path

import bpy

ROOT = Path(__file__).parent.parent
sys.path[:0] = [str(ROOT / "blender"), str(ROOT / "scripts")]
sys.dont_write_bytecode = True
OUT = ROOT / "renders"
SCENES = {**{name: ("wide", "tall") for name in ("hero", "vantage", "yonder", "levee", "closing")}, **{name: ("square",) for name in ("kavrix", "finotch", "dusk", "award")}}


def shoot(path, samples, scale):
    scene = bpy.context.scene
    scene.cycles.samples, scene.render.resolution_percentage, scene.render.filepath = samples, round(scale * 100), str(path)
    began = time.time()
    bpy.ops.render.render(write_still=True)
    print(f"RENDERED {path.relative_to(ROOT)} in {time.time() - began:.1f}s", flush=True)


def main():
    ask = argparse.ArgumentParser()
    ask.add_argument("names", nargs="*", default=list(SCENES))
    ask.add_argument("--theme", choices=("dark", "light"))
    ask.add_argument("--cut")
    ask.add_argument("--draft", action="store_true")
    ask.add_argument("--still", action="store_true", help="skip the animation")
    ask.add_argument("--at", type=float, default=0.0, help="moment of the loop for a still, 0 to 1")
    want = ask.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    for name in want.names:
        module = importlib.import_module(name)
        for cut in [want.cut] if want.cut else SCENES[name]:
            for theme in [want.theme] if want.theme else ("dark", "light"):
                moment = module.scene(theme, cut)
                folder = OUT / f"{name}-{cut}-{theme}"
                folder.mkdir(parents=True, exist_ok=True)
                if hasattr(module, "labels"):
                    (folder / "labels.json").write_text(json.dumps(module.labels(cut)))
                if moment:
                    moment(want.at)
                shoot(folder / ("draft.png" if want.draft else "still.png"), 48 if want.draft else 384, .85 if want.draft else getattr(module, "STILL", 1.25))
                if moment and not (want.still or want.draft):
                    for i in range(module.SECONDS * module.RATE):
                        moment(i / (module.SECONDS * module.RATE))
                        shoot(folder / f"{i:03}.png", 80, 1)


main()
