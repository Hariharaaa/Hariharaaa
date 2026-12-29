"""Quiet Futurism: the palette, the mark, the hero, the principles and the toolkit.

One accent, one meaning. Everything is graphite and platinum except the exact point where a rule you can check makes the call.
"""
import json
import math
from pathlib import Path

from draw_mark import camera, sculpture
from svgkit import Story, measure, motion, n, noise, smooth, svg, text

THEMES = {
    "dark": dict(plate="#08090B", lift="#171A20", ink="#F5F5F7", mid="#A1A1AA", faint="#5D6068", line="#292C33", accent="#FF6846", glow="#FFFFFF", dark=True),
    "light": dict(plate="#F5F5F7", lift="#FFFFFF", ink="#111216", mid="#55565E", faint="#9A9BA3", line="#DADBE0", accent="#C93A14", glow="#FFFFFF", dark=False),
}
CLAIM = ("AI reads and explains.", "Code you can check makes the call.")


def plate(t, w, h, title, body, defs="", *stories, extra=""):
    """Every drawing sits on the same plate, so the page reads as one set."""
    style = motion(*stories).replace("<style>", "<style>" + extra, 1)
    return svg(w, h, title, f'{style}<defs><clipPath id="c"><rect width="{w}" height="{h}" rx="10"/></clipPath>{defs}</defs><g clip-path="url(#c)">'
               f'<path fill="{t["plate"]}" d="M0 0H{w}V{h}H0z"/>{body}</g><rect x=".75" y=".75" width="{w - 1.5}" height="{h - 1.5}" rx="9.5" fill="none" stroke="{t["line"]}" stroke-width="1.5"/>')


def fade(name, x1, x2, color, a=0, b=1, y1=0, y2=0):
    return (f'<linearGradient id="{name}" gradientUnits="userSpaceOnUse" x1="{n(x1)}" x2="{n(x2)}" y1="{n(y1)}" y2="{n(y2)}"><stop stop-color="{color}" stop-opacity="{a}"/>'
            f'<stop offset="1" stop-color="{color}" stop-opacity="{b}"/></linearGradient>')


def light(t, cx, cy, r, strength=.10):
    """Soft light from one place. On the pale plate it is white, so it lifts instead of tinting."""
    return f'<radialGradient id="lt" gradientUnits="userSpaceOnUse" cx="{n(cx)}" cy="{n(cy)}" r="{n(r)}"><stop stop-color="{t["glow"]}" stop-opacity="{strength if t["dark"] else .95}"/><stop offset="1" stop-color="{t["glow"]}" stop-opacity="0"/></radialGradient>'


# ---- the hero: the name, and the mark under a slowly moving studio light ---------------------------

HERO = "Harihara Srinivas T. AI Systems Engineer, Full-Stack Developer, Founder. AI reads and explains. Code you can check makes the call."
# The name and the letters are there from the first frame. Only the light arrives late, then the crossbar.
ENTER = ("@keyframes in{from{opacity:0}}@keyframes strike{from{transform:scaleX(0)}}.e1{animation:in 1.8s .15s ease-out backwards}.e2{animation:strike 1.1s .5s cubic-bezier(.6,0,.1,1) backwards}")


def stage(t, s, w, h, x, y, scale, floor, yaw=-27, pitch=13):
    """The mark standing on a floor, with its reflection sinking into it."""
    view = camera(yaw, pitch, scale, x, y)
    pool = f'<ellipse class="e1" cx="{n(x)}" cy="{n(floor)}" rx="{n(430 * scale)}" ry="{n(52 * scale)}" fill="url(#pool)"/>'
    halo = f'<ellipse class="e1" cx="{n(x + 20)}" cy="{n(y - 40 * scale)}" rx="{n(470 * scale)}" ry="{n(330 * scale)}" fill="url(#halo)"/>'
    return halo + pool + sculpture(t, view, wire=1.35 * scale ** .5, lamps=(.1, .5, .9, -.3, -.7), s=s)


def stage_defs(t):
    a = (.13, .10) if t["dark"] else (1, .16)
    ground = "#FFFFFF" if t["dark"] else "#20242A"
    return (f'<radialGradient id="halo"><stop stop-color="#FFFFFF" stop-opacity="{a[0]}"/><stop offset=".55" stop-color="#FFFFFF" stop-opacity="{a[0] * .3:.3f}"/><stop offset="1" stop-color="#FFFFFF" stop-opacity="0"/></radialGradient>'
            f'<radialGradient id="pool"><stop stop-color="{ground}" stop-opacity="{a[1]}"/><stop offset="1" stop-color="{ground}" stop-opacity="0"/></radialGradient>')


