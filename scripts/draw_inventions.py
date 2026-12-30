"""The machines and what they stand for: the hero, the badge, a card for each project, the vault, the archive, the diagnostics and the last assembly.

What the cards say comes from data/projects.json. The films come from art/, made by scripts/compose.py.
"""
import json
from pathlib import Path

from draw_workshop import AMBER, DRUM, EDGE, GREEN, ORANGE, WHITE, blend, chips, cog, drums, film, label, lamp, panel, para, screw, shade, shrink, signal, wrap
from svgkit import Story, measure, n, text

ROOT = Path(__file__).parent.parent
MISSIONS = json.loads((ROOT / "data/projects.json").read_text())["missions"]
INSIDE = 1200 - 2 * EDGE


# ---- 01: the Intelligence Core --------------------------------------------------------------------------

NAME, ROLE, ALSO = ("Harihara", "Srinivas T"), "AI Systems Engineer", "Full-Stack Developer • Founder"
MOTTO = "I build systems that turn complex information into decisions people can verify."
STEPS = (("Key fitted", 31, 80), ("Locks fastened", 46, 92), ("Parts inspected", 51, 95), ("Core running", 64, 88))  # and when each is true, in percent of the film
HERO = (f"{' '.join(NAME)}. {ROLE}. {ALSO.replace('•', 'and')}. {MOTTO} Two robotic arms finish a machine in a workshop: one fits a key, the other fastens the locks, a line of light checks the parts, "
        "the gears turn, the iris opens and the core glows orange.")


