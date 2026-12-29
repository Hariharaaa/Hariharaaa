"""Quiet Futurism: the palette, the mark, the hero, the principles and the toolkit.

One accent, one meaning. Everything is graphite and platinum except the exact point where a rule you can check makes the call.
"""
import json
import math
from pathlib import Path

from svgkit import Story, measure, motion, n, noise, smooth, svg, text

THEMES = {
    "dark": dict(plate="#0A0B0D", lift="#14161A", ink="#ECEEF0", mid="#9CA2AA", faint="#5B616A", line="#25292F", accent="#FF5A3C", glow="#FFFFFF", dark=True),
    "light": dict(plate="#F4F5F6", lift="#FFFFFF", ink="#14161A", mid="#565C65", faint="#9AA0A8", line="#D8DBDF", accent="#CC3812", glow="#FFFFFF", dark=False),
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


def name(theme, word):
    """A project's name. README headings can't be set this large or this light."""
    return svg(300, 64, word, text(word, 0, 48, 56, THEMES[theme]["ink"], "light", track=-1))


# ---- the hero: scattered lines reach the first stem of the H, order leaves the second ---------

ENTER = ("@keyframes rise{from{opacity:0;transform:translateY(18px)}}@keyframes grow{from{transform:scaleY(0)}}@keyframes strike{from{transform:scaleX(0)}}@keyframes in{from{opacity:0}}"
         ".r1{animation:rise 1.1s .1s cubic-bezier(.2,.7,.2,1) backwards}.r2{animation:rise 1.1s .25s cubic-bezier(.2,.7,.2,1) backwards}.r3{animation:rise 1.1s .5s cubic-bezier(.2,.7,.2,1) backwards}"
         ".r4{animation:rise 1.2s 2.1s cubic-bezier(.2,.7,.2,1) backwards}.g1{animation:grow 1.3s .2s cubic-bezier(.7,0,.2,1) backwards}.g2{animation:grow 1.3s .45s cubic-bezier(.7,0,.2,1) backwards}"
         ".f1{animation:in 1.6s .7s ease-out backwards}.f2{animation:in 1.6s 2s ease-out backwards}.st{animation:strike .8s 1.6s cubic-bezier(.7,0,.2,1) backwards}")


def gate(t, s, x0, xl, xr, x1, cy, half, count=35, sway=78):
    """The mark in its setting. x0 to xl is the reading, the crossbar is the call, xr to x1 is what follows from it."""
    ys = [cy - half + 2 * half * i / (count - 1) for i in range(count)]
    reading, lit = "", ""
    for i, y in enumerate(ys):
        pts = []
        for k in range(29):
            x = x0 + (xl - x0) * k / 28
            loose = ((xl - x) / (xl - x0)) ** 1.25
            pts.append((x, y + loose * sway * (noise(x / 170, i * .21, 5) * 1.25 + .55 * noise(x / 62, i * .33, 9))))
        d = smooth(pts, 4)
        reading += f'<path d="{d}" opacity="{.35 + .5 * abs(math.sin(i * 1.7)):.2f}"/>'
        if i in (3, 9, 14, 20, 26, 31):
            at = 4 + [3, 20, 9, 31, 14, 26].index(i) * 6
            lit += s.run(d, "url(#rl)", at, at + 26, "url(#rl)", 1.6, 7)
    breathe = s.at({(0, 100): "transform:none", 50: "transform:scaleY(1.045)"}, dur=14, delay=0)
    order = "".join(f'<path d="M{n(xr)} {n(y)}H{n(x1)}"/>' for y in ys if abs(y - cy) > 6)
    stem = lambda x: "".join(f'<path d="M{n(x + k * 6.5)} {n(-half - 22)}V{n(half + 22)}"/>' for k in (-2, -1, 0, 1, 2))
    call = f"M{n(xl - 13)} {n(cy)}H{n(x1)}"
    r = half + 74
    orbit = s.at({0: "transform:rotate(-64deg)", 100: "transform:rotate(296deg)"}, dur=48, ease="linear", delay=0)
    cx = (xl + xr) / 2
    ticks = "".join(f'<path d="M{n(cx + r * math.cos(a))} {n(cy + r * math.sin(a))}L{n(cx + (r + (11 if k % 15 == 0 else 5)) * math.cos(a))} {n(cy + (r + (11 if k % 15 == 0 else 5)) * math.sin(a))}"/>'
                    for k in range(180) for a in [k * math.pi / 90])
    return (f'<g class="f1"><g stroke="{t["faint"]}" stroke-width="1" opacity=".55">{ticks}</g><g transform="translate({n(cx)} {n(cy)})"><g{orbit}><circle cx="{n(r + 3)}" r="4" fill="{t["ink"]}"/></g></g></g>'
            f'<g class="f1"><g transform="translate({n(xl)} {n(cy)})"><g{breathe}><g transform="translate({n(-xl)} {n(-cy)})" fill="none" stroke="url(#rd)" stroke-width="1.15">{reading}</g></g></g>{lit}</g>'
            f'<g class="f2" stroke="url(#od)" stroke-width="1.15">{order}</g>'
            f'<g stroke="{t["ink"]}" stroke-width="1.7" transform="translate(0 {n(cy)})"><g class="g1">{stem(xl)}</g><g class="g2">{stem(xr)}</g></g>'
            f'<g transform="translate({n(xl - 13)} 0)"><g class="st"><path transform="translate({n(13 - xl)} 0)" d="{call}" stroke="url(#ca)" stroke-width="5"/></g></g>'
            + s.run(call, t["accent"], 52, 84, t["glow"] if t["dark"] else t["accent"], 5, 9))


def gate_defs(t, x0, xl, xr, x1, cy, half):
    return (fade("rd", x0, xl, t["mid"], 0, 1) + fade("rl", x0 + 30, xl, t["ink"], 0, 1) + fade("od", xr, x1, t["mid"], .95, .12) + light(t, (xl + xr) / 2, cy, half * 2.1)
            + f'<linearGradient id="ca" gradientUnits="userSpaceOnUse" x1="{n(xr)}" x2="{n(x1)}" y1="0" y2="0"><stop stop-color="{t["accent"]}"/><stop offset="1" stop-color="{t["accent"]}" stop-opacity=".25"/></linearGradient>')


HERO = "Harihara Srinivas T. AI Systems Engineer, Full-Stack Developer, Founder. AI reads and explains. Code you can check makes the call."


def hero(theme):
    t, w, h, s = THEMES[theme], 1200, 580, Story(10, 0)
    x0, xl, xr, cy, half = 560, 838, 1010, 290, 168
    copy = (f'<g class="r1">{text("HARIHARA", 58, 164, 108, t["ink"], "light", track=-2.5)}</g><g class="r2">{text("SRINIVAS T", 58, 270, 108, t["ink"], "light", track=-2.5)}</g>'
            f'<g class="r3">{text("AI Systems Engineer / Full-Stack Developer / Founder", 63, 318, 21, t["mid"])}</g>'
            f'<g class="r4">{text(CLAIM[0], 63, 482, 27, t["mid"])}{text(CLAIM[1], 63, 520, 27, t["ink"])}</g>')
    return plate(t, w, h, HERO, f'<path fill="url(#lt)" d="M0 0H{w}V{h}H0z"/>{gate(t, s, x0, xl, xr, w, cy, half)}{copy}', gate_defs(t, x0, xl, xr, w, cy, half), s, extra=ENTER)


def hero_mobile(theme):
    t, w, h, s = THEMES[theme], 640, 960, Story(10, 0)
    x0, xl, xr, cy, half = -20, 250, 390, 600, 132
    copy = (f'<g class="r1">{text("HARIHARA", 34, 140, 112, t["ink"], "light", track=-2.5)}</g><g class="r2">{text("SRINIVAS T", 34, 248, 112, t["ink"], "light", track=-2.5)}</g>'
            f'<g class="r3">{text("AI Systems Engineer", 40, 304, 29, t["mid"])}{text("Full-Stack Developer / Founder", 40, 342, 29, t["mid"])}</g>'
            f'<g class="r4">{text(CLAIM[0], 40, 862, 33, t["mid"])}{text(CLAIM[1], 40, 908, 33, t["ink"])}</g>')
    return plate(t, w, h, HERO, f'<path fill="url(#lt)" d="M0 0H{w}V{h}H0z"/>{gate(t, s, x0, xl, xr, w, cy, half, 27, 60)}{copy}', gate_defs(t, x0, xl, xr, w, cy, half), s, extra=ENTER)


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
    t, w, row, s = THEMES[theme], 1200, 92, Story(12, 0)
    h, gx, end = 116 + row * len(CALLS) + 14, 580, 1156
    out = "".join(text(head, x, 62, 18, t["mid"]) for head, x in zip(HEADS, (232, gx + 26, 900)))
    top, bottom = 92, h - 34
    out += "".join(f'<path d="M{gx + k * 5} {top}V{bottom}" stroke="{t["ink"]}" stroke-width="1.4"/>' for k in (-1, 0, 1))
    for i, (project, ai, call, check) in enumerate(CALLS):
        y = 150 + i * row
        out += text(project, 44, y + 9, 30, t["ink"], "light")
        read = wander(232, gx - 6, y + 24, i)
        quiet = not ai
        out += text(ai or NO_AI, 232, y + 5, 21, t["mid"] if quiet else t["ink"])
        if not quiet:
            out += f'<path d="{read}" fill="none" stroke="{t["mid"]}" stroke-width="1.4" opacity=".75"/>' + s.run(read, t["ink"], 6 + i * 9, 26 + i * 9, t["ink"], 1.6, 9)
        line = f"M{gx - 6} {y + 24}H{end}"
        out += (f'<path d="{line}" stroke="{t["line"]}" stroke-width="1.4"/><path d="M{gx - 6} {y + 24}H{gx + 276}" stroke="{t["accent"]}" stroke-width="3"/>' + s.run(line, t["accent"], 26 + i * 9, 44 + i * 9, t["ink"], 3, 7)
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
    ("Backend and databases", [("fastapi", "FastAPI"), ("flask", "Flask"), ("nodedotjs", "Node.js"), ("postgresql", "PostgreSQL"), ("supabase", "Supabase")]),
    ("Artificial intelligence", [("claude", "Claude"), ("googlegemini", "Gemini"), ("huggingface", "Hugging Face"), ("mediapipe", "MediaPipe"), ("streamlit", "Streamlit")]),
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
    t, w, h = THEMES[theme], 1200, 420
    out = ""
    for i, (group, items) in enumerate(STACK):
        x, y = 44 + (i % 3) * 382, 62 + (i // 3) * 190
        out += f'<path d="M{x} {y - 34}H{x + 350}" stroke="{t["line"]}" stroke-width="1.4"/>' + text(group, x, y, 19, t["mid"])
        for j, (icon, word) in enumerate(items):
            out += tool(t, icon, word, x + (j % 2) * 178, y + 42 + (j // 2) * 38, 20)
    return svg(w, h, toolkit_words(), f'<rect x=".75" y=".75" width="{w - 1.5}" height="{h - 1.5}" rx="9.5" fill="{t["plate"]}" stroke="{t["line"]}" stroke-width="1.5"/>{out}')


def toolkit_mobile(theme):
    t, w = THEMES[theme], 640
    out, y = "", 64
    for i, (group, items) in enumerate(STACK):
        if i:
            out += f'<path d="M36 {y - 46}H{w - 36}" stroke="{t["line"]}" stroke-width="1.5"/>'
        out += text(group, 36, y, 27, t["mid"])
        for j, (icon, word) in enumerate(items):
            out += tool(t, icon, word, 36 + (j % 2) * 292, y + 56 + (j // 2) * 50, 28)
        y += 56 + 50 * math.ceil(len(items) / 2) + 58
    h = y - 58
    return svg(w, h, toolkit_words(), f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="14" fill="{t["plate"]}" stroke="{t["line"]}" stroke-width="2"/>{out}')
