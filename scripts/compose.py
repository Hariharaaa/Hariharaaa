"""Turns the frames in renders/ into the films and stills in art/, which the drawings then carry inside them.

    python3 scripts/compose.py                 # everything that has been rendered
    python3 scripts/compose.py hero-wide levee-wide

Needs ffmpeg with AV1, and renders/ filled by blender/render_all.py. The scheduled workflows never run it.
"""
import json
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).parent.parent
RENDERS, ART, STILLS = ROOT / "renders", ROOT / "art", ROOT / "renders/stills"

# Which moment a loop opens on, 0 to 1. That frame is also the still for visitors who asked for less motion, so it has to tell the story.
OPENS = {"vantage-wide": .50, "levee-wide": .74, "treadle-wide": .46, "finotch-wide": .16, "dropwise-wide": .30, "sakshyam-wide": .72, "kavrix-wide": .28, "dusk-wide": .74, "yonder-wide": .30,
         "trustpay-wide": .10, "dhrw-wide": .0, "valtrix-wide": .40, "disasterreliefrail-wide": .56, "portrait-wide": .45, "control-wide": .45, "closing-wide": .0}
QUALITY = {"hero-wide": 40, "hero-tall": 42, "finotch-wide": 40}  # AV1's constant quality: higher is smaller
SIZE = {"drifter-wide": 220}  # widths, where the drawing shows it smaller than it was rendered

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
    """Returns what to say about it, and the PNG that becomes its still."""
    name = folder.name.removesuffix("-wide")
    still, film = STILLS / f"{name}.png", ART / f"{name}.avif"
    size = f",scale={SIZE[folder.name]}:-2:flags=lanczos" if folder.name in SIZE else ""
    one = folder / "still.png"
    if one.exists():
        clear = name == "drifter"
        run("-i", one, "-vf", f"format=rgba{size}" if clear else f"{GLOW}{size}", "-frames:v", 1, "-pix_fmt", "rgba" if clear else "rgb24", still)
        return f"{name}: a still", name
    plan = json.loads((folder / "film.json").read_text())
    frames, count, extra = sorted(folder.glob("[0-9]*.png")), round(plan["seconds"] * plan["rate"]), round(plan["melt"] * plan["rate"])
    if len(frames) != count + extra:
        return f"{name}: {len(frames)} of {count + extra} frames so far, left alone", None
    with tempfile.TemporaryDirectory() as room:
        first = round(OPENS.get(folder.name, 0) * count)
        for i in range(count):
            (Path(room) / f"{i:03}.png").symlink_to(frames[(i + first) % count])
        for i in range(extra):
            (Path(room) / f"tail{i:03}.png").symlink_to(frames[count + i])
        source = ["-framerate", plan["rate"], "-i", f"{room}/%03d.png"]
        chain = f"[0]{GLOW}{size}"
        if extra:  # the end is mixed into the beginning, for things that turn slowly and never come round
            source += ["-framerate", plan["rate"], "-i", f"{room}/tail%03d.png"]
            chain = f"[1][0]xfade=duration={plan['melt']}:offset=0,{GLOW}{size}"
        master = Path(room) / "master.mkv"
        run(*source, "-filter_complex", chain, "-c:v", "ffv1", master)
        run("-i", master, "-frames:v", 1, "-pix_fmt", "rgb24", still)
        run("-i", master, "-c:v", "libsvtav1", "-preset", 3, "-crf", QUALITY.get(folder.name, 42), "-g", count, "-pix_fmt", "yuv420p10le", "-loop", 0, film)
    return f"{name}: {count} frames, {film.stat().st_size / 1000:.0f} KB", name


def main():
    if not shutil.which("ffmpeg"):
        raise SystemExit("ffmpeg is needed")
    ART.mkdir(exist_ok=True)
    STILLS.mkdir(parents=True, exist_ok=True)
    folders = [RENDERS / name for name in sys.argv[1:]] or sorted({p.parent for p in RENDERS.glob("*/*.png") if p.parent.name.rsplit("-", 1)[0] in KNOWN})
    with ThreadPoolExecutor(2) as pool:
        lines, names = zip(*pool.map(compose, folders))
    webp([(STILLS / f"{name}.png", ART / f"{name}.webp") for name in names if name])
    print("\n".join(lines))


KNOWN = {n.rsplit("-", 1)[0] for n in OPENS} | {"hero", "world", "drifter"}

if __name__ == "__main__":
    main()
