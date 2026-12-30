"""The observatory itself: the hero, the identity file, one card for each project, mission control and the last transmission.

What the cards say comes from data/projects.json. The films come from art/, made by scripts/compose.py.
"""
import json
from pathlib import Path

from draw_space import ART, BLUE, CYAN, GRAPHITE, LINE, NAVY, ORANGE, SPACE, TITAN, WHITE, button, chips, clean, data_uri, label, medal, panel, para, shade
from svgkit import Story, measure, n, text

ROOT = Path(__file__).parent.parent
MISSIONS = json.loads((ROOT / "data/projects.json").read_text())["missions"]


def film(name, box, size, look=None):
    """A film in a window. `look` is the part of the picture to show, for phones, where the subject has to fill the frame."""
    x, y, w, h = box
    a, b, c, d = look or (0, 0, *size)
    still, moving = ART / f"{name}.webp", ART / f"{name}.avif"
    image = lambda path, more="": f'<image{more} width="{size[0]}" height="{size[1]}" href="{data_uri(path)}"/>'
    return (f'<svg x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}" viewBox="{n(a)} {n(b)} {n(c)} {n(d)}" preserveAspectRatio="xMidYMid slice">'
            + image(still) + (image(moving, ' class="film"') if moving.exists() else "") + "</svg>")


def lamp(s, x, y, color=CYAN, r=5, order=0):
    return f'<circle cx="{n(x)}" cy="{n(y)}" r="{r}" fill="{color}"{s.at({(0, 100): "opacity:1", 50: "opacity:.3"}, dur=3, delay=-order * .7)}/>'


# ---- 01: arrival -------------------------------------------------------------------------------------

NAME, ROLE, ALSO = ("HARIHARA", "SRINIVAS T"), "AI Systems Engineer", "Full-Stack Developer · Founder"
MOTTO = "Exploring the intersection of intelligence, technology and real-world impact."
HERO = ("Harihara Srinivas T. AI Systems Engineer. Full-Stack Developer and Founder. " + MOTTO + " An astronaut floats above India at night, as the sun comes up behind the Earth and the windows of a "
        "research station light up one after another. A signal runs from the station down to Chennai.")


def plate(s, x, y, w, h):
    """The holographic panel behind the name. It lights up while the signal is on its way; the words are always there."""
    glow = s.at({(0, 56): "opacity:.0", 64: "opacity:1", (66, 82): "opacity:.85", (92, 100): "opacity:0"})
    scan = s.at({(0, 60): f"transform:translateY(0);opacity:0", 62: "transform:translateY(0);opacity:.9", 78: f"transform:translateY({h}px);opacity:.9", (80, 100): f"transform:translateY({h}px);opacity:0"})
    c, r = 26, 14
    marks = f"M{x} {y + c}V{y + r}Q{x} {y} {x + r} {y}H{x + c}M{x + w - c} {y}H{x + w - r}Q{x + w} {y} {x + w} {y + r}V{y + c}M{x + w} {y + h - c}V{y + h - r}Q{x + w} {y + h} {x + w - r} {y + h}H{x + w - c}M{x + c} {y + h}H{x + r}Q{x} {y + h} {x} {y + h - r}V{y + h - c}"
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="url(#holo)"/><path d="{marks}" fill="none" stroke="{CYAN}" stroke-width="2.4" opacity=".75"/>'
            f'<g{glow}><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{CYAN}" fill-opacity=".05" stroke="{CYAN}" stroke-width="1.6"/></g>'
            f'<rect x="{x + 6}" y="{y}" width="{w - 12}" height="2" fill="{CYAN}" opacity="0"{scan}/>')


