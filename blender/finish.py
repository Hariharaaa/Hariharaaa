"""The darkroom: lays a render on its plate, adds the glow and the type, and saves WebP. Run by scripts/compose.py.

Blender reads and writes the image files, so nothing else has to be installed. An animated WebP is a list of still ones with a
header, and `film` below writes that header.
"""
import json
import struct
import sys
import tempfile
from pathlib import Path

import bpy
import numpy as np

ROOT = Path(__file__).parent.parent


def read(path):
    """A picture as rows from the top, colours 0 to 1, not premultiplied."""
    image = bpy.data.images.load(str(path))
    image.colorspace_settings.name = "Non-Color"
    w, h = image.size
    pixels = np.empty(w * h * 4, np.float32)
    image.pixels.foreach_get(pixels)
    bpy.data.images.remove(image)
    return pixels.reshape(h, w, 4)[::-1].copy()


def save(pixels, path, quality):
    h, w, depth = pixels.shape
    image = bpy.data.images.new("out", w, h, alpha=depth == 4)
    image.alpha_mode = "STRAIGHT" if depth == 4 else "NONE"
    full = np.ones((h, w, 4), np.float32)
    full[..., :depth] = pixels
    image.pixels.foreach_set(full[::-1].ravel())
    image.file_format = "WEBP"
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(filepath=str(path), quality=quality)
    bpy.data.images.remove(image)


def resize(a, w, h):
    """Area average going down, straight lines going up."""
    def along(a, size):
        old = a.shape[0]
        if size == old:
            return a
        edges = np.linspace(0, old, size + 1)
        if size < old:
            total = np.concatenate([np.zeros_like(a[:1]), np.cumsum(a, 0, dtype=np.float64)])
            low = np.minimum(edges.astype(int), old - 1)
            at = total[low] + (edges - low)[(...,) + (None,) * (a.ndim - 1)] * a[low]
            return (np.diff(at, axis=0) * size / old).astype(np.float32)
        spot = np.clip((edges[:-1] + edges[1:]) / 2 - .5, 0, old - 1)
        low = np.minimum(spot.astype(int), old - 2)
        f = (spot - low)[(...,) + (None,) * (a.ndim - 1)].astype(np.float32)
        return a[low] * (1 - f) + a[low + 1] * f
    return along(along(a, h).swapaxes(0, 1), w).swapaxes(0, 1)


def blur(a, sigma):
    h, w = a.shape[:2]
    pad = int(sigma * 3)
    a = np.pad(a, ((pad, pad), (pad, pad), (0, 0)))
    fy, fx = np.fft.fftfreq(h + 2 * pad)[:, None], np.fft.rfftfreq(w + 2 * pad)[None]
    keep = np.exp(-2 * (np.pi * sigma) ** 2 * (fx ** 2 + fy ** 2))[..., None]
    return np.fft.irfft2(np.fft.rfft2(a, axes=(0, 1)) * keep, a.shape[:2], axes=(0, 1))[pad:pad + h, pad:pad + w].astype(np.float32)


