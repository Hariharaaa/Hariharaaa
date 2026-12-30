"""Turns the frames in renders/ into the films and stills in art/, which the drawings then carry inside them.

    python3 scripts/compose.py                 # everything that has been rendered
    python3 scripts/compose.py hero-wide levee-light

Needs ffmpeg with AV1, and renders/workshop/ filled by blender/workshop/render_all.py. The scheduled workflows never run it.
"""
import json
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).parent.parent
RENDERS, ART, STILLS = ROOT / "renders/workshop", ROOT / "art", ROOT / "renders/workshop/stills"

# Which moment a loop opens on, 0 to 1. That frame is also the still for visitors who asked for less motion, so it has to tell the story.
OPENS = {"hero": .72, "ident": .70, "vantage": .72, "levee": .70, "treadle": .55, "finotch": .16, "dropwise": .30, "sakshyam": .80, "kavrix": .30, "vault": .30, "dusk": .85, "yonder": .30,
         "trustpay": .20, "dhrw": .50, "valtrix": .40, "disasterreliefrail": .56, "console": .80, "archive": .50, "stack": .60, "trophies": 0, "drafting": 0, "closing": 0}
QUALITY = {"hero": 46, "vantage": 45, "closing": 49, "kavrix": 49, "treadle": 49, "stack": 49, "vault": 49, "drafting": 51}  # AV1's constant quality: higher is smaller. Fine parts start to smear above 50
STILL = {"bed", "ram"}  # parts that a drawing moves by itself. They keep their transparency


def named(folder):
    """renders/workshop/hero-tall-light becomes art/hero-tall-light, levee-dark becomes levee, and hero-wide just hero."""
    return folder.removesuffix("-dark").replace("-wide", "")


# Light spills a little in a real lens. Only what is bright enough takes part.
GLOW = "format=gbrp10le,split=3[a][b][c];[b]colorlevels=rimin=.52:gimin=.52:bimin=.52,gblur=sigma=5[near];[c]colorlevels=rimin=.45:gimin=.45:bimin=.45,gblur=sigma=26[far];[near][far]blend=all_mode=addition:all_opacity=.7[light];[a][light]blend=all_mode=screen:all_opacity=.42"


def run(*command):
    done = subprocess.run(["ffmpeg", "-v", "error", "-y", *map(str, command)], capture_output=True, text=True)
    if done.returncode:
        raise SystemExit(done.stderr[-1500:])


def webp(pairs, quality=76):
    """Blender writes WebP, and many builds of ffmpeg can't."""
    code = f"""import bpy
s = bpy.context.scene
s.view_settings.view_transform, s.render.image_settings.file_format, s.render.image_settings.color_mode, s.render.image_settings.quality = "Standard", "WEBP", "RGBA", {quality}
for a, b in {[(str(a), str(b)) for a, b in pairs]!r}:
    bpy.data.images.load(a).save_render(b, scene=s)"""
    done = subprocess.run([shutil.which("blender") or "/Applications/Blender.app/Contents/MacOS/Blender", "-b", "--factory-startup", "--python-exit-code", "1", "--python-expr", code], capture_output=True, text=True)
    if done.returncode:
        raise SystemExit(done.stderr[-1500:])


def compose(folder):
    """Returns what to say about it, and the name of its still."""
    name = named(folder.name)
    kind = name.split("-")[0]
    still, film = STILLS / f"{name}.png", ART / f"{name}.avif"
    plan = json.loads((folder / "film.json").read_text())
    frames, count = sorted(folder.glob("[0-9]*.png")), round(plan["seconds"] * plan["rate"])
    if len(frames) != count:
        return f"{name}: {len(frames)} of {count} frames so far, left alone", None
    if kind in STILL:
        shutil.copy(frames[0], still)
        return f"{name}: a still", name
    with tempfile.TemporaryDirectory() as room:
        first = round(OPENS[kind] * count)
        for i in range(count):
            (Path(room) / f"{i:03}.png").symlink_to(frames[(i + first) % count])
        master = Path(room) / "master.mkv"
        run("-framerate", plan["rate"], "-i", f"{room}/%03d.png", "-filter_complex", f"[0]{GLOW}", "-c:v", "ffv1", master)
        run("-i", master, "-frames:v", 1, "-pix_fmt", "rgb24", still)
        run("-i", master, "-c:v", "libsvtav1", "-preset", 3, "-crf", QUALITY.get(kind, 47), "-g", count, "-pix_fmt", "yuv420p10le", "-loop", 0, film)
    return f"{name}: {count} frames, {film.stat().st_size / 1000:.0f} KB", name


def main():
    if not shutil.which("ffmpeg"):
        raise SystemExit("ffmpeg is needed")
    ART.mkdir(exist_ok=True)
    STILLS.mkdir(parents=True, exist_ok=True)
    folders = [RENDERS / name for name in sys.argv[1:]] or sorted(p.parent for p in RENDERS.glob("*/film.json"))
    with ThreadPoolExecutor(2) as pool:
        lines, names = zip(*pool.map(compose, folders))
    webp([(STILLS / f"{name}.png", ART / f"{name}.webp") for name in names if name])
    print("\n".join(lines))


if __name__ == "__main__":
    main()