def hero(phone=False):
    s = Story(15, 0)
    w, h, size, x, y = (640, 890, 82, 44, 58) if phone else (1200, 720, 84, 64, 72)
    wide, tall = (552, 378) if phone else (520, 408)
    out = film("hero-tall" if phone else "hero", (0, 0, w, h), (720, 1000) if phone else (1200, 720))
    out += f'<rect width="{w}" height="{h}" fill="url(#sky)"/>' + plate(s, x - 22, y - 26, wide, tall)
    at = y + 72
    for word in NAME:
        out += text(word, x - 3, at, size, WHITE, "display")
        at += size * .98
    at -= size * .98 - (54 if phone else 60)
    out += text(ROLE, x, at, 34, CYAN, "strong") + text(ALSO, x, at + 40, 26 if phone else 25, WHITE)
    words, foot = para(MOTTO, x, at + (80 if phone else 86), wide - 44, 24 if phone else 22, TITAN)
    out += words
    if not phone:  # where the signal goes. The coordinates are Chennai's
        out += f'<g opacity=".9">{lamp(s, x + 4, h - 58, ORANGE)}{text("Chennai", x + 20, h - 51, 20, WHITE, "strong")}{text("13.08° N  80.27° E", x + 110, h - 51, 19, TITAN)}</g>'
    defs = shade("holo", ((0, .86), (1, .74)) if phone else ((0, .62), (1, .30)), 0, 0, 1, 1, "#071020") + (shade("sky", ((0, .55), (.45, .1), (1, 0)), 0, 0, 0, 1) if phone else shade("sky", ((0, .62), (.52, 0), (1, 0))))
    return panel(w, h, HERO, out, defs, s, marks=False, back=False)


# ---- 02: identity ------------------------------------------------------------------------------------

HELLO = "Hey, I'm Harihara."
ABOUT = ("I'm a Computer Science Engineering student from Chennai, building products across AI, fintech, blockchain and full-stack development.",
         "I enjoy turning complex problems into practical products, from financial intelligence and disaster relief to privacy-preserving applications.")
RECORD = (("gold", "SEBI TechSprint 2026", "Jury Award Winner, ₹50,000 prize"), ("moon", "Midnight Blockchain Challenge", "All six levels completed, $250 reward"),
          ("founder", "Founder of WebReel Studio", ""), ("college", "Chennai Institute of Technology", "Computer Science Engineering"))
ABOUT_WORDS = "Identity file. " + HELLO + " " + " ".join(ABOUT) + " " + " ".join(f"{a}{': ' + b if b else ''}." for _, a, b in RECORD)
BADGES = {"founder": '<path d="M-9 8V-6L0 -11 9 -6V8zM-4 8V1h8v7M-9 -1H9"/>', "college": '<path d="M-13 -3L0 -9 13 -3 0 3zM-7 0v7c3 3 11 3 14 0V0M13 -3v8"/>'}


def portrait(s, x, y, w, h):
    scan = s.at({0: "transform:translateY(0);opacity:0", 6: "transform:translateY(0);opacity:.8", 44: f"transform:translateY({h - 4}px);opacity:.8", (50, 100): f"transform:translateY({h - 4}px);opacity:0"}, delay=-3)
    out = f'<g clip-path="url(#face)">{film("portrait", (x, y, w, h), (640, 720))}<rect x="{x}" y="{y + h * .72:.0f}" width="{w}" height="{h * .28:.0f}" fill="url(#low)"/>'
    out += f'<rect x="{x}" y="{y}" width="{w}" height="3" fill="{CYAN}" opacity="0"{scan}/></g>'
    ticks = "".join(f"M{x + w - 10} {n(y + 40 + i * (h - 80) / 24)}h{-16 if i % 6 == 0 else -8}" for i in range(25))
    out += f'<path d="{ticks}" stroke="{CYAN}" stroke-width="1.5" opacity=".55"/><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="none" stroke="{LINE}" stroke-width="2"/>'
    c = 30
    out += f'<path d="M{x} {y + c}V{y + 14}Q{x} {y} {x + 14} {y}H{x + c}M{x + w - c} {y + h}H{x + w - 14}Q{x + w} {y + h} {x + w} {y + h - 14}V{y + h - c}" fill="none" stroke="{CYAN}" stroke-width="3"/>'
    return out, f'<clipPath id="face"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14"/></clipPath>' + shade("low", ((0, 0), (1, .92)), 0, 0, 0, 1)


