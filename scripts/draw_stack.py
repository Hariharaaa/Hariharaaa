"""An industrial computer in eight layers, one for each kind of tool. The film takes it apart, the names stand beside their layers and never move."""
import json
import math
from pathlib import Path

from draw_workshop import ORANGE, WHITE, film, label, panel, shade
from svgkit import Story, measure, n, text

ICONS = json.loads((Path(__file__).parent / "icons.json").read_text())  # Simple Icons, CC0
OWN = {  # not in that set, so drawn here: outlines on the same 24 by 24 grid
    "java": '<path d="M5.5 10.5h10.6v4.6a4 4 0 0 1-4 4H9.500a4 4 0 0 1-4-4zM16.100 11.600h1.400a2.400 2.400 0 0 1 0 4.800h-1.600M4.500 21.500h12.600M9 8c-1.600-1.600 1.600-2.600 0-4.800M12.600 8c-1.600-1.600 1.600-2.600 0-4.800"/>',
    "html5": '<path d="M4 2.500h16l-1.500 16.800L12 21.500l-6.500-2.200zM16 7H8.200l.4 4.600h7l-.5 4.700-3.100 1-3.100-1-.2-1.900"/>',
    "css": '<path d="M4 2.500h16l-1.500 16.800L12 21.500l-6.500-2.200zM8 7h8L8.400 11.600h7.200l-.5 4.700-3.100 1-3.100-1-.2-1.900"/>',
    "three": '<path d="M3 3l18 4.800L8 21zM12 5.400l-6.500 6.600 9 2.400zM7.500 4.200L5.500 12M16.500 6.600L14.500 14.400M10 13.200L8 21"/>',
    "rest": '<path d="M8.500 4C6 4 6.500 6 6.500 8.500S5.500 12 4 12c1.500 0 2.500 1 2.500 3.500S6 20 8.500 20M15.500 4c2.500 0 2 2 2 4.500s1 3.500 2.500 3.500c-1.500 0-2.500 1-2.500 3.500s.5 4.500-2 4.500M9.500 12h.1M12 12h.1M14.500 12h.1"/>',
    "layers": '<path d="M12 3l9 4.800-9 4.800-9-4.800zM3.500 12.200L12 16.700l8.500-4.500M3.500 16.400L12 20.900l8.500-4.500"/>',
    "tree": '<circle cx="12" cy="4.800" r="2.300"/><circle cx="6.500" cy="12" r="2.300"/><circle cx="17.500" cy="12" r="2.300"/><circle cx="3.800" cy="19.300" r="1.800"/><circle cx="9.600" cy="19.300" r="1.800"/><path d="M10.600 6.600L7.900 10.200M13.400 6.600l2.700 3.600M5.600 14.100l-1.100 3.500M7.500 14.100l1.300 3.500"/>',
    "shap": '<path d="M12 3v18M12 5.500h7.500M12 10h4.500M12 14.500H5M12 19H8.500" stroke-width="2"/>',
    "agents": '<rect x="6" y="7.500" width="12" height="10" rx="3"/><path d="M12 7.500V4M10 12h.1M14 12h.1M10 15h4M6 12.500H3.500M20.500 12.500H18M9 17.500v3M15 17.500v3"/><circle cx="12" cy="3.200" r="1"/>',
    "soroban": '<rect x="3.500" y="4" width="17" height="16" rx="2"/><path d="M3.500 9h17M8 4v16M12 4v16M16 4v16"/><circle cx="8" cy="12.500" r="1.300"/><circle cx="12" cy="16" r="1.300"/><circle cx="16" cy="12.500" r="1.300"/>',
    "midnight": '<path d="M19.500 14.600A8.300 8.300 0 1 1 10 4a6.600 6.600 0 0 0 9.500 10.600z"/><path d="M17 4v4M15 6h4"/>',
    "git": '<path d="M12 2.500l9.500 9.500-9.500 9.500L2.500 12zM10.200 7.200v9.600M10.200 9.400l4.200 3.200"/><circle cx="10.200" cy="7.600" r="1.300"/><circle cx="10.200" cy="16.400" r="1.300"/><circle cx="14.800" cy="12.800" r="1.300"/>',
    "blender": '<circle cx="14" cy="13.500" r="6.500"/><circle cx="14" cy="13.500" r="2.200"/><path d="M12.500 3.500l6.600 5M3 15.500l8.200-8.200M5.500 9.500h5"/>',
}
STACK = [
    ("Languages", [("python", "Python"), ("javascript", "JavaScript"), ("typescript", "TypeScript"), ("java", "Java"), ("swift", "Swift"), ("dart", "Dart"), ("rust", "Rust")]),
    ("Frontend", [("react", "React.js"), ("nextdotjs", "Next.js"), ("html5", "HTML"), ("css", "CSS"), ("tailwindcss", "Tailwind CSS"), ("three", "Three.js")]),
    ("Backend", [("flask", "Flask"), ("fastapi", "FastAPI"), ("nodedotjs", "Node.js"), ("rest", "REST APIs")]),
    ("Mobile and desktop", [("flutter", "Flutter"), ("swift", "SwiftUI"), ("layers", "Core Animation")]),
    ("Artificial intelligence", [("claude", "Claude API"), ("googlegemini", "Gemini"), ("tree", "XGBoost"), ("shap", "SHAP"), ("agents", "AI Agents")]),
    ("Database and cloud", [("firebase", "Firebase"), ("supabase", "Supabase"), ("postgresql", "PostgreSQL"), ("amazonwebservices", "AWS"), ("vercel", "Vercel")]),
    ("Blockchain", [("stellar", "Stellar"), ("soroban", "Soroban"), ("midnight", "Midnight"), ("ethereum", "Ethereum"), ("ipfs", "IPFS")]),
    ("Engineering tools", [("git", "Git"), ("githubactions", "GitHub Actions"), ("docker", "Docker"), ("blender", "Blender"), ("figma", "Figma")]),
]
SIZE = (820, 1040)  # of the film
YAW, PITCH, FAR, LOOK, LENS = math.radians(33), math.radians(23), 15.4, 2.78, 62  # its camera, as in blender/workshop/places.py
WIDE, DEEP, GAP = 3.0, 2.1, .700  # one layer, and the distance between two when the computer is open


