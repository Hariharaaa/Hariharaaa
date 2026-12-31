"""Everything that is drawn flat inside a render: the badges on the suit, the screens in the control room, the pass, and what Finotch shows.

Drawn here, photographed once with Chrome, kept in blender/textures/. Run: python3 scripts/draw_textures.py [name ...]
"""
import math
import os
import subprocess
import sys
import tempfile
from pathlib import Path

from svgkit import GLYPHS, _outline, measure, n, svg, text

WHITE, TITAN, CYAN, ORANGE, BLUE = "#F2F5FA", "#A5B1C2", "#45D9FF", "#FF713D", "#367AFF"

OUT = Path(__file__).parent.parent / "blender/textures"
CHROME = os.environ.get("CHROME", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")


def around(words, r, size, fill, middle, inside=False, style="strong", track=6):
    """Lettering on a circle. `middle` is the angle its centre sits at, in degrees, 0 at the top."""
    face, k, out = GLYPHS[style], size / 1000, ""
    way = -1 if inside else 1
    a = math.radians(middle) - way * measure(words, size, style, track) / r / 2
    for c in words:
        advance, d = face["glyphs"][c]
        a += way * advance * k / 2 / r
        x, y = r * math.sin(a), -r * math.cos(a)
        out += f'<path fill="{fill}" transform="translate({n(x)} {n(y)}) rotate({math.degrees(a) + (180 if inside else 0):.2f})" d="{_outline(d, k, -advance * k / 2, size * .36)}"/>'
        a += way * (advance * k / 2 + track) / r
    return out


def patch():
    """A telescope dish on the horizon of a planet, with one orange path leaving it."""
    stars = "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#F2F5FA"/>' for x, y, r in ((-150, -90, 5), (-86, -168, 7), (40, -190, 4), (128, -128, 6), (176, -40, 4), (-190, 10, 4), (-20, -120, 3), (80, -60, 3)))
    thread = '<g fill="none" stroke="#151B26" stroke-width="1.2" opacity=".35">' + "".join(f'<circle r="{r}" stroke-dasharray="7 4"/>' for r in (352, 349, 346)) + "</g>"
    return svg(800, 800, "Mission patch", f'''<g transform="translate(400 400)"><circle r="384" fill="#FF713D"/><circle r="372" fill="#F2F5FA"/>{thread}<circle r="262" fill="#080E19"/><circle r="262" fill="none" stroke="#FF713D" stroke-width="8"/>
<clipPath id="c"><circle r="256"/></clipPath><g clip-path="url(#c)">{stars}<circle cy="330" r="300" fill="#367AFF"/><circle cy="338" r="300" fill="#0E2A66"/><g fill="none" stroke="#45D9FF" stroke-width="3" opacity=".5"><ellipse cy="338" rx="150" ry="300"/><ellipse cy="338" rx="40" ry="300"/><path d="M-260 190Q0 130 260 190"/></g>
<path d="M-250 60C-120 -150 120 -190 250 -110" fill="none" stroke="#FF713D" stroke-width="12" stroke-linecap="round"/><path d="M0 -34l24 50h-48z M-52 40a52 52 0 0 0 104 0z" fill="#F2F5FA" transform="rotate(24)"/></g>
{around("DIGITAL OBSERVATORY", 317, 74, "#080E19", 0)}{around("HARIHARA", 317, 62, "#FF713D", 180, True, track=14)}</g>''')


def name():
    return svg(1100, 300, "Name tag", f'<rect x="6" y="6" width="1088" height="288" rx="34" fill="#151B26" stroke="#FF713D" stroke-width="12"/>{text("HARIHARA", 550, 205, 186, "#F2F5FA", "strong", "middle", 10)}')


# ---- Finotch: the screen of a MacBook, frame by frame ------------------------------------------------

SCREEN, FRAMES, COLUMNS = (620, 392), 100, 10
ease = lambda a, b, t: (lambda x: x * x * (3 - 2 * x))(min(max((t - a) / (b - a), 0), 1))
LYRICS = ("Low orbit, city lights below", "We are only passing through", "Tell the morning that we know", "Every window has a view")  # written for this picture


def notch_open(t):
    """How far the notch has opened: open at the start of the loop, shut before the lid comes down, open again at the end."""
    return max(1 - ease(.50, .56, t), ease(.88, .95, t))


def finotch(i):
    t = i / FRAMES
    k, (w, h) = notch_open(t), SCREEN
    hills = "".join(f'<path d="M0 {n(h)}V{n(286 + j * 22)}' + "".join(f"L{x} {n(286 + j * 22 + 16 * math.sin(x / 70 + j * 1.9) + 9 * math.sin(x / 31 + j))}" for x in range(0, w + 20, 20)) + f'V{h}z" fill="{c}"/>' for j, c in enumerate(("#1B3E86", "#142C63", "#0C1C42", "#070F26")))
    out = f'<rect width="{w}" height="{h}" fill="url(#sky)"/><circle cx="455" cy="250" r="92" fill="#FF713D" opacity=".20"/><circle cx="455" cy="250" r="58" fill="#FFB27A"/>{hills}'
    out += f'<rect width="{w}" height="17" fill="#000" opacity=".28"/>' + text("Finder   File   Edit   View", 14, 12.4, 9.5, WHITE) + text("9:41", w - 14, 12.4, 9.5, WHITE, anchor="end")
    wide, high, r = 92 + (452 - 92) * k, 17 + (190 - 17) * k, 7 + 15 * k
    x0 = w / 2 - wide / 2
    out += f'<path d="M{n(x0 - 6)} 0h{n(wide + 12)}c-4 0-6 2-6 6V{n(high - r)}a{n(r)} {n(r)} 0 0 1-{n(r)} {n(r)}H{n(x0 + r)}a{n(r)} {n(r)} 0 0 1-{n(r)}-{n(r)}V6c0-4-2-6-6-6z" fill="#000"/>'
    show = ease(.75, 1, k)
    if show:
        a = x0 + 18
        beat = lambda j: 5 + 15 * abs(math.sin(math.tau * (t * 6 + j * .137)) * math.sin(math.tau * (t * 4 + j * .31)))
        p = f'<rect x="{n(a)}" y="26" width="46" height="46" rx="8" fill="url(#cover)"/><circle cx="{n(a + 23)}" cy="54" r="17" fill="#0A1430" opacity=".55"/><path d="M{n(a + 6)} 50q17-20 34 0" stroke="{WHITE}" stroke-width="2" fill="none"/>'
        p += text("Low Orbit", a + 56, 42, 12.5, WHITE, "strong") + text("Night Shift", a + 56, 57, 9.6, TITAN)
        p += "".join(f'<rect x="{n(a + 57 + j * 5)}" y="{n(70 - beat(j))}" width="2.8" height="{n(beat(j))}" rx="1.4" fill="{CYAN}" transform="translate(68 0)"/>' for j in range(9))
        line = int(t * 8) % len(LYRICS)
        for j in range(3):
            p += text(LYRICS[(line + j) % len(LYRICS)], a, 94 + j * 15.5, 10.6 if j == 0 else 9.6, WHITE if j == 0 else "#5E6878", "strong" if j == 0 else "text")
        p += f'<rect x="{n(a)}" y="138" width="174" height="3" rx="1.5" fill="#2A3240"/><rect x="{n(a)}" y="138" width="{n(174 * ((t * .5 + .3) % 1))}" height="3" rx="1.5" fill="{WHITE}"/>'
        c = x0 + 214
        p += f'<path d="M{n(c - 10)} 28V142M{n(c + 116)} 28V142" stroke="#222A37" stroke-width="1"/>' + text("Calendar", c, 37, 10, TITAN)
        for d in range(28):
            cx, cy = c + 5 + d % 7 * 15.6, 52 + d // 7 * 15.5
            today = d == 16
            p += (f'<circle cx="{n(cx)}" cy="{n(cy)}" r="7" fill="{ORANGE}"/>' if today else "") + text(str(d + 1), cx, cy + 3, 8, WHITE if today or d in (9, 18) else "#8590A2", anchor="middle")
        p += f'<rect x="{n(c - 1)}" y="112" width="106" height="28" rx="5" fill="#141B27"/><rect x="{n(c - 1)}" y="112" width="3" height="28" rx="1.5" fill="{CYAN}"/>' + text("Design review", c + 9, 124, 9, WHITE, "strong") + text("10:30", c + 9, 135, 8.2, TITAN)
        f, left = x0 + 392, 1 - (t * .5 + .15) % 1
        circle = 2 * math.pi * 26
        mins = int(25 * left)
        p += f'<circle cx="{n(f)}" cy="62" r="26" fill="none" stroke="#222A37" stroke-width="5"/><circle cx="{n(f)}" cy="62" r="26" fill="none" stroke="{ORANGE}" stroke-width="5" stroke-linecap="round" stroke-dasharray="{n(circle * left)} {n(circle)}" transform="rotate(-90 {n(f)} 62)"/>' + text(f"{mins:02d}:{int(1500 * left) % 60:02d}", f, 66, 12, WHITE, "strong", "middle")
        for j, (task, done) in enumerate((("Ship guide", True), ("Reply", t > .22), ("Walk", False))):
            y = 106 + j * 14
            p += f'<circle cx="{n(f - 34)}" cy="{y}" r="4.4" fill="{CYAN if done else "none"}" stroke="{CYAN if done else "#5E6878"}" stroke-width="1.2"/>' + text(task, f - 25, y + 3.2, 9, "#6E7889" if done else WHITE)
        p += f'<rect x="{n(a)}" y="152" width="{n(wide - 36)}" height="27" rx="7" fill="none" stroke="#2A3444" stroke-dasharray="4 3"/>' + text("Shelf", a + 10, 169, 9.5, TITAN)
        for j, name in enumerate(("notes.pdf", "poster.png", "demo.mov")):
            land = ease(.06 + j * .07, .12 + j * .07, t) if t < .5 else 1
            x = a + 52 + j * 88
            p += f'<g opacity="{land:.2f}" transform="translate(0 {n(10 * (1 - land))})"><rect x="{n(x)}" y="156" width="80" height="19" rx="5" fill="#1B2433"/><path d="M{n(x + 7)} 160h6l3 3v8h-9z" fill="{BLUE}"/>' + text(name, x + 21, 169, 8.8, WHITE) + "</g>"
        out += f'<g opacity="{show:.2f}">{p}</g>'
    x, y = i % COLUMNS * w, i // COLUMNS * h
    return f'<g transform="translate({x} {y})" clip-path="url(#one)">{out}</g>'


def sheet():
    """Every frame of the screen on one sheet. Blender slides along it."""
    w, h = SCREEN[0] * COLUMNS, SCREEN[1] * FRAMES // COLUMNS
    return svg(w, h, "Finotch", f'<defs><clipPath id="one"><rect width="{SCREEN[0]}" height="{SCREEN[1]}"/></clipPath><linearGradient id="sky" x2="0" y2="1"><stop stop-color="#0B1B4A"/><stop offset=".55" stop-color="#3B5FB8"/><stop offset=".8" stop-color="#FF9A6A"/></linearGradient><linearGradient id="cover" x1="0" y1="0" x2="1" y2="1"><stop stop-color="{ORANGE}"/><stop offset="1" stop-color="{BLUE}"/></linearGradient></defs>' + "".join(finotch(i) for i in range(FRAMES)))


# ---- Dusk: the pass, and what stays behind ------------------------------------------------------------

def dusk_pass():
    """What the blockchain holds: an ID, a fingerprint of the result and one yes or no. No scores."""
    rows = "".join(text(a, 70, 330 + i * 78, 30, TITAN) + text(b, 930, 330 + i * 78, 34, WHITE, "strong", "end") + f'<path d="M70 {352 + i * 78}H930" stroke="{CYAN}" opacity=".25" stroke-width="2"/>' for i, (a, b) in enumerate((("Employee", "ID only"), ("Result", "SHA-256 fingerprint"), ("Scores", "not included"))))
    tick = f'<circle cx="840" cy="150" r="62" fill="none" stroke="{CYAN}" stroke-width="9"/><path d="M810 152l22 24 42-50" fill="none" stroke="{CYAN}" stroke-width="12" stroke-linecap="round" stroke-linejoin="round"/>'
    bars = "".join(f'<rect x="{70 + i * 17}" y="560" width="{(4, 9, 6, 11, 5)[i % 5]}" height="54" fill="{CYAN}" opacity=".75"/>' for i in range(50))
    return svg(1000, 660, "Pass", f'<rect x="12" y="12" width="976" height="636" rx="34" fill="none" stroke="{CYAN}" stroke-width="4" opacity=".8"/>' + text("Readiness pass", 70, 118, 46, TITAN) + text("Fit for duty", 68, 200, 82, WHITE, "display") + rows + tick + bars)


def record(kind):
    """A page from a patient's file, too small to read. Abstract on purpose."""
    pulse = "M60 300h110l22-60 34 130 30-170 34 150 22-50h130" if kind == 0 else "M60 330q60-140 120-40t120-60 120 40" if kind == 1 else "M80 380V300M150 380V250M220 380V280M290 380V210M360 380V240M430 380V190"
    lines = "".join(f'<rect x="60" y="{470 + i * 46}" width="{(330, 260, 300, 180)[i]}" height="14" rx="7" fill="{WHITE}" opacity=".5"/>' for i in range(4))
    return svg(500, 700, "Record", f'<rect x="10" y="10" width="480" height="680" rx="26" fill="none" stroke="{CYAN}" stroke-width="5"/><circle cx="96" cy="104" r="36" fill="none" stroke="{CYAN}" stroke-width="7"/><path d="M96 84v40M76 104h40" stroke="{CYAN}" stroke-width="8"/><rect x="160" y="82" width="200" height="16" rx="8" fill="{WHITE}" opacity=".85"/><rect x="160" y="114" width="130" height="12" rx="6" fill="{WHITE}" opacity=".45"/><path d="{pulse}" fill="none" stroke="{CYAN if kind != 2 else ORANGE}" stroke-width="{8 if kind != 2 else 26}" stroke-linejoin="round"/>{lines}')


def console(kind):
    """Screens in the control room: an orbit, a spectrum, a checklist of the five questions."""
    grid = "".join(f'<path d="M0 {y}H900M{x} 0V560" stroke="{CYAN}" stroke-width="1" opacity=".10"/>' for x, y in zip(range(0, 900, 60), range(0, 600, 40)))
    if kind == 0:
        body = "".join(f'<ellipse cx="450" cy="290" rx="{150 + 90 * i}" ry="{60 + 48 * i}" fill="none" stroke="{CYAN}" stroke-width="3" opacity="{.8 - .18 * i}" transform="rotate({-12 + i * 9} 450 290)"/>' for i in range(4)) + f'<circle cx="450" cy="290" r="66" fill="{BLUE}"/><circle cx="430" cy="270" r="66" fill="#0A1A3A" opacity=".5"/><circle cx="690" cy="196" r="13" fill="{ORANGE}"/><circle cx="222" cy="356" r="10" fill="{WHITE}"/>'
    elif kind == 1:
        body = "".join(f'<rect x="{60 + i * 26}" y="{n(500 - (60 + 300 * abs(math.sin(i * .37) * math.sin(i * .11 + 1))))}" width="16" height="{n(60 + 300 * abs(math.sin(i * .37) * math.sin(i * .11 + 1)))}" fill="{ORANGE if i == 21 else CYAN}" opacity="{.55 + .4 * (i % 3) / 2:.2f}"/>' for i in range(30)) + f'<path d="M50 500H850" stroke="{WHITE}" stroke-width="3"/>'
    else:
        body = text("What would you do?", 60, 96, 52, WHITE, "strong") + "".join(f'<circle cx="82" cy="{176 + i * 76}" r="17" fill="none" stroke="{CYAN}" stroke-width="5"/>' + text(name, 126, 189 + i * 76, 40, WHITE) for i, name in enumerate(("Vantage", "LEVee", "Dusk", "Kavrix", "Finotch")))
    return svg(900, 560, "Console", f'<rect width="900" height="560" fill="#050B16"/>{grid}{body}<rect x="4" y="4" width="892" height="552" rx="14" fill="none" stroke="{CYAN}" stroke-width="5" opacity=".7"/>')


def photograph(body, size, out):
    with tempfile.TemporaryDirectory() as folder:
        page = Path(folder) / "page.html"
        page.write_text(f"<!doctype html><style>body{{margin:0}}svg{{display:block}}</style>{body}")
        subprocess.run([CHROME, "--headless=new", "--hide-scrollbars", "--default-background-color=00000000", f"--user-data-dir={folder}/chrome", f"--window-size={size[0]},{size[1]}", f"--screenshot={out}", page.as_uri()], check=True, capture_output=True, timeout=60)


PICTURES = {"patch": (patch, (800, 800)), "name": (name, (1100, 300)), "finotch": (sheet, (SCREEN[0] * COLUMNS, SCREEN[1] * FRAMES // COLUMNS)), "pass": (dusk_pass, (1000, 660)),
            **{f"record{k}": (lambda k=k: record(k), (500, 700)) for k in range(3)}, **{f"console{k}": (lambda k=k: console(k), (900, 560)) for k in range(3)}}

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for key in sys.argv[1:] or PICTURES:
        draw, size = PICTURES[key]
        photograph(draw(), size, OUT / f"{key}.png")