def about(phone=False):
    s = Story(10, 0)
    if phone:
        w, h, box, x, wide, at, big, small = 640, 1482, (32, 32, 576, 600), 40, 560, 716, 60, 26.5
    else:
        w, h, box, x, wide, at, big, small = 1200, 720, (40, 40, 452, 640), 540, 612, 112, 62, 23.5
    face, defs = portrait(s, *box)
    out = face + text("Harihara Srinivas T", box[0] + 24, box[1] + box[3] - 54, 30, WHITE, "strong") + text("AI systems, full stack", box[0] + 24, box[1] + box[3] - 24, 23 if phone else 21, CYAN)
    out += lamp(s, box[0] + box[2] - 30, box[1] + 28, ORANGE)
    out += text(HELLO, x - 2, at, big, WHITE, "display")
    at += 58 if phone else 54
    for block in ABOUT:
        words, at = para(block, x, at, wide, small, TITAN, gap=1.42)
        out, at = out + words, at + 13
    row = 88 if phone else 76
    at += 12 if phone else 4
    for i, (kind, head, more) in enumerate(RECORD):
        y = at + i * row
        out += f'<path d="M{x} {n(y - 14)}H{x + wide}" stroke="{LINE}" stroke-width="1.5"/>'
        middle = y + row / 2 - 14
        if kind in BADGES:
            out += f'<circle cx="{x + 28}" cy="{n(middle)}" r="25" fill="{GRAPHITE}" stroke="{LINE}" stroke-width="1.5"/><g transform="translate({x + 28} {n(middle)}) scale(1.15)" fill="none" stroke="{CYAN}" stroke-width="1.7" stroke-linejoin="round">{BADGES[kind]}</g>'
        else:
            out += medal(kind, x + 28, middle, 24, s, i)
        out += text(clean(head), x + 74, middle + (-3 if more else 9), 27 if phone else 25, WHITE, "strong") + (text(clean(more), x + 74, middle + 28, 25 if phone else 21, ORANGE if i == 0 else TITAN) if more else "")
    return panel(w, h, ABOUT_WORDS, out, defs, s)


# ---- the projects --------------------------------------------------------------------------------------

SIZES = {"lead": (1200, 680), "wide": (1200, 560), "half": (840, 480)}
LOOK = {"vantage": (330, 0, 870, 680), "finotch": (380, 0, 820, 560), "dropwise": (410, 0, 790, 560), "dusk": (420, 20, 780, 540), "yonder": (420, 0, 780, 560)}  # where the subject is, for phones


def number(m):
    return f"Mission {MISSIONS.index(m) + 1:02d}" if m["group"] == "mission" else "Orbit " + str([k["id"] for k in MISSIONS if k["group"] == "chain"].index(m["id"]) + 1)


def words_for(m):
    return " ".join(x if x[-1] in ".!?" else x + "." for x in (f'{m["name"]}: {m["line"]}', m["card"], *m["mark"], m["alt"]))


def crest(s, m, x, y, wide, phone):
    """An award, or a measured result. Returns (drawing, y under it)."""
    if m["shape"] == "lead":
        big = 30 if phone else 29
        a, b, c = m["mark"]
        out = medal("gold", x + 46, y + 48, 42, s) + text(a, x + 112, y + 26, 23, TITAN) + text(b, x + 111, y + 60, big, ORANGE, "strong") + text(c, x + 112, y + 91, 24, WHITE, "strong")
        return out, y + 108
    out = f'<rect x="{x}" y="{n(y)}" width="4" height="{58 if len(m["mark"]) > 1 else 28}" rx="2" fill="{ORANGE}"/>'
    size = 26 if phone else 25
    while measure(clean(m["mark"][0]), size, "strong") > wide - 22:
        size -= .5
    out += text(clean(m["mark"][0]), x + 20, y + 21, size, WHITE, "strong")
    second = 24.5 if phone else 20
    while len(m["mark"]) > 1 and measure(clean(m["mark"][1]), second) > wide - 22:
        second -= .5
    return out + (text(clean(m["mark"][1]), x + 20, y + 52, second, TITAN) if len(m["mark"]) > 1 else ""), y + 66