def hero(T, phone=False):
    s = Story(16, 72)  # the film opens at the same moment, see OPENS in compose.py
    if phone:
        w, h, size, x, y = 640, 1164, 96, 44, 686
        out = film(T, "hero-tall", (0, 0, w, 889), (720, 1000)) + f'<rect y="430" width="{w}" height="460" fill="url(#down)"/><rect y="888" width="{w}" height="{h - 888}" fill="{T.back}"/>'
    else:
        w, h, size, x, y = 1200, 742, 97, 62, 142
        out = film(T, "hero", (0, EDGE, w, 720), (1200, 720)) + f'<rect width="{w}" height="{h}" fill="url(#left)"/>'
    for word in NAME:
        out += text(word, x - 5, y, size, T.ink, "display", track=-1.5)
        y += size * .95
    y += -size * .95 + (62 if phone else 66)
    out += text(ROLE, x, y, 40 if phone else 32.5, T.hot, "strong") + text(ALSO, x, y + (42 if phone else 36), 27 if phone else 21.5, T.ink)
    words, y = para(MOTTO, x, y + (90 if phone else 88), 552 if phone else 322, 27 if phone else 23, T.soft)
    out += words
    for i, (word, on, off) in enumerate(STEPS):
        c = GREEN if i == 2 else ORANGE
        lit = s.at({(0, on): "opacity:.12", (on + 2, off): "opacity:1", (off + 3, 100): "opacity:.12"})
        xx, yy = (x + 9 + (i % 2) * 280, y + 22 + i // 2 * 44) if phone else (x + 9, y + 24 + i * 33)
        out += (f'<circle cx="{n(xx)}" cy="{n(yy)}" r="8.500" fill="#15181C" stroke="#7E858E" stroke-width="1.300"/><g{lit}><circle cx="{n(xx)}" cy="{n(yy)}" r="13" fill="{c}" opacity=".18"/><circle cx="{n(xx)}" cy="{n(yy)}" r="5" fill="{c}"/></g>'
                + text(word, xx + 21, yy + (8 if phone else 7), 25 if phone else 20, T.ink))
    a = .90 if T.dark else .82
    defs = shade("down", ((0, 0), (.42, a), (1, 1)), 0, 0, 0, 1, T.back) if phone else shade("left", ((0, a), (.27, a * .86), (.50, 0), (1, 0)), color=T.back)
    return panel(T, w, h, HERO, out, defs, s, screws=False)


# ---- 02: the badge --------------------------------------------------------------------------------------

HELLO = "Hey, I’m Harihara."
ABOUT = ("I'm a Computer Science Engineering student from Chennai, building products across artificial intelligence, fintech, blockchain and full-stack development.",
         "I enjoy solving problems where software has measurable real-world consequences, from financial intelligence and disaster relief to privacy-preserving applications.",
         "I'm the founder of WebReel Studio and Valter.ai.")
RECORD = (("₹50,000", "", "SEBI TechSprint 2026 prize", "Jury Award Winner"), ("6", "of 6 levels", "Midnight Blockchain Challenge", "All six levels completed"),
          ("$250", "reward", "Midnight Blockchain Challenge", "For all six levels"), ("2024–2028", "", "Chennai Institute of Technology", "Computer Science Engineering"))
ABOUT_WORDS = (f"{HELLO} {' '.join(ABOUT)} " + " ".join(f"{a}{' ' + b if b else ''}: {c}, {d}." for a, b, c, d in RECORD)
               + " A line of light reads an engraved badge while brass gears turn behind glass, and the display answers welcome.")


def tile(T, s, i, x, y, w, h, phone):
    """One figure on a mechanical counter, and what it stands for."""
    a, b, c, d = RECORD[i]
    size = 44 if phone else 46
    count, wide = drums(T, s, a.replace("–", "-"), x + 22, y + 24, size, 6 + i * 3, 24 + i * 3)
    if wide > w - 44:
        size *= (w - 44) / wide
        count, wide = drums(T, s, a.replace("–", "-"), x + 22, y + 24, size, 6 + i * 3, 24 + i * 3)
    low = y + 24 + (44 if phone else 46) * 1.34
    out = f'<rect x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{h}" rx="10" fill="{T.plate}" stroke="{T.line}" stroke-width="1.6"/>' + count
    if b:
        out += text(b, x + 22 + wide + 12, y + 24 + size * .95, shrink(b, w - wide - 50, 24 if phone else 21), T.soft)
    big, small = (25.5, 24.5) if phone else (21, 19)
    words, _ = para(c, x + 22, low + (38 if phone else 33), w - 40, big, T.ink, "strong", 1.24)
    return out + words + text(d, x + 22, y + h - 24, shrink(d, w - 40, small), T.hot if i == 0 else T.soft)


def about(T, phone=False):
    s = Story(20, 88)
    if phone:
        w, art, x, wide, at, big, small = 640, 618, 40, 560, 714, 62, 27.5
        out = film(T, "ident", (0, 0, w, art), (800, 760), (30, 0, 760, 735))
    else:
        w, art, x, wide, at, big, small = 1200, 534, 604, 544, 108, 63, 23.5
        out = film(T, "ident", (0, 0, 566, art), (800, 760), (0, 0, 800, 755))
    out += text(HELLO, x - 3, at, shrink(HELLO, wide, big, "display"), T.ink, "display")
    at += 62 if phone else 56
    for block in ABOUT:
        words, at = para(block, x, at, wide, small, T.soft if block is not ABOUT[-1] else T.ink, gap=1.42)
        out, at = out + words, at + (16 if phone else 13)
    if phone:
        for i in range(4):
            out += tile(T, s, i, 36, at + i * 202, 568, 186, True)
        h = at + 4 * 202 + 22
    else:
        for i in range(4):
            out += tile(T, s, i, 36 + i * 285, art + 20, 273, 198, False)
        h = art + 252
    return panel(T, w, h, ABOUT_WORDS, out, DRUM, s)


# ---- 03: the inventions -----------------------------------------------------------------------------------

FILMS = {"lead": (1200, 760), "wide": (1200, 700), "split": (840, 560), "flip": (840, 560), "half": (840, 560)}
SHOW = {"vantage": (0, 28, 1200, 700), "finotch": (0, 40, 1200, 640)}  # the part a wide card shows on a desktop
LOOK = {"vantage": (70, 20, 1040, 740), "finotch": (150, 30, 910, 650)}  # and on a phone
GOLD = ("#FFE3A3", "#E9AE45", "#B97A1E", "#F2C666")


def words_for(m):
    return " ".join(x if x[-1] in ".!?" else x + "." for x in (f'{m["name"]}: {m["line"]}', m["card"], *m["mark"], m["alt"]))


def award(T, s, m, x, y, w, phone):
    """A brass plate for what was won, with the prize on a counter. Returns (drawing, y under it)."""
    what, how, prize = m["mark"]
    h = 116 if phone else 108
    sum_, rest = prize.split(" ", 1)
    count, wide = drums(T, s, sum_, 0, 0, 34)
    out = f'<rect x="{x}" y="{n(y)}" width="{w}" height="{h}" rx="10" fill="url(#gold)" stroke="#7A4C0E" stroke-width="1.600"/><rect x="{x + 5}" y="{n(y + 5)}" width="{w - 10}" height="{h - 10}" rx="7" fill="none" stroke="#FFF1CC" stroke-opacity=".7" stroke-width="1.300"/>'
    room = w - wide - 72
    out += text(how, x + 24, y + 52, shrink(how, room, 34, "display"), "#1A1206", "display") + text(what, x + 24, y + 83, shrink(what, room, 25 if phone else 23, "strong"), "#4A2E08", "strong")
    return out + f'<g transform="translate({n(x + w - 24 - wide)} {n(y + 21)})">{count}</g>' + text(rest, x + w - 24, y + 93, 23 if phone else 21, "#4A2E08", "strong", "end"), y + h


def result(T, m, x, y, wide, size):
    """A measured result, on an orange rule. Returns (drawing, y under it)."""
    a, b = (words.replace("'", "’") for words in m["mark"])
    out = f'<rect x="{x}" y="{n(y)}" width="4" height="{n(size * 2.35)}" rx="2" fill="{ORANGE}"/>'
    return out + text(a, x + 20, y + size * .86, shrink(a, wide - 22, size, "strong"), T.ink, "strong") + text(b, x + 20, y + size * 2.1, shrink(b, wide - 22, size * .94), T.soft), y + size * 2.6


def story(T, s, m, x, y, wide, big, size, small, tag=True):
    """The words of a card, one block under the other. Returns (drawing, y of the last line)."""
    out = ""
    if tag:
        out = lamp(s, x + 9, y - small * .34, ORANGE, 5.5) + label(m["tag"], x + 28, y, small * .92, T.soft)
        y += big * 1.02
    out += text(m["name"], x - big * .035, y, shrink(m["name"], wide, big, "display"), T.ink, "display")
    if measure(m["line"], size, "strong") < wide * 1.2:  # nearly fits on one line, so make it fit
        size = shrink(m["line"], wide, size, "strong")
    more, y = para(m["line"], x, y + big * .26 + size, wide, size, T.hot, "strong", 1.24)
    return out + more, y


def wide_card(T, m, phone=False):
    s, shape = Story(14, 88), m["shape"]
    size = FILMS[shape]
    gold = blend("gold", GOLD, 1, 1)
    if phone:
        w, art, x, wide = 640, 446, 38, 564
        head, y = story(T, s, m, x, art + 56, wide, 100, 35, 26)
        body, y = para(m["card"], x, y + 6, wide, 28, T.soft)
        body = head + body
        if shape == "lead":
            more, y = award(T, s, m, x, y - 6, wide, True)
            body, y = body + more, y + 24
        elif m["mark"]:
            more, y = result(T, m, x, y - 6, wide, 27)
            body, y = body + more, y + 14
        more, y = chips(T, m["stack"], x, y - 4 if m["mark"] else y - 12, wide, 25)
        out = film(T, m["id"], (0, 0, w, art), size, LOOK.get(m["id"])) + f'<rect y="{art - 2}" width="{w}" height="3" fill="{ORANGE}"/>' + body + more
        return panel(T, w, y + 40, words_for(m), out, DRUM + gold, s)
    if shape in ("split", "flip"):  # words on one side, the machine on the other
        w, h, wide, flip = 1200, 540, 452, shape == "flip"
        x = 694 if flip else 56
        head, y = story(T, s, m, x, 86, wide, 98, 29, 20)
        body, y = para(m["card"], x, y + 4, wide, 22.5, T.soft)
        out = film(T, m["id"], (0 if flip else 546, 0, w - 546, h), size) + f'<rect x="{653 if flip else 545}" width="3" height="{h}" fill="{ORANGE}"/>' + head + body
        if m["mark"]:
            more, y = result(T, m, x, y - 6, wide, 21.5)
            out, y = out + more, y + 10
        more, y = chips(T, m["stack"], x, y - 2, wide, 18.5)
        if y > h - 26:
            raise ValueError(f"{m['name']}: the words need {y:.0f} of {h}")
        return panel(T, w, h, words_for(m), out + more, DRUM, s)
    a, b, c, d = SHOW[m["id"]]
    w, art, lead = 1200, round(d * INSIDE / c), shape == "lead"
    head, left = story(T, s, m, 54, art + 66, 500, 128 if lead else 112, 32, 20)
    x, wide = 610, 536
    body, y = para(m["card"], x, art + 68, wide, 23.5, T.soft)
    if lead:
        more, y = award(T, s, m, x, y - 4, wide, False)
        body, y = body + more, y + 24
    more, y = chips(T, m["stack"], x, y - (0 if lead else 8), wide, 19)
    h = max(y, left - 20) + 44
    out = film(T, m["id"], (EDGE, EDGE, INSIDE, art - EDGE), size, (a, b, c, d)) + f'<rect y="{art - 1}" width="{w}" height="3" fill="{ORANGE}"/>' + head + body + more
    return panel(T, w, h, words_for(m), out, DRUM + gold, s)


def half_words(T, s, m, art):
    """What a half card says, under a picture that is `art` high. Returns (drawing, y of its end)."""
    x, wide = 36, 528
    out, y = story(T, s, m, x, art + 52, wide, 80, 31, 24)
    body, y = para(m["card"], x, y + 4, wide, 26 if len(m["card"]) < 150 else 24.5, T.soft, gap=1.38)
    out, y = out + body, y - 14
    if m["mark"]:
        more, y = result(T, m, x, y + 8, wide, 25)
        out += more
    if m["stack"]:
        more, y = chips(T, m["stack"], x, y + 14, wide, 22.5)
        out += more
    return out, y


def half_card(T, m):
    """Two of these stand side by side on a desktop, and one under the other on a phone. Both are as tall as the longer one."""
    halves = [k for k in MISSIONS if k["shape"] == "half"]
    pair = halves[halves.index(m) // 2 * 2:][:2]
    s, w, h = Story(14, 88), 600, round(max(half_words(T, Story(14), k, 392)[1] for k in pair) + 36)
    art = min(392 + h - 36 - half_words(T, Story(14), m, 392)[1], 520)
    out = film(T, m["id"], (0, 0, w, art), FILMS["half"]) + f'<rect y="{n(art - 2)}" width="{w}" height="3" fill="{ORANGE}"/>' + half_words(T, s, m, art)[0]
    return panel(T, w, h, words_for(m), out, "", s, size=418)


# ---- 04: the vault, and the archive ------------------------------------------------------------------------

VAULT = ("The Secure Vault", "Behind this door: blockchain, privacy and decentralized systems.")
VAULT_ALT = " A round vault door turns its rings until the marks line up, draws back its bolts and swings open."


def vault(T, phone=False):
    title, line = VAULT
    a = .9 if T.dark else .8
    if phone:
        w, art, x = 640, 430, 38
        words, y = para(line, x, art + 128, 564, 28, T.soft)
        out = film(T, "vault", (0, 0, w, art), (1200, 640), (330, 0, 870, 585)) + f'<rect y="{art - 2}" width="{w}" height="3" fill="{ORANGE}"/>' + text(title, x - 3, art + 82, shrink(title, 564, 66, "display"), T.ink, "display") + words
        return panel(T, w, y + 4, f"{title}. {line}{VAULT_ALT}", out)
    w, h, x = 1200, 560, 60
    out = film(T, "vault", (0, 0, w, h), (1200, 640), (0, 40, 1200, 560)) + f'<rect width="{w}" height="{h}" fill="url(#left)"/>'
    out += text("The Secure", x - 4, 250, 82, T.ink, "display") + text("Vault", x - 4, 332, 82, T.ink, "display") + para(line, x, 384, 350, 24, T.ink)[0]
    return panel(T, w, h, f"{title}. {line}{VAULT_ALT}", out, shade("left", ((0, a), (.30, a * .8), (.52, 0), (1, 0)), color=T.back))


ARCHIVE = ("Open the engineering archive", "The problem, how it was built, what came of it, the team and the links. For every project.")


def archive(T, phone=False):
    """The drawer. It is the summary of the section that opens under it."""
    s, (title, line) = Story(6, 0), ARCHIVE
    pull = s.at({(0, 100): "transform:none", 50: "transform:translateY(7px)"}, dur=3)
    handle = lambda x, y, k=1: f'<g transform="translate({x} {y}) scale({k})"><circle r="34" fill="url(#mt)" stroke="{T.shine}" stroke-opacity=".6" stroke-width="1.500"/><circle r="26" fill="#0E1013" stroke="{ORANGE}" stroke-width="2.500"/><path d="M-11 -6L0 6 11 -6" fill="none" stroke="{WHITE}" stroke-width="4.500" stroke-linecap="round" stroke-linejoin="round"{pull}/></g>'
    if phone:
        w, art, x = 640, 372, 38
        words, y = para(line, x, art + 172, 470, 26.5, T.soft)
        name, _ = para(title, x - 2, art + 74, 470, 48, T.ink, "display", 1.08)
        out = film(T, "archive", (0, 0, w, art), (1200, 540), (250, 0, 900, 523)) + name + words + handle(566, art + 90)
    else:
        w, art, x, y = 1200, 470, 56, 604
        out = film(T, "archive", (0, 0, w, art), (1200, 540), (0, 36, 1200, 470)) + text(title, x - 2, art + 68, 50, T.ink, "display") + text(line, x, art + 106, 23, T.soft) + handle(1116, art + 72)
    out += f'<rect y="{art - 2}" width="{w}" height="3" fill="{ORANGE}"/>'
    return panel(T, w, y + (0 if phone else 6), f"{title}. {line} A steel cabinet with a drawer for each project. One slides open and its cards tip forward.", out, "", s)


# ---- 05: diagnostics ----------------------------------------------------------------------------------------

CONTROL = "Five tests, answered by the code itself. Decide what you think first, then throw the switch."


def control(T, phone=False):
    alt = "Five tests on one console. " + CONTROL + " A probe moves along five gauges. At each one a switch goes up, the needle swings, an amber lamp lights and then a green one."
    if phone:
        w, art = 640, 336
        words, y = para(CONTROL, 38, art + 56, 564, 28, T.ink)
        return panel(T, w, y + 2, alt, film(T, "console", (0, 0, w, art), (1200, 480), (270, 0, 660, 347)) + f'<rect y="{art - 2}" width="{w}" height="3" fill="{ORANGE}"/>' + words)
    w, h = 1200, 566
    return panel(T, w, h, alt, film(T, "console", (0, 0, w, 480), (1200, 480)) + f'<rect y="478" width="{w}" height="3" fill="{ORANGE}"/>' + text(CONTROL, 56, 531, 25, T.ink))


# Each drawing below is 600 by 330 and tells its answer once per loop. Amber runs, green passes, orange stops.

def box(T, x, y, w, h, words, color=None, more=""):
    lines = words.split("|")
    out = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="9" fill="{T.plate}" stroke="{color or T.line}" stroke-width="2.200"{more}/>'
    return out + "".join(text(line, x + w / 2, y + h / 2 + 9 + (i - (len(lines) - 1) / 2) * 30, 25, T.ink, "strong", "middle") for i, line in enumerate(lines))


def wire(T, d, color=None, dash=""):
    return f'<path d="{d}" fill="none" stroke="{color or T.line}" stroke-width="3" stroke-linejoin="round"{f" stroke-dasharray={chr(34)}{dash}{chr(34)}" if dash else ""}/>'


def tick(T, x, y, s, a):
    return (f'<circle cx="{x}" cy="{y}" r="15" fill="#101215" stroke="{T.soft}" stroke-width="2"/><g{s.show(a, a + 3, .0)}><circle cx="{x}" cy="{y}" r="15" fill="{GREEN}"/>'
            f'<path d="M{x - 6.500} {y}l4.500 5 8.500-10" fill="none" stroke="#0A1F16" stroke-width="3.400" stroke-linecap="round" stroke-linejoin="round"/></g>')


def stop(T, x, y, s, a):
    return f'<g transform="translate({x} {y})"><g{s.pop(a, a + 6)}><circle r="18" fill="{ORANGE}" stroke="{T.ground}" stroke-width="3"/><path d="M-9 0H9" stroke="#1A0700" stroke-width="5" stroke-linecap="round"/></g></g>'


def bolt(T, x, y, s, a, b, way=1):
    """A steel bolt that slides across between a and b percent."""
    slide = s.at({(0, a): f"transform:translateX({-46 * way}px)", (b, 94): "transform:none", 100: f"transform:translateX({-46 * way}px)"})
    return f'<g{slide}><rect x="{x}" y="{y}" width="60" height="22" rx="5" fill="url(#mt)" stroke="{T.soft}" stroke-width="1.500"/></g>'


def ask_vantage(T, s):
    a, b, c, up = "M150 65H215", "M385 65H440", "M520 100V160H300V220", "M250 220V100"
    return (wire(T, a) + wire(T, b) + wire(T, c) + wire(T, "M385 255H440") + wire(T, up, ORANGE, "7 8") + s.run(a, AMBER, 6, 16) + s.run(b, AMBER, 18, 28) + s.run(c, AMBER, 32, 48) + s.run("M385 255H440", AMBER, 52, 62)
            + box(T, 0, 30, 150, 70, "Holdings") + box(T, 215, 30, 170, 70, "Arithmetic", ORANGE) + box(T, 440, 30, 160, 70, "Score", ORANGE) + box(T, 215, 220, 170, 70, "Gemini") + box(T, 440, 220, 160, 70, "Words") + stop(T, 250, 160, s, 66)
            + text("reads the result", 418, 192, 24, T.soft, "text", "middle") + tick(T, 600, 30, s, 30))


def ask_levee(T, s):
    rows = ("Storm alert is high enough", "Landfall is in the region", "It falls in the time window", "Confidence is high enough", "The briefing is up to date")
    out = "".join(tick(T, 18, 34 + i * 62, s, 6 + i * 10) + text(row, 48, 43 + i * 62, 25, T.ink) for i, row in enumerate(rows))
    out += wire(T, "M392 34V282M392 96H430") + s.run("M392 282V96H430", AMBER, 56, 66)
    out += box(T, 430, 52, 170, 88, "Payment") + f'<g{s.show(66, 72)}>{box(T, 430, 52, 170, 88, "Payment", GREEN)}</g>'
    return out + wire(T, "M515 214V140", ORANGE, "7 8") + box(T, 430, 214, 170, 88, "AI says|Approved!", ORANGE) + stop(T, 515, 177, s, 76)


def ask_dusk(T, s):
    out = f'<rect x="0" y="8" width="250" height="314" rx="12" fill="{T.plate}" stroke="{T.line}" stroke-width="2.200"/><rect x="340" y="8" width="260" height="314" rx="12" fill="{T.plate}" stroke="{ORANGE}" stroke-width="2.200"/>'
    out += text("Private database", 125, 48, 25, T.soft, "strong", "middle") + text("On the chain", 470, 48, 25, T.hot, "strong", "middle")
    for i, (word, wide) in enumerate((("Memory", 150), ("Steady hands", 176), ("Speech", 128))):
        y = 96 + i * 76
        grow = s.at({(0, 100): "transform:scaleX(1)", (30 + i * 8): "transform:scaleX(.72)", (60 + i * 6): "transform:scaleX(.9)"})
        out += text(word, 24, y, 25, T.ink) + f'<rect x="24" y="{y + 14}" width="202" height="10" rx="5" fill="#101215"/><g transform="translate(24 {y + 14})"><rect width="{wide}" height="10" rx="5" fill="{AMBER}"{grow}/></g>'
    for i, word in enumerate(("Employee ID", "Fingerprint", "A counter", "Fit for duty: yes")):
        out += f'<g{s.show(34 + i * 9, 40 + i * 9, .25)}>{text(word, 392, 105 + i * 60, 25, T.ink)}</g>' + f'<circle cx="368" cy="{96 + i * 60}" r="7" fill="{GREEN if i == 3 else T.soft}"/>'
    return out + wire(T, "M250 165H340") + s.run("M250 165H340", AMBER, 14, 32) + bolt(T, 265, 154, s, 6, 14) + f'<circle cx="295" cy="165" r="24" fill="#101215" stroke="{T.soft}" stroke-width="3"/><path d="M286 165v-5a9 9 0 0 1 18 0v5M284 165h22v13h-22z" fill="none" stroke="{WHITE}" stroke-width="2.600" stroke-linejoin="round"/>'


def ask_kavrix(T, s):
    face = ("..2222..", ".223322.", "23344432", "23434342", "24455442", ".345543.", ".234432.", "33222233")
    tones = {"2": "#2E343B", "3": "#59616B", "4": "#8B929B", "5": "#C4C9CF"}
    out = f'<rect x="0" y="16" width="224" height="224" rx="12" fill="#101215" stroke="{T.soft}" stroke-width="2.200"/>'
    for y, row in enumerate(face):
        out += "".join(f'<rect x="{16 + x * 24}" y="{32 + y * 24}" width="24.500" height="24.500" fill="{tones[c]}"/>' for x, c in enumerate(row) if c != ".")
    out += wire(T, "M224 92H400") + s.run("M224 92H330", AMBER, 6, 22) + s.run("M224 92H330", AMBER, 62, 78) + box(T, 400, 40, 200, 104, "Verification|server") + stop(T, 345, 92, s, 24)
    out += f'<circle cx="582" cy="58" r="6" fill="{ORANGE}"{s.at({(0, 100): "opacity:1", 50: "opacity:.2"}, dur=2)}/>'
    out += text("Face stays blurred", 112, 280, 25, T.ink, "strong", "middle")
    held = lambda y, a: f'<circle cx="290" cy="{y}" r="15" fill="#101215" stroke="{T.soft}" stroke-width="2"/><g{s.show(a, a + 3)}><circle cx="290" cy="{y}" r="8" fill="{AMBER}"/></g>'
    return out + held(190, 34) + text("Status: unknown", 320, 199, 25, T.ink, "strong") + held(240, 50) + text("Tries again later", 320, 249, 25, T.ink, "strong")


def ask_finotch(T, s):
    out = f'<rect x="20" y="16" width="290" height="226" rx="14" fill="{T.plate}" stroke="{T.soft}" stroke-width="2.500"/><path d="M118 17h94v10q0 10 -10 10h-74q-10 0 -10 -10z" fill="#050607"/><path d="M0 258H330L314 276H16z" fill="url(#mt)" stroke="{T.soft}" stroke-width="2" stroke-linejoin="round"/>'
    for i, word in enumerate(("Music", "Calendar", "Tasks", "Scripts")):
        out += tick(T, 74, 74 + i * 44, s, 6 + i * 8) + text(word, 106, 83 + i * 44, 25, T.ink, "strong")
    for i, word in enumerate(("Lyrics", "Cover art", "Licence check")):
        y = 52 + i * 82
        d = f"M310 {y}H392"
        out += wire(T, d) + s.run(d, AMBER, 42 + i * 12, 54 + i * 12) + box(T, 392, y - 32, 208, 64, word)
    return out + text("Stays on the Mac", 165, 314, 25, T.ink, "strong", "middle") + text("Goes online", 496, 314, 25, T.soft, "strong", "middle")


ASKS = (
    ("vantage", "Vantage", "Can an AI change your investment score?", "No. The score is arithmetic.",
     "A function adds up the score from your holdings. Gemini gets the finished numbers and puts them into words. Its instructions forbid it to work out a new figure or make a forecast.", ask_vantage),
    ("levee", "LEVee", "Can an AI agent release money without authorization?", "No. Five plain rules decide.",
     "All five must pass, and no AI takes part. Donors then get 60 minutes to skip. In the tests an AI answers \"Approved!\" to a pledge that's too large, and the limit of $1,000 for each storm still holds.", ask_levee),
    ("dusk", "Dusk", "Can you verify readiness without exposing private scores?", "Yes. The scores stay behind.",
     "Memory, steady hands and speech stay in Dusk's private database. The chain keeps an ID, a fingerprint of the result, a counter and one yes or no. Comparing fingerprints shows whether a result was changed.", ask_dusk),
    ("kavrix", "Kavrix", "What happens when the verification service fails?", "It assumes nothing.",
     "The face stays blurred, the person's status reads unknown, and Kavrix tries again later. Silence from a server never counts as a yes.", ask_kavrix),
    ("finotch", "Finotch", "Where does personal productivity data go?", "It stays on your Mac.",
     "Your music, calendar, tasks and scripts aren't uploaded. Finotch goes online for lyrics, cover art and the licence check, which sends an anonymous ID and the Mac's name. No analytics, no tracking.", ask_finotch),
)


def quotes(s):
    """Straight quotation marks become curly ones."""
    parts = s.split('"')
    return "".join(p + ("" if i == len(parts) - 1 else "“" if i % 2 == 0 else "”") for i, p in enumerate(parts))


def question(T, i, phone=False):
    """A module of the console: a gauge with the test's number, the question, and a switch that invites a push."""
    _, name, ask, *_ = ASKS[i]
    s, (w, x) = Story(7, 0), (640, 128) if phone else (1200, 146)
    size = 33 if phone else shrink(ask, w - x - 150, 34, "strong")
    words, y = para(ask, x, 100 if phone else 95, w - x - (110 if phone else 140), size, T.ink, "strong", 1.24)
    h = max(round(y - size * 1.24 + 44), 138)
    cx, cy, r = x - 58 if phone else 82, h / 2, 37
    needle = s.at({(0, 100): "transform:rotate(-58deg)", 30: "transform:rotate(34deg)", 38: "transform:rotate(26deg)", 62: "transform:rotate(38deg)", 74: "transform:rotate(-50deg)"}, delay=-i * 1.3)
    marks = "".join(f'<path d="M0 {-r + 5}v7" transform="rotate({a})" stroke="{ORANGE if a > 60 else WHITE}" stroke-width="2.400" opacity=".9"/>' for a in range(-120, 121, 30))
    out = (f'<g transform="translate({n(cx)} {n(cy)})"><circle r="{r + 6}" fill="url(#mt)" stroke="{T.soft}" stroke-width="1"/><circle r="{r}" fill="#0C0E10"/>{marks}<g transform="rotate(-58)"><g transform="rotate(58)"><g{needle}><path d="M-1.800 8L0 -26 1.800 8z" fill="{ORANGE}"/></g></g></g><circle r="4.500" fill="#C9CED4"/>'
           + text(str(i + 1), 0, r - 7, 17, WHITE, "strong", "middle") + "</g>")
    out += label(f"Test 0{i + 1}  {name}", x, 52 if phone else 51, 23 if phone else 20, T.hot) + words
    flip = s.at({(0, 55): "transform:none", (70, 90): "transform:translateY(20px)", 100: "transform:none"}, delay=-i)
    sx = w - 74 if phone else w - 92
    out += (f'<g transform="translate({sx} {n(cy)})"><rect x="-21" y="-36" width="42" height="72" rx="21" fill="#0C0E10" stroke="{T.soft}" stroke-width="2"/><path d="M-7 22l7 7 7-7" fill="none" stroke="{ORANGE}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<g{flip}><circle cy="-15" r="16" fill="url(#mt)" stroke="{T.shine}" stroke-width="1.500"/><circle cy="-15" r="6" fill="{ORANGE}"/></g></g>')
    return panel(T, w, h, f"Test {i + 1}, {name}. {ask}", out, "", s, screws=False)


def answer(T, i, phone=False):
    _, name, ask, short, long, draw = ASKS[i]
    s = Story(12)
    art = draw(T, s)
    if phone:
        w, x = 640, 40
        head, y = para(short, x, 88, 560, 47, T.ink, "display", 1.14)
        words, y = para(quotes(long), x, y + 6, 560, 27.5, T.soft)
        h = y + 356
        out = head + words + f'<g transform="translate(40 {y + 4:.0f}) scale(.933)">{art}</g>'
    else:
        w, h, x = 1200, 440, 54
        head, y = para(short, x, 112, 450, 47, T.ink, "display", 1.14)
        words, y = para(quotes(long), x, y + 6, 446, 23.5, T.soft)
        out = head + words + f'<g transform="translate(552 55)">{art}</g>'
    return panel(T, w, h, f"{short} {long}", out, "", s)


# ---- the final assembly -----------------------------------------------------------------------------------------

TALK = (("System", "Assembly complete."), ("Engineer", "What's next?"), ("System", "Awaiting the next challenge."), ("Engineer", "Let's build it together."))
CARD = "Harihara Srinivas T. AI Systems Engineer, Full-Stack Developer. “Have an interesting problem? Let's build something together.”"


def closing(T, phone=False):
    """The film runs twice while the two of them talk."""
    s = Story(24, 74)
    said = " ".join(f"{who}: {words}" for who, words in TALK)
    title = f"Back in the workshop, the core is finished. Two arms inspect it, its iris opens, and a small machine prints a metal card. It says: {CARD} {said}"
    if phone:
        w, art, x, wide, y, step = 640, 800, 40, 560, 862, 100
        out = film(T, "closing-tall", (0, 0, w, art), (720, 1000), (0, 60, 720, 900))
        spots = [(x, y + i * step) for i in range(4)]
        big, small, h = 36, 23, y + 4 * step - 18
    else:
        w, art, h = 1200, 706, 930
        out = film(T, "closing", (0, 0, w, art), (1200, 720), (0, 7, 1200, 706))
        spots = [(58, 766), (58, 850), (620, 766), (620, 850)]
        big, small = 30, 19
        out += f'<path d="M580 742V896" stroke="{T.line}" stroke-width="2"/>'
    out += f'<rect y="{art - 2}" width="{w}" height="3" fill="{ORANGE}"/>'
    for i, ((who, words), (x, y)) in enumerate(zip(TALK, spots)):
        a, us = 8 + i * 20, i % 2
        out += f'<g{s.show(a, a + 4, .34)}>' + lamp(s, x + 9, y - small * .34, ORANGE if us else AMBER, 5.5, order=i) + label(who, x + 28, y, small, T.hot if us else T.soft) + text(words.replace("'", "’"), x, y + big * 1.22, big, T.ink, "strong") + "</g>"
    return panel(T, w, h, title, out, "", s)
