"""The tools, in orbit round a bright core, and the same tools in groups underneath. Icons stay upright while they travel."""
import json
import math
from pathlib import Path

from draw_activity import GLOW
from draw_space import CYAN, GRAPHITE, LINE, NAVY, ORANGE, SPACE, TITAN, WHITE, label, panel, shade, stars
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
    ("AI and machine learning", [("claude", "Claude API"), ("googlegemini", "Gemini"), ("tree", "XGBoost"), ("shap", "SHAP"), ("agents", "AI Agents")]),
    ("Database and cloud", [("firebase", "Firebase"), ("supabase", "Supabase"), ("postgresql", "PostgreSQL"), ("amazonwebservices", "AWS"), ("vercel", "Vercel")]),
    ("Blockchain", [("stellar", "Stellar"), ("soroban", "Soroban"), ("midnight", "Midnight"), ("ethereum", "Ethereum"), ("ipfs", "IPFS")]),
    ("Tools", [("git", "Git"), ("githubactions", "GitHub Actions"), ("docker", "Docker"), ("blender", "Blender"), ("figma", "Figma")]),
]
INNER, MIDDLE, OUTER = ("python", "typescript", "swift", "javascript", "rust", "dart"), ("react", "claude", "nextdotjs", "flutter", "fastapi", "three", "nodedotjs", "googlegemini"), ("stellar", "postgresql", "docker", "midnight", "firebase", "vercel", "ethereum", "supabase", "figma", "githubactions", "blender")
SWING = "cubic-bezier(.3642,0,.6358,1)"  # half a cosine: one of these sideways and one up and down make an ellipse


def words():
    return "Tools I work with. " + " ".join(f"{group}: {', '.join(name for _, name in items)}." for group, items in STACK)


def glyph(icon, size, fill):
    k = size / 24
    art = f'<path fill="{fill}" d="{ICONS[icon]}"/>' if icon in ICONS else f'<g fill="none" stroke="{fill}" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">{OWN[icon]}</g>'
    return f'<g transform="translate({n(-size / 2)} {n(-size / 2)}) scale({k:.3f})">{art}</g>'


def body(icon, r):
    """A small dark planet with the tool's mark on it."""
    return f'<circle r="{n(r * 1.25)}" fill="{CYAN}" opacity=".07"/><circle r="{r}" fill="url(#ball)" stroke="{LINE}" stroke-width="1.4"/><path d="M{n(-r * .78)} {n(-r * .5)}A{n(r * .93)} {n(r * .93)} 0 0 1 {n(r * .5)} {n(-r * .78)}" fill="none" stroke="#FFFFFF" stroke-width="1.6" opacity=".42" stroke-linecap="round"/>' + glyph(icon, r * 1.04, WHITE)


def system(s, cx, cy, rings, r):
    """rings: (icons, half width, half height, seconds for one turn)."""
    out, front = "", ""
    for icons, a, b, turn in rings:
        out += f'<ellipse cx="{cx}" cy="{cy}" rx="{a}" ry="{b}" fill="none" stroke="{TITAN}" stroke-width="1.2" opacity=".26"/><ellipse cx="{cx}" cy="{cy}" rx="{a}" ry="{b}" fill="none" stroke="{CYAN}" stroke-width="2" opacity=".5" pathLength="100" stroke-dasharray="7 93"{s.at({0: "stroke-dashoffset:0px", 100: "stroke-dashoffset:-100px"}, dur=turn * .6, delay=0, ease="linear")}/>'
        for i, icon in enumerate(icons):
            q = i / len(icons)
            x, y = -a * math.cos(math.tau * q), -b * math.cos(math.tau * (q - .25))
            depth = lambda v: .86 + .22 * (v / b + 1) / 2
            side = s.at({(0, 100): f"transform:translateX({-a}px)", 50: f"transform:translateX({a}px)"}, dur=turn, delay=round(-q * turn, 2), ease=SWING)
            high = s.at({(0, 100): f"transform:translateY({-b}px) scale({depth(-b):.2f})", 50: f"transform:translateY({b}px) scale({depth(b):.2f})"}, dur=turn, delay=round(-((q - .25) % 1) * turn, 2), ease=SWING)
            front += f'<g transform="translate({cx} {cy})"><g transform="translate({n(x)} 0)"{side}><g transform="translate(0 {n(y)}) scale({depth(y):.2f})"{high}>{body(icon, r)}</g></g></g>'
    return out + front