def wide_card(m, phone=False):
    s, size = Story(10, 0), SIZES[m["shape"]]
    kicker = f'{number(m)} · {m["tag"]}'
    if phone:
        w, art, x, wide = 640, 440 if m["shape"] == "lead" else 400, 36, 568
        body, y = "", art + 34
        body += text(clean(kicker), x, y, 25, CYAN, "strong")
        y += 82
        body += text(m["name"], x - 3, y, 88, WHITE, "display")
        more, y = para(m["line"], x, y + 52, wide, 33, WHITE, "strong", 1.24)
        body += more
        more, y = para(m["card"], x, y + 8, wide, 27, TITAN)
        body += more
        if m["mark"]:
            more, y = crest(s, m, x, y - 4, wide, True)
            body, y = body + more, y + 22
        more, y = chips(m["stack"], x, y - 8, wide, 25)
        h = round(y + 38)
        out = film(m["id"], (0, 0, w, art), size, LOOK[m["id"]]) + f'<rect y="{art - 110}" width="{w}" height="112" fill="url(#down)"/><rect y="{art}" width="{w}" height="{h - art}" fill="{SPACE}"/>' + body + more
        return panel(w, h, words_for(m), out, shade("down", ((0, 0), (1, 1)), 0, 0, 0, 1), s)
    w, h = size
    x, wide, lead = 56, 456 if m["shape"] == "lead" else 440, m["shape"] == "lead"
    y = 80 if lead else 72
    body = lamp(s, x + 5, y - 7) + text(clean(kicker), x + 22, y, 21, CYAN, "strong")
    big = 112 if lead else 92
    y += big * .98
    body += text(m["name"], x - 4, y, big, WHITE, "display")
    more, y = para(m["line"], x, y + (58 if lead else 48), wide, 30 if lead else 28, WHITE, "strong", 1.24)
    body += more
    more, y = para(m["card"], x, y + 6, wide, 22.5 if lead else 22, TITAN, gap=1.46)
    body += more
    if m["mark"]:
        more, y = crest(s, m, x, y + (2 if lead else -8), wide, False)
        body, y = body + more, y + 14
    more, y = chips(m["stack"], x, max(y - 2, 0), wide + 60, 18.5)
    out = film(m["id"], (0, 0, w, h), size) + f'<rect width="{w}" height="{h}" fill="url(#left)"/><rect y="{h - 120}" width="{w}" height="120" fill="url(#down)"/>' + body + more
    if y > h - 24:
        raise ValueError(f"{m['name']}: the words need {y:.0f} of {h}")
    return panel(w, h, words_for(m), out, shade("left", ((0, .94), (.34, .82), (.56, .0), (1, 0))) + shade("down", ((0, 0), (1, .7)), 0, 0, 0, 1), s)


HALF = 760  # every half card is this tall, so pairs line up


def half_card(m):
    """Two of these stand side by side on a desktop, and one under the other on a phone."""
    s, w, art, x, wide = Story(10, 0), 600, 343, 34, 534
    y = art + 26
    body = lamp(s, x + 6, y - 8, r=6) + text(clean(f'{number(m)} · {m["tag"]}'), x + 24, y, 25, CYAN, "strong")
    size = 70
    while measure(m["name"], size, "display") > wide:
        size -= 1
    y += 72
    body += text(m["name"], x - 3, y, size, WHITE, "display")
    more, y = para(m["line"], x, y + 46, wide, 30, WHITE, "strong", 1.24)
    body += more
    more, y = para(m["card"], x, y + 6, wide, 25 if len(m["card"]) < 150 else 24, TITAN, gap=1.38)
    body += more
    if m["mark"]:
        more, y = crest(s, m, x, y - 4, wide, True)
        body, y = body + more, y + 6
    if y > HALF - 20:
        raise ValueError(f"{m['name']}: the words need {y:.0f} of {HALF}")
    if not m["mark"] and m["stack"]:
        more, y = chips(m["stack"], x, y + 2, wide, 23)
        body += more
        if y > HALF - 20:
            raise ValueError(f"{m['name']}: the chips need {y:.0f} of {HALF}")
    out = film(m["id"], (0, 0, w, art), SIZES["half"]) + f'<rect y="{art - 120}" width="{w}" height="122" fill="url(#down)"/><rect y="{art}" width="{w}" height="{HALF - art}" fill="{SPACE}"/>' + body
    return panel(w, HALF, words_for(m), out, shade("down", ((0, 0), (1, 1)), 0, 0, 0, 1), s, size=418)