def words():
    return "Tools I work with, as the layers of an industrial computer that comes apart and closes again. " + " ".join(f"{group}: {', '.join(name for _, name in items)}." for group, items in STACK)


def spot(x, y, z):
    """Where a point of the scene is in the film."""
    eye = (FAR * math.sin(YAW) * math.cos(PITCH), -FAR * math.cos(YAW) * math.cos(PITCH), FAR * math.sin(PITCH))
    side, up = (math.cos(YAW), math.sin(YAW), 0), (-math.sin(YAW) * math.sin(PITCH), math.cos(YAW) * math.sin(PITCH), math.cos(PITCH))
    p = (x, y, z - LOOK)
    dot = lambda a, b: sum(i * j for i, j in zip(a, b))
    k = LENS / 36 * SIZE[1] / (FAR - dot(p, eye) / FAR)
    return SIZE[0] / 2 + dot(p, side) * k, SIZE[1] / 2 - dot(p, up) * k


def ends(layer):
    """The left and the right corner of an open layer, 0 at the top."""
    z = .36 + (7 - layer) * GAP
    corners = [spot(i * WIDE / 2, j * DEEP / 2, z) for i in (-1, 1) for j in (-1, 1)]
    return min(corners), max(corners)


def glyph(icon, size, fill):
    k = size / 24
    art = f'<path fill="{fill}" d="{ICONS[icon]}"/>' if icon in ICONS else f'<g fill="none" stroke="{fill}" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">{OWN[icon]}</g>'
    return f'<g transform="translate({n(-size / 2)} {n(-size / 2)}) scale({k:.3f})">{art}</g>'