def hero(theme):
    t, w, h, s = THEMES[theme], 1200, 450, Story(18, 0)
    copy = (text("Harihara", 48, 132, 100, t["ink"], "light", track=-3) + text("Srinivas T", 48, 228, 100, t["ink"], "light", track=-3)
            + text("AI Systems Engineer / Full-Stack Developer / Founder", 54, 274, 20.5, t["mid"])
            + text(CLAIM[0], 54, 372, 27, t["mid"]) + text(CLAIM[1], 54, 408, 27, t["ink"]))
    return plate(t, w, h, HERO, stage(t, s, w, h, 870, 222, 1.12, 388) + copy, stage_defs(t), s, extra=ENTER)


def hero_mobile(theme):
    t, w, h, s = THEMES[theme], 640, 860, Story(18, 0)
    copy = (text("Harihara", 32, 130, 124, t["ink"], "light", track=-4) + text("Srinivas T", 32, 246, 124, t["ink"], "light", track=-4)
            + text("AI Systems Engineer", 40, 304, 30, t["mid"]) + text("Full-Stack Developer / Founder", 40, 344, 30, t["mid"])
            + text(CLAIM[0], 40, 766, 33, t["mid"]) + text(CLAIM[1], 40, 812, 33, t["ink"]))
    return plate(t, w, h, HERO, stage(t, s, w, h, 320, 540, 1.08, 698) + copy, stage_defs(t), s, extra=ENTER)


# ---- the principles, shown with the projects that keep them ---------------------------------------

CALLS = [(c["project"], c["ai"], c["call"], c["check"]) for c in json.loads((Path(__file__).parent.parent / "data/principles.json").read_text())]
NO_AI = "No part in the numbers"  # shown where data/principles.json has null
HEADS = ("What AI does", "What makes the call", "How you check it")


def principles_words():
    return "Who makes the call. " + " ".join(f"{p}. What AI does: {a or NO_AI}. What makes the call: {b}. How you check it: {c}." for p, a, b, c in CALLS)


def wander(x1, x2, y, k, amp=9):
    pts = [(x1 + (x2 - x1) * i / 16, y + amp * (1 - (i / 16) ** 2) * math.sin(i * 1.25 + k * 2) * (noise(i * .4, k, 3) + .6)) for i in range(17)]
    return smooth(pts, 3)


def principles(theme):
    t, w, row, s = THEMES[theme], 1200, 74, Story(12, 0)
    h, gx, end = 108 + row * len(CALLS), 580, 1156
    out = "".join(text(head, x, 54, 19, t["mid"]) for head, x in zip(HEADS, (232, gx + 26, 900)))
    top, bottom = 82, h - 26
    out += "".join(f'<path d="M{gx + k * 5} {top}V{bottom}" stroke="{t["ink"]}" stroke-width="1.4"/>' for k in (-1, 0, 1))
    for i, (project, ai, call, check) in enumerate(CALLS):
        y = 122 + i * row
        out += text(project, 44, y + 9, 30, t["ink"], "light")
        read = wander(232, gx - 6, y + 24, i)
        quiet = not ai
        out += text(ai or NO_AI, 232, y + 5, 21, t["mid"] if quiet else t["ink"])
        if not quiet:
            out += f'<path d="{read}" fill="none" stroke="{t["mid"]}" stroke-width="1.4" opacity=".75"/>' + s.run(read, t["ink"], 6 + i * 9, 26 + i * 9, t["ink"], 1.6, 9)
        line = f"M{gx - 6} {y + 24}H{end}"
        out += (f'<path d="{line}" stroke="{t["line"]}" stroke-width="1.4"/><path d="M{gx - 6} {y + 24}H{gx + 296}" stroke="{t["accent"]}" stroke-width="3"/>' + s.run(line, t["accent"], 26 + i * 9, 44 + i * 9, t["ink"], 3, 7)
                + text(call, gx + 26, y + 5, 21, t["ink"], "strong") + text(check, 900, y + 5, 21, t["ink"]))
    return plate(t, w, h, principles_words(), out, "", s)