# ---- mission control ------------------------------------------------------------------------------------

CONTROL = "Five decisions my projects had to make. Pick your answer first, then open the panel and see what the code does."


def control(phone=False):
    s, title = Story(10, 0), ("What would", "you do?")
    if phone:
        w, art, x = 640, 420, 36
        out = film("control", (0, 0, w, art), (1200, 560), (420, 0, 780, 512)) + f'<rect y="{art - 90}" width="{w}" height="92" fill="url(#down)"/>'
        body = text(" ".join(title), x - 2, art + 62, 62, WHITE, "display")
        words, y = para(CONTROL, x, art + 114, 568, 27)
        h = round(y + 12)
        out += f'<rect y="{art}" width="{w}" height="{h - art}" fill="{SPACE}"/>' + body + words
    else:
        w, h, x = 1200, 560, 56
        out = film("control", (0, 0, w, h), (1200, 560)) + f'<rect width="{w}" height="{h}" fill="url(#left)"/>'
        out += text(title[0], x - 4, 190, 78, WHITE, "display") + text(title[1], x - 4, 270, 78, WHITE, "display") + para(CONTROL, x, 326, 400, 24)[0]
    return panel(w, h, "Mission control. What would you do? " + CONTROL + " An astronaut stands at the controls of a space station, with the Earth in the window behind.", out,
                 shade("left", ((0, .9), (.3, .72), (.5, 0), (1, 0))) + shade("down", ((0, 0), (1, 1)), 0, 0, 0, 1), s)


# Each drawing below is 600 by 330 and tells its answer once per loop.

def box(x, y, w, h, words, color=LINE, ink=WHITE, more=""):
    lines = words.split("|")
    out = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{GRAPHITE}" stroke="{color}" stroke-width="2"{more}/>'
    return out + "".join(text(line, x + w / 2, y + h / 2 + 9 + (i - (len(lines) - 1) / 2) * 30, 25, ink, "strong", "middle") for i, line in enumerate(lines))


def wire(d, color=LINE, dash=""):
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="2.5" stroke-linejoin="round"{f" stroke-dasharray={chr(34)}{dash}{chr(34)}" if dash else ""}/>'


def tick(x, y, s, a, color=CYAN):
    return (f'<circle cx="{x}" cy="{y}" r="15" fill="{SPACE}" stroke="{LINE}" stroke-width="2"/><g{s.show(a, a + 3, .0)}><circle cx="{x}" cy="{y}" r="15" fill="{color}" fill-opacity=".18" stroke="{color}" stroke-width="2.4"/>'
            f'<path d="M{x - 6} {y}l4.5 5 8-9.5" fill="none" stroke="{color}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></g>')


def stop(x, y, s, a):
    return f'<g transform="translate({x} {y})"><g{s.pop(a, a + 6)}><circle r="17" fill="{SPACE}" stroke="{ORANGE}" stroke-width="3"/><path d="M-9 0H9" stroke="{ORANGE}" stroke-width="4" stroke-linecap="round"/></g></g>'


def ask_vantage(s):
    a, b, c, up = "M150 65H215", "M385 65H440", "M520 100V160H300V220", "M250 220V100"
    return (wire(a) + wire(b) + wire(c) + wire("M385 255H440") + wire(up, ORANGE, "7 8") + s.run(a, CYAN, 6, 16) + s.run(b, CYAN, 18, 28) + s.run(c, CYAN, 32, 48) + s.run("M385 255H440", CYAN, 52, 62)
            + box(0, 30, 150, 70, "Holdings") + box(215, 30, 170, 70, "Arithmetic", CYAN) + box(440, 30, 160, 70, "Score", CYAN) + box(215, 220, 170, 70, "Gemini") + box(440, 220, 160, 70, "Words") + stop(250, 160, s, 66)
            + text("reads the result", 418, 192, 24, TITAN, "text", "middle"))