def badge(x, y, i, r):
    return f'<circle cx="{n(x)}" cy="{n(y)}" r="{r}" fill="{ORANGE}"/>' + text(str(i + 1), x, y + r * .38, r * 1.1, "#1A0700", "strong", "middle")


def group(T, i, x, y, size, step, column=0):
    """One layer's tools in two columns, each with its mark in a small key. Returns (drawing, y of its end)."""
    title, items = STACK[i]
    out = badge(x + size * .72, y - size * .36, i, size * .72) + text(title, x + size * 1.9, y, size * 1.24, T.ink, "strong")
    half = (len(items) + 1) // 2
    column = column or max(measure(name, size) for _, name in items[:half]) + size * 3.2
    for k, (icon, name) in enumerate(items):
        xx, yy = x + k // half * column, y + step * (k % half + 1) + size * .5
        r = size * .78
        out += (f'<rect x="{n(xx)}" y="{n(yy - size * .36 - r)}" width="{n(2 * r)}" height="{n(2 * r)}" rx="{n(r * .3)}" fill="{T.plate}" stroke="{T.line}" stroke-width="1.500"/><g transform="translate({n(xx + r)} {n(yy - size * .36)})">{glyph(icon, size * .98, T.hot if icon in OWN else T.ink)}</g>'
                + text(name, xx + 2 * r + size * .5, yy, size, T.ink))
    return out, y + step * half + size


def desktop(T):
    w, h, s = 1200, 1112, Story(10, 60)
    left = (w - SIZE[0]) / 2
    out = film(T, "stack", (left, 36, *SIZE), SIZE) + f'<rect width="{w}" height="{h}" fill="url(#sides)"/><rect width="{w}" height="140" fill="url(#top)"/><rect y="{h - 140}" width="{w}" height="140" fill="url(#foot)"/>'
    seen = s.at({(0, 20): "opacity:0", (30, 78): "opacity:1", (88, 100): "opacity:0"})
    lines = ""
    for i in range(8):
        k, right = i // 2, i % 2
        x, y = (858 if right else 44), (106 + k * 262 if right else 92 + k * 262)
        a, b = ends(i)[right]
        a, b = a + left, b + 36
        start = x - 16 if right else x + 292
        bend = start - 34 if right else start + 34
        lines += f'<path d="M{start} {y - 7}H{bend}L{n(a)} {n(b)}" fill="none" stroke="{ORANGE}" stroke-width="1.700"/><circle cx="{n(a)}" cy="{n(b)}" r="5" fill="{T.back}" stroke="{ORANGE}" stroke-width="2.200"/>'
        out += group(T, i, x, y, 19.5, 38)[0]
    out += f"<g{seen}>{lines}</g>"
    defs = (shade("sides", ((0, 1), (.17, 1), (.28, .8), (.35, 0), (.65, 0), (.715, .8), (.83, 1), (1, 1)), color=T.back)
            + shade("top", ((0, 1), (.28, 1), (1, 0)), 0, 0, 0, 1, T.back) + shade("foot", ((0, 0), (.72, 1), (1, 1)), 0, 0, 0, 1, T.back))
    return panel(T, w, h, words(), out, defs, s)


def mobile(T):
    w, s = 640, Story(10, 60)
    k = w / SIZE[0]
    art = SIZE[1] * k
    out = film(T, "stack", (0, 0, w, art), SIZE) + f'<rect y="{n(art - 90)}" width="{w}" height="92" fill="url(#foot)"/>'
    seen = s.at({(0, 20): "opacity:0", (30, 78): "opacity:1", (88, 100): "opacity:0"})
    out += f"<g{seen}>" + "".join(badge(ends(i)[1][0] * k + 24, ends(i)[1][1] * k, i, 17) for i in range(8)) + "</g>"
    y = art + 64
    for i in range(8):
        more, y = group(T, i, 40, y, 27, 54, 292)
        out, y = out + more, y + 62
    return panel(T, w, y - 36, words(), out, shade("foot", ((0, 0), (1, 1)), 0, 0, 0, 1, T.back), s)