def principles_mobile(theme):
    t, w, row, s = THEMES[theme], 640, 222, Story(12, 0)
    h = 44 + row * len(CALLS)
    out = ""
    for i, (project, ai, call, check) in enumerate(CALLS):
        y = 74 + i * row
        if i:
            out += f'<path d="M36 {y - 50}H{w - 36}" stroke="{t["line"]}" stroke-width="1.5"/>'
        out += text(project, 36, y + 4, 40, t["ink"], "light")
        for k, (head, words) in enumerate(zip(("AI", "The call", "The check"), (ai or NO_AI, call, check))):
            yy = y + 52 + k * 42
            out += text(head, 36, yy, 26, t["mid"]) + text(words, 190, yy, 27, t["mid"] if words == NO_AI else t["ink"], "strong" if k == 1 else "text")
        line = f"M170 {y + 72}V{y + 104}"
        out += f'<path d="M170 {y + 30}V{y + 144}" stroke="{t["line"]}" stroke-width="2"/><path d="{line}" stroke="{t["accent"]}" stroke-width="5"/>'
    return plate(t, w, h, principles_words(), out, "", s)


# ---- the toolkit ----------------------------------------------------------------------------------

ICONS = json.loads((Path(__file__).parent / "icons.json").read_text())  # Simple Icons, CC0
STACK = [
    ("Languages", [("python", "Python"), ("typescript", "TypeScript"), ("swift", "Swift"), ("javascript", "JavaScript"), ("dart", "Dart"), ("rust", "Rust")]),
    ("Frontend and mobile", [("nextdotjs", "Next.js"), ("react", "React"), ("tailwindcss", "Tailwind"), ("flutter", "Flutter"), ("figma", "Figma")]),
    ("Backend and databases", [("fastapi", "FastAPI"), ("flask", "Flask"), ("nodedotjs", "Node.js"), ("supabase", "Supabase"), ("postgresql", "PostgreSQL")]),
    ("Artificial intelligence", [("claude", "Claude"), ("googlegemini", "Gemini"), ("mediapipe", "MediaPipe"), ("streamlit", "Streamlit"), ("huggingface", "Hugging Face")]),
    ("Cloud and infrastructure", [("amazonwebservices", "AWS"), ("vercel", "Vercel"), ("docker", "Docker"), ("firebase", "Firebase"), ("githubactions", "GitHub Actions")]),
    ("Blockchain and payments", [("stellar", "Stellar"), (None, "Midnight"), ("ethereum", "Ethereum"), ("ipfs", "IPFS"), ("paypal", "PayPal")]),
]


def toolkit_words():
    return "Toolkit. " + " ".join(f"{group}: {', '.join(name for _, name in items)}." for group, items in STACK)


def tool(t, icon, word, x, y, size):
    k = size * 1.05 / 24
    if icon:
        art = f'<path transform="translate({n(x)} {n(y - size * .87)}) scale({k:.3f})" fill="{t["mid"]}" d="{ICONS[icon]}"/>'
    else:  # Midnight has no public-domain icon, so it gets a plain initial
        art = f'<circle cx="{n(x + 12 * k)}" cy="{n(y - size * .87 + 12 * k)}" r="{n(11 * k)}" fill="none" stroke="{t["mid"]}" stroke-width="1.6"/>' + text("M", x + 12 * k, y - size * .87 + 16.2 * k, size * .6, t["mid"], "strong", "middle")
    return art + text(word, x + size * 1.55, y, size, t["ink"])


def toolkit(theme):
    """One line for each group, so it reads like a specification."""
    t, w, row = THEMES[theme], 1200, 56
    h, out = 28 + row * len(STACK), ""
    for i, (group, items) in enumerate(STACK):
        y = 49 + i * row
        if i:
            out += f'<path d="M44 {y - 35}H{w - 44}" stroke="{t["line"]}" stroke-width="1.4"/>'
        out += text(group, 44, y, 19.5, t["mid"])
        for j, (icon, word) in enumerate(items):
            out += tool(t, icon, word, 306 + j * 147, y, 19)
    return svg(w, h, toolkit_words(), f'<rect x=".75" y=".75" width="{w - 1.5}" height="{h - 1.5}" rx="9.5" fill="{t["plate"]}" stroke="{t["line"]}" stroke-width="1.5"/>{out}')


def toolkit_mobile(theme):
    t, w = THEMES[theme], 640
    out, y = "", 64
    for i, (group, items) in enumerate(STACK):
        if i:
            out += f'<path d="M36 {y - 46}H{w - 36}" stroke="{t["line"]}" stroke-width="1.5"/>'
        out += text(group, 36, y, 27, t["mid"])
        for j, (icon, word) in enumerate(items):
            out += tool(t, icon, word, 36 + (j % 2) * 292, y + 50 + (j // 2) * 45, 28)
        y += 50 + 45 * math.ceil(len(items) / 2) + 52
    h = y - 52
    return svg(w, h, toolkit_words(), f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="14" fill="{t["plate"]}" stroke="{t["line"]}" stroke-width="2"/>{out}')