def ask_levee(s):
    rows = ("Storm alert is high enough", "Landfall is in the region", "It falls in the time window", "Confidence is high enough", "The briefing is up to date")
    out = "".join(tick(18, 34 + i * 62, s, 6 + i * 10) + text(row, 48, 43 + i * 62, 25, WHITE) for i, row in enumerate(rows))
    out += wire("M392 34V282M392 96H430") + s.run("M392 282V96H430", CYAN, 56, 66)
    out += box(430, 52, 170, 88, "Payment", LINE) + f'<g{s.show(66, 72)}>{box(430, 52, 170, 88, "Payment", CYAN)}</g>'
    return out + wire("M515 214V140", ORANGE, "7 8") + box(430, 214, 170, 88, "AI says|Approved!", ORANGE) + stop(515, 177, s, 76)


def ask_dusk(s):
    out = f'<rect x="0" y="8" width="250" height="314" rx="14" fill="{NAVY}" stroke="{LINE}" stroke-width="2"/><rect x="340" y="8" width="260" height="314" rx="14" fill="{NAVY}" stroke="{CYAN}" stroke-width="2"/>'
    out += text("Private database", 125, 48, 25, TITAN, "strong", "middle") + text("On the chain", 470, 48, 25, CYAN, "strong", "middle")
    for i, (word, wide) in enumerate((("Memory", 150), ("Steady hands", 176), ("Speech", 128))):
        y = 96 + i * 76
        grow = s.at({(0, 100): "transform:scaleX(1)", (30 + i * 8): "transform:scaleX(.72)", (60 + i * 6): "transform:scaleX(.9)"})
        out += text(word, 24, y, 25, WHITE) + f'<rect x="24" y="{y + 14}" width="202" height="9" rx="4.5" fill="{GRAPHITE}"/><g transform="translate(24 {y + 14})"><rect width="{wide}" height="9" rx="4.5" fill="{BLUE}"{grow}/></g>'
    for i, word in enumerate(("Employee ID", "Fingerprint", "A counter", "Fit for duty: yes")):
        out += f'<g{s.show(34 + i * 9, 40 + i * 9, .25)}>{text(word, 392, 105 + i * 60, 25, WHITE)}</g>' + f'<circle cx="368" cy="{96 + i * 60}" r="6" fill="{ORANGE if i == 3 else CYAN}"/>'
    return out + wire("M250 165H340") + s.run("M250 165H340", CYAN, 14, 32) + f'<circle cx="295" cy="165" r="22" fill="{SPACE}" stroke="{CYAN}" stroke-width="3"/><path d="M286 165v-5a9 9 0 0 1 18 0v5M284 165h22v13h-22z" fill="none" stroke="{WHITE}" stroke-width="2.4" stroke-linejoin="round"/>'


def ask_kavrix(s):
    face = ("..2222..", ".223322.", "23344432", "23434342", "24455442", ".345543.", ".234432.", "33222233")
    tones = {"2": "#24344D", "3": "#4B6285", "4": "#7F97B8", "5": "#B4C5DB"}
    out = f'<rect x="0" y="16" width="224" height="224" rx="14" fill="{NAVY}" stroke="{CYAN}" stroke-width="2"/>'
    for y, row in enumerate(face):
        out += "".join(f'<rect x="{16 + x * 24}" y="{32 + y * 24}" width="24.5" height="24.5" fill="{tones[c]}"/>' for x, c in enumerate(row) if c != ".")
    line = "M224 92H400"
    out += wire(line) + s.run("M224 92H330", CYAN, 6, 22) + s.run("M224 92H330", CYAN, 62, 78) + box(400, 40, 200, 104, "Verification|server") + stop(345, 92, s, 24)
    out += f'<circle cx="582" cy="58" r="6" fill="{ORANGE}"{s.at({(0, 100): "opacity:1", 50: "opacity:.2"}, dur=2)}/>'
    out += text("Face stays blurred", 112, 280, 25, WHITE, "strong", "middle")
    return out + tick(290, 190, s, 34) + text("Status: unknown", 320, 199, 25, WHITE, "strong") + tick(290, 240, s, 50) + text("Tries again later", 320, 249, 25, WHITE, "strong")