def core(s, x, y, r):
    beat = s.at({(0, 100): "transform:scale(1)", 50: "transform:scale(1.14)"}, dur=6, delay=0)
    flare = "".join(f'<ellipse rx="{n(r * 2.6)}" ry="{n(r * .05)}" fill="#FFE6C9" opacity=".16" transform="rotate({a})"/>' for a in (12, 72, 132))
    return f'<g transform="translate({x} {y})"><g{beat}><circle r="{n(r * 4.2)}" fill="url(#sun)"/>{flare}</g><circle r="{r}" fill="url(#heart)"/></g>'


DEFS = (GLOW + f'<radialGradient id="ball" cx=".36" cy=".30" r=".9"><stop stop-color="#2C3950"/><stop offset=".55" stop-color="{GRAPHITE}"/><stop offset="1" stop-color="{SPACE}"/></radialGradient>'
        '<radialGradient id="sun"><stop stop-color="#FFB27A" stop-opacity=".55"/><stop offset=".3" stop-color="#FF713D" stop-opacity=".20"/><stop offset="1" stop-color="#FF713D" stop-opacity="0"/></radialGradient>'
        '<radialGradient id="heart" cx=".42" cy=".38"><stop stop-color="#FFFFFF"/><stop offset=".45" stop-color="#FFE3BF"/><stop offset=".85" stop-color="#FF9A5C"/><stop offset="1" stop-color="#FF713D"/></radialGradient>')


def group(title, items, x, y, size, step, head):
    out = label(title, x, y, head)
    for i, (icon, name) in enumerate(items):
        yy = y + step * (i + 1) + step * .12
        out += f'<g transform="translate({n(x + size * .55)} {n(yy - size * .34)})">{glyph(icon, size * 1.05, CYAN if icon in OWN else WHITE)}</g>' + text(name, x + size * 1.65, yy, size, WHITE)
    return out


def desktop():
    w, h, s = 1200, 1150, Story(20, 0)
    out = f'<ellipse cx="600" cy="305" rx="620" ry="310" fill="url(#haze)" opacity=".20"/>' + stars(w, 600, 110, 23, s=s)
    out += core(s, 600, 305, 44) + system(s, 600, 305, ((INNER, 205, 88, 44), (MIDDLE, 365, 166, 66), (OUTER, 530, 246, 92)), 33)
    out += f'<path d="M48 612H{w - 48}" stroke="{LINE}" stroke-width="1.5"/>'
    for i, (title, items) in enumerate(STACK):
        out += group(title, items, 52 + (i % 4) * 285, 662 + (0 if i < 4 else 268), 20, 28.5, 15)
    return panel(w, h, words(), out, DEFS, s)


def mobile():
    w, s = 640, Story(20, 0)
    out = f'<ellipse cx="320" cy="300" rx="360" ry="300" fill="url(#haze)" opacity=".22"/>' + stars(w, 590, 70, 23, s=s)
    out += core(s, 320, 300, 34) + system(s, 320, 300, ((INNER[:5], 130, 92, 40), (MIDDLE, 205, 168, 60), (OUTER[:9], 272, 244, 84)), 31)
    out += f'<path d="M36 604H{w - 36}" stroke="{LINE}" stroke-width="2"/>'
    y = 660
    for a, b in zip(STACK[::2], STACK[1::2]):
        out += group(a[0].replace("machine learning", "ML"), a[1], 40, y, 27, 42, 20) + group(*b, 336, y, 27, 42, 20)
        y += 42 * max(len(a[1]), len(b[1])) + 82
    return panel(w, y - 34, words(), out, DEFS, s)