def plate(job):
    """The plate colour, with a little light behind the object. The grain stops the dark gradient from showing steps."""
    w, h = job["size"]
    color = np.array([int(job["plate"][i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    out = np.repeat(np.repeat(color[None, None], h, 0), w, 1)
    if job.get("halo"):
        cx, cy, rx, ry, lift = job["halo"]
        out += (lift * np.exp(-(((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2)))[..., None]
    return out + np.random.default_rng(7).normal(0, .0022, (h, w, 1)).astype(np.float32)


def premultiply(a, melt=0):
    """`melt` fades the picture out over that share of its width at the sides and the foot, so a floor doesn't end in a line."""
    h, w = a.shape[:2]
    alpha = a[..., 3:]
    if melt:
        y, x = np.mgrid[0:h, 0:w].astype(np.float32)
        near = np.clip(np.minimum(np.minimum(x, w - 1 - x), h - 1 - y) / (melt * w), 0, 1)[..., None]
        alpha = alpha * near * near * (3 - 2 * near)
    return np.concatenate([a[..., :3] * alpha, alpha], 2)


def develop(job, picture, ground):
    """One render on its plate. Orange light spills a little, the way it does in a lens."""
    w, h = job["size"]
    out = ground.copy()
    for layer, (x, y, lw, lh) in picture:
        both = resize(premultiply(layer, job.get("melt", 0)), lw, lh)
        x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + lw, w), min(y + lh, h)
        part = both[y0 - y:y1 - y, x0 - x:x1 - x]
        out[y0:y1, x0:x1] = part[..., :3] + out[y0:y1, x0:x1] * (1 - part[..., 3:])
    hot = out * np.clip((out[..., :1] - out[..., 2:] - .38) * 2.4, 0, 1)
    small = resize(hot, w // 4, h // 4)
    spill = sum(resize(blur(small, s * w / 5760), w, h) * k for s, k in ((10, .30), (34, .24), (90, .16)))
    if job["theme"] == "dark":
        return np.clip(out + spill * job.get("bloom", 1) * (1 - np.clip(out, 0, 1)), 0, 1)
    veil = np.clip(spill.max(2, keepdims=True) * .5 * job.get("bloom", 1), 0, 1)
    return np.clip(out * (1 - veil) + veil * np.array([1, .52, .38], np.float32), 0, 1)


def set_type(job, out):
    kind = read(job["type"])
    return out * (1 - kind[..., 3:]) + kind[..., :3] * kind[..., 3:]


def corners(job, out):
    """Rounded corners, cut into the transparency."""
    w, h = job["size"]
    r = job["corner"]
    y, x = np.mgrid[0:h, 0:w].astype(np.float32) + .5
    far = np.hypot(np.maximum(np.maximum(r - x, x - (w - r)), 0), np.maximum(np.maximum(r - y, y - (h - r)), 0))
    return np.concatenate([out, np.clip(r - far + .5, 0, 1)[..., None]], 2)


def chunks(path):
    """The parts of a still WebP that hold the picture."""
    body, at, out = path.read_bytes(), 12, b""
    while at < len(body):
        name, size = body[at:at + 4], struct.unpack("<I", body[at + 4:at + 8])[0]
        whole = body[at:at + 8 + size + size % 2]
        if name in (b"ALPH", b"VP8 ", b"VP8L"):
            out += whole
        at += len(whole)
    return out


def film(first, rest, box, size, ms, path):
    """first: a whole picture. rest: pictures of the part in `box` that moves. Loops for ever and ends where it began."""
    three = lambda v: struct.pack("<I", v)[:3]
    wrap = lambda name, body: name + struct.pack("<I", len(body)) + body + b"\0" * (len(body) % 2)
    x, y, w, h = box
    frame = lambda body, x, y, w, h: wrap(b"ANMF", three(x // 2) + three(y // 2) + three(w - 1) + three(h - 1) + three(ms) + b"\2" + body)  # 2: draw over what is there
    body = wrap(b"VP8X", b"\x12\0\0\0" + three(size[0] - 1) + three(size[1] - 1)) + wrap(b"ANIM", b"\0\0\0\0" + struct.pack("<H", 0))
    body += frame(chunks(first), 0, 0, *size) + b"".join(frame(chunks(p), x, y, w, h) for p in rest)
    path.write_bytes(b"RIFF" + struct.pack("<I", len(body) + 4) + b"WEBP" + body)


def main():
    for job in json.loads(Path(sys.argv[-1]).read_text()):
        target = ROOT / job["out"]
        if job.get("clear"):  # no plate and no type: the page shows through
            (path, (x, y, lw, lh)), (w, h) = job["layers"][0], job["size"]
            small, out = resize(premultiply(read(path), job.get("melt", 0)), lw, lh), np.zeros((h, w, 4), np.float32)
            x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + lw, w), min(y + lh, h)
            out[y0:y1, x0:x1] = small[y0 - y:y1 - y, x0 - x:x1 - x]
            out[..., :3] /= np.maximum(out[..., 3:], 1e-4)
            save(out, target, job["quality"])
            print(f"SAVED {target.stat().st_size / 1024:6.0f} KB  {job['out']}", flush=True)
            continue
        ground = plate(job)
        still = develop(job, [(read(p), box) for p, box in job["layers"]], ground)
        save(corners(job, set_type(job, still)), target, job["quality"])
        print(f"SAVED {target.stat().st_size / 1024:6.0f} KB  {job['out']}", flush=True)
        if job.get("frames"):
            x, y, w, h = job["moves"]
            with tempfile.TemporaryDirectory() as folder:
                parts = []
                yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
                W, H = job["size"]  # blended into the still around it, except along the picture's own edge
                sides = [d for d, inside in ((xx, x > 0), (w - 1 - xx, x + w < W), (yy, y > 0), (h - 1 - yy, y + h < H)) if inside]
                edge = np.clip(np.minimum.reduce(sides) / job["feather"], 0, 1)[..., None]
                edge = edge * edge * (3 - 2 * edge)
                begin = None
                for i, p in enumerate(job["frames"]):
                    now = develop(job, [(read(p), job["layers"][0][1])], ground)
                    if begin is None:
                        begin = now
                    mixed = set_type(job, begin * 1.0)
                    part = mixed[y:y + h, x:x + w] * (1 - edge) + set_type(job, now)[y:y + h, x:x + w] * edge
                    if i == 0:
                        opening = Path(folder) / "first.webp"
                        save(corners(job, set_type(job, begin)), opening, job["quality"])
                    else:
                        parts.append(Path(folder) / f"{i}.webp")
                        save(part, parts[-1], job["film_quality"])
                reel = target.with_name(target.stem + "-motion.webp")
                film(opening, parts, (x, y, w, h), job["size"], job["ms"], reel)
            print(f"SAVED {reel.stat().st_size / 1024:6.0f} KB  {reel.relative_to(ROOT)}", flush=True)


main()