def ask_finotch(s):
    out = f'<rect x="20" y="16" width="290" height="226" rx="16" fill="{NAVY}" stroke="{CYAN}" stroke-width="2.5"/><path d="M118 17h94v10q0 10 -10 10h-74q-10 0 -10 -10z" fill="{SPACE}" stroke="{CYAN}" stroke-width="2"/><path d="M0 258H330L314 276H16z" fill="{GRAPHITE}" stroke="{CYAN}" stroke-width="2.5" stroke-linejoin="round"/>'
    for i, word in enumerate(("Music", "Calendar", "Tasks", "Scripts")):
        out += tick(74, 74 + i * 44, s, 6 + i * 8) + text(word, 106, 83 + i * 44, 25, WHITE, "strong")
    for i, word in enumerate(("Lyrics", "Cover art", "Licence check")):
        y = 52 + i * 82
        d = f"M310 {y}H392"
        out += wire(d, LINE) + s.run(d, CYAN, 42 + i * 12, 54 + i * 12) + box(392, y - 32, 208, 64, word)
    return out + text("Stays on the Mac", 165, 314, 25, CYAN, "strong", "middle") + text("Goes online", 496, 314, 25, TITAN, "strong", "middle")


ASKS = (
    ("vantage", "Vantage", "Can an AI change your investment score?", "No. The score is arithmetic.",
     "A function adds up the score from your holdings. Gemini gets the finished numbers and puts them into words. Its instructions forbid it to work out a new figure or make a forecast.", ask_vantage),
    ("levee", "LEVee", "Can an AI agent release money without authorization?", "No. Five plain rules decide.",
     "All five must pass, and no AI takes part. Donors then get 60 minutes to skip. In the tests an AI answers \"Approved!\" to a pledge that's too large, and the limit of $1,000 for each storm still holds.", ask_levee),
    ("dusk", "Dusk", "Can you prove readiness without revealing private scores?", "Yes. The scores stay behind.",
     "Memory, steady hands and speech stay in Dusk's private database. The chain keeps an ID, a fingerprint of the result, a counter and one yes or no. Comparing fingerprints shows whether a result was changed.", ask_dusk),
    ("kavrix", "Kavrix", "What happens when the verification server stops responding?", "It assumes nothing.",
     "The face stays blurred, the person's status reads unknown, and Kavrix tries again later. Silence from a server never counts as a yes.", ask_kavrix),
    ("finotch", "Finotch", "Where does personal productivity data go?", "It stays on your Mac.",
     "Your music, calendar, tasks and scripts aren't uploaded. Finotch goes online for lyrics, cover art and the licence check, which sends an anonymous ID and the Mac's name. No analytics, no tracking.", ask_finotch),
)


def question(i, phone=False):
    _, name, ask, *_ = ASKS[i]
    s, (w, x) = Story(6, 0), (640, 100) if phone else (1200, 118)
    size = 32 if phone else min(33, 33 * (w - x - 120) / measure(clean(ask), 33, "strong"))
    words, y = para(ask, x, 88 if phone else 84, w - x - (84 if phone else 110), size, WHITE, "strong", 1.26)
    h = round(y - size * 1.26 + 36)
    ring = s.at({(0, 100): "opacity:.9", 50: "opacity:.35"}, delay=-i)
    out = f'<circle cx="{x - 50}" cy="{h // 2}" r="27" fill="{GRAPHITE}" stroke="{CYAN}" stroke-width="2"{ring}/>' + text(str(i + 1), x - 50, h // 2 + 10, 29, WHITE, "strong", "middle") + text(name, x, 45, 25 if phone else 22, CYAN, "strong") + words
    drop = s.at({(0, 60, ): "transform:none", 30: "transform:translateY(5px)"}, dur=3)
    out += f'<g transform="translate({w - 48} {h // 2})"><path d="M-12 -6L0 6 12 -6" fill="none" stroke="{TITAN}" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"{drop}/></g>'
    return panel(w, h, f"{name}. {ask}", out, "", s, marks=False)


def answer(i, phone=False):
    _, name, ask, short, long, draw = ASKS[i]
    s = Story(12)
    art = draw(s)
    if phone:
        w, x = 640, 36
        head, y = para(short, x, 76, 568, 44, WHITE, "display", 1.14)
        words, y = para(long, x, y + 4, 568, 27)
        h = round(y + 350)
        out = head + words + f'<g transform="translate(36 {y + 4:.0f}) scale(.946)">{art}</g>'
    else:
        w, h, x = 1200, 430, 48
        head, y = para(short, x, 100, 460, 46, WHITE, "display", 1.14)
        words, y = para(long, x, y + 4, 452, 23.5)
        out = head + words + f'<g transform="translate(552 50)">{art}</g>'
    return panel(w, h, f"{short} {long}", out, "", s)


# ---- the last transmission ------------------------------------------------------------------------------

TALK = (("Mission Control", "Harihara, what's your next destination?"), ("Astronaut", "Somewhere a difficult problem needs solving."),
        ("Mission Control", "How can we reach you?"), ("Astronaut", "Communication channel is open."))
LAST = "Let's build something worth discovering."


def voice(s, x, y, color, a, b):
    """A radio waveform. It only moves while its speaker talks."""
    out = ""
    for i in range(14):
        tall = (8, 17, 26, 14, 22, 30, 18, 25, 12, 28, 20, 24, 13, 7)[i]
        beat = s.at({(0, 100): "transform:scaleY(1)", 25: "transform:scaleY(.35)", 55: "transform:scaleY(1.1)", 80: "transform:scaleY(.5)"}, dur=.9 + i % 4 * .2, delay=round(-i * .17, 2))
        out += f'<g transform="translate({n(x + i * 6)} {n(y)})"><rect x="-1.5" y="{n(-tall / 2)}" width="3" height="{tall}" rx="1.5"{beat}/></g>'
    talk = s.at({(0, a - 1): "opacity:.0", a: "opacity:1", b: "opacity:1", (b + 2, 100): "opacity:0"})
    dots = "".join(f'<rect x="{n(x + i * 6 - 1.5)}" y="{n(y - 1.5)}" width="3" height="3" rx="1.5"/>' for i in range(14))
    return f'<g fill="{color}"><g{s.show(a - 1, a)}><g opacity=".45">{dots}</g></g><g opacity="0"{talk}>{out}</g></g>'


def closing(phone=False):
    s = Story(18, 90)
    x, wide, name, size = (36, 568, 25, 28) if phone else (56, 470, 21, 25)
    y = 548 if phone else 92
    out = ""
    for i, (who, words) in enumerate(TALK):
        a, color = 6 + i * 17, CYAN if i % 2 == 0 else WHITE
        line, after = para(words, x, y + size * 1.42, wide, size, TITAN if i % 2 == 0 else WHITE, gap=1.32)
        out += f'<g{s.show(a, a + 3, .0)}>' + text(who, x, y, name, color, "strong") + line + "</g>" + voice(s, x + measure(who, name, "strong") + 18, y - name * .35, color, a, a + 13)
        y = after + (14 if phone else 11)
    big = 54 if phone else 47
    last, y = para(LAST, x - 2, y + (40 if phone else 32), wide + 16, big, WHITE, "display", 1.12)
    out += f'<g{s.show(76, 80, .0)}>{last}</g>'
    if phone:
        w, art, h = 640, 508, round(y - 12)
        back = film("closing", (0, 0, w, art), (1200, 620), (420, 0, 780, 619)) + f'<rect y="{art - 80}" width="{w}" height="82" fill="url(#down)"/><rect y="{art}" width="{w}" height="{h - art}" fill="{SPACE}"/>'
    else:
        w, h = 1200, 620
        back = film("closing", (0, 0, w, h), (1200, 620)) + f'<rect width="{w}" height="{h}" fill="url(#left)"/>'
        if y > h + 12:
            raise ValueError(f"the last words need {y:.0f} of {h}")
    said = " ".join(f"{who}: {words}" for who, words in TALK)
    return panel(w, h, f"Final transmission. {said} {LAST} An astronaut stands on the Moon beside a radio dish and looks up at the Earth. A spacecraft crosses the sky, on its way to the stars.", back + out,
                 shade("left", ((0, .86), (.34, .74), (.54, 0), (1, 0))) + shade("down", ((0, 0), (1, 1)), 0, 0, 0, 1), s)
