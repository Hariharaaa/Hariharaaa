"""What the MacBook in the Finotch film shows, frame by frame, on one sheet that Blender slides along.

Drawn here, photographed once with Chrome, kept in blender/workshop/textures/. Run: python3 scripts/draw_textures.py
"""
import math
import os
import subprocess
import tempfile
from pathlib import Path

from svgkit import n, svg, text

WHITE, TITAN, GREY, ORANGE, AMBER, GREEN = "#F5F5F7", "#A7ADB5", "#5E646C", "#FF5A1F", "#FFAC44", "#65D6A6"
OUT = Path(__file__).parent.parent / "blender/workshop/textures"
CHROME = os.environ.get("CHROME", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
SCREEN, FRAMES, COLUMNS = (744, 470), 120, 10  # blender/workshop/finotch.py uses the same numbers
OPEN = (.25, .31, .86, .91)  # the notch opens and closes
PAGES = (("music", .31), ("calendar", .47), ("focus", .59), ("tasks", .69), ("shelf", .78), (None, .87))
LYRICS = ("Lights come on across the hall", "Every wheel begins to turn", "Hold it steady, take it slow", "Something new is here to learn")  # written for this picture
ease = lambda a, b, t: (lambda x: x * x * (3 - 2 * x))(min(max((t - a) / (b - a), 0), 1))
line = lambda d, color, w=2, more="": f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"{more}/>'

ICONS = {"music": "M-5 5V-6L6-8V3M-5 5a2.6 2.6 0 1 1-5 0a2.6 2.6 0 1 1 5 0M6 3a2.6 2.6 0 1 1-5 0a2.6 2.6 0 1 1 5 0", "calendar": "M-8-6H8V8H-8zM-8-1H8M-4-9v4M4-9v4", "focus": "M0-8a8 8 0 1 1-.1 0M0-4V0L3 2", "tasks": "M-8-5l2 2 3-4M0-5H8M-8 4l2 2 3-4M0 4H8", "shelf": "M-8-2V7H8V-2zM-5-2V-7H5V-2"}


def music(t, w):
    beat = lambda j: 7 + 34 * abs(math.sin(math.tau * (t * 9 + j * .137)) * math.sin(math.tau * (t * 6 + j * .31)))
    out = '<rect x="26" y="50" width="84" height="84" rx="13" fill="url(#cover)"/><circle cx="68" cy="92" r="25" fill="#111317"/><circle cx="68" cy="92" r="7" fill="#FFAC44"/>' + line("M50 92a18 18 0 0 1 18-18M86 92a18 18 0 0 1-18 18", TITAN, 1.6, ' opacity=".6"')
    out += text("First Light", 126, 72, 21, WHITE, "display") + text("The Workbench", 126, 92, 13.5, TITAN)
    out += "".join(f'<rect x="{126 + j * 7.4:.1f}" y="{n(122 - beat(j) / 2)}" width="4" height="{n(beat(j))}" rx="2" fill="{ORANGE if j < 13 else GREY}"/>' for j in range(21))
    now = int((t - .31) / .045) % 4
    for j in range(4):
        out += text(LYRICS[j], 312, 68 + j * 24, 16.5 if j == now else 14.5, WHITE if j == now else GREY, "strong" if j == now else "text")
    return out + f'<rect x="26" y="152" width="{w - 52}" height="4" rx="2" fill="#2A2E34"/><rect x="26" y="152" width="{n((w - 52) * (.22 + (t - .31) * 1.4))}" height="4" rx="2" fill="{WHITE}"/>'


def calendar(t, w):
    out = text("Calendar", 28, 70, 21, WHITE, "display")
    for d in range(28):
        x, y, today = 34 + d % 7 * 27, 95 + d // 7 * 21, d == 16
        out += (f'<circle cx="{x}" cy="{y - 4.5}" r="10.5" fill="{ORANGE}"/>' if today else "") + text(str(d + 1), x, y, 12.5, WHITE if today or d in (9, 18) else TITAN, "strong" if today else "text", "middle")
    for j, (what, when, color) in enumerate((("Design review", "10:30", ORANGE), ("Lunch", "13:00", AMBER), ("Ship the guide", "16:00", TITAN))):
        k = ease(.48 + j * .012, .51 + j * .012, t)
        out += f'<g opacity="{k:.2f}" transform="translate({n(14 * (1 - k))} 0)"><rect x="252" y="{52 + j * 37}" width="{w - 280}" height="31" rx="8" fill="#1B1E23"/><rect x="252" y="{52 + j * 37}" width="4" height="31" rx="2" fill="{color}"/>' + text(what, 270, 72.5 + j * 37, 15, WHITE, "strong") + text(when, w - 42, 72.5 + j * 37, 14, TITAN, "mono", "end") + "</g>"
    return out


def focus(t, w):
    left = 1 - (t - .59) * 1.1 - .08
    c, secs = 2 * math.pi * 47, int(1500 * left)
    out = f'<circle cx="92" cy="103" r="47" fill="none" stroke="#24282E" stroke-width="10"/><circle cx="92" cy="103" r="47" fill="none" stroke="{ORANGE}" stroke-width="10" stroke-linecap="round" stroke-dasharray="{n(c * left)} {n(c)}" transform="rotate(-90 92 103)"/>'
    out += text(f"{secs // 60:02d}:{secs % 60:02d}", 92, 111, 23, WHITE, "strong", "middle") + text("Focus", 172, 84, 26, WHITE, "display") + text("One thing at a time.", 172, 108, 15.5, TITAN)
    return out + f'<rect x="172" y="124" width="86" height="28" rx="14" fill="{ORANGE}"/>' + text("Pause", 215, 143, 14, "#111317", "strong", "middle") + f'<rect x="268" y="124" width="86" height="28" rx="14" fill="#24282E"/>' + text("Skip", 311, 143, 14, WHITE, "strong", "middle")


def tasks(t, w):
    out = text("Tasks", 28, 70, 21, WHITE, "display")
    for j, (what, moment) in enumerate((("Write the release notes", 0), ("Reply to the design team", .725), ("Take a walk", 2))):
        done, y = t > moment, 98 + j * 28
        out += f'<circle cx="38" cy="{y - 5}" r="8.5" fill="{ORANGE if done else "none"}" stroke="{ORANGE if done else GREY}" stroke-width="1.8"/>' + (line(f"M34 {y - 5}l3 3 5-6", "#111317", 2) if done else "") + text(what, 58, y, 16, GREY if done else WHITE)
    return out


def shelf(t, w):
    out = text("Shelf", 28, 70, 21, WHITE, "display") + text("Drop files here, pick them up anywhere.", 96, 69, 13.5, TITAN) + f'<rect x="26" y="82" width="{w - 52}" height="76" rx="12" fill="none" stroke="#3A3F47" stroke-width="1.6" stroke-dasharray="6 5"/>'
    for j, name in enumerate(("notes.pdf", "poster.png", "demo.mov")):
        k = ease(.785 + j * .014, .81 + j * .014, t)
        x = 44 + j * 168
        out += f'<g opacity="{k:.2f}" transform="translate(0 {n(-26 * (1 - k))})"><rect x="{x}" y="94" width="152" height="52" rx="10" fill="#1B1E23"/><path d="M{x + 14} 103h15l8 8v26h-23z" fill="{(ORANGE, AMBER, TITAN)[j]}"/>' + text(name, x + 50, 125, 15, WHITE) + "</g>"
    return out


def frame(i):
    t, (w, h) = i / FRAMES, SCREEN
    k = ease(*OPEN[:2], t) - ease(*OPEN[2:], t)
    waves = "".join(f'<path d="M0 {h}V{n(250 + j * 34)}' + "".join(f"L{x} {n(250 + j * 34 + 52 * math.sin(x / 210 + j * .9) + 15 * math.sin(x / 77 + j * 1.7))}" for x in range(0, w + 24, 24)) + f'V{h}z" fill="url(#w{j % 4})"/>' for j in range(6))
    out = f'<rect width="{w}" height="{h}" fill="url(#sky)"/>{waves}<rect width="{w}" height="22" fill="#000" opacity=".32"/>' + text("Finder   File   Edit   View   Go", 16, 15.6, 12, WHITE) + text("9:41", w - 16, 15.6, 12, WHITE, anchor="end")
    wide, high, r = 116 + (576 - 116) * k, 22 + (172 - 22) * k, 9 + 19 * k
    x0 = w / 2 - wide / 2
    out += f'<path d="M{n(x0 - 8)} 0h{n(wide + 16)}c-5 0-8 3-8 8V{n(high - r)}a{n(r)} {n(r)} 0 0 1-{n(r)} {n(r)}H{n(x0 + r)}a{n(r)} {n(r)} 0 0 1-{n(r)}-{n(r)}V8c0-5-3-8-8-8z" fill="#000"/>'
    if k > .7:
        page = max(j for j, (_, a) in enumerate(PAGES) if t >= a or j == 0)
        for j, (name, a) in enumerate(PAGES[:-1]):
            here, x = j == page, wide / 2 + (j - 2) * 44
            out += f'<g opacity="{ease(.7, 1, k):.2f}" transform="translate({n(x0 + x)} 24) scale(.82)">' + (f'<rect x="-19" y="-15" width="38" height="29" rx="14" fill="#2A2E34"/>' if here else "") + line(ICONS[name], ORANGE if here else GREY, 2.2) + "</g>"
            seen = (ease(a, a + .022, t) if j else 1) * (1 - ease(PAGES[j + 1][1] - .016, PAGES[j + 1][1], t)) * ease(.8, 1, k)
            if seen > .01:
                out += f'<g opacity="{seen:.2f}" transform="translate({n(x0)} {n(6 * (1 - seen))})">{globals()[name](t, wide)}</g>'
    return f'<g transform="translate({i % COLUMNS * w} {i // COLUMNS * h})" clip-path="url(#one)">{out}</g>'


def sheet():
    w, h = SCREEN[0] * COLUMNS, SCREEN[1] * FRAMES // COLUMNS
    tones = "".join(f'<linearGradient id="w{j}" x1="0" y1="0" x2="1" y2="1"><stop stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient>' for j, (a, b) in enumerate((("#FFAC44", "#C23A0C"), ("#FF6A2A", "#6E1F08"), ("#8C2C0E", "#23130F"), ("#3A2520", "#111317"))))
    return svg(w, h, "Finotch", f'<defs><clipPath id="one"><rect width="{SCREEN[0]}" height="{SCREEN[1]}"/></clipPath><linearGradient id="sky" x2="0" y2="1"><stop stop-color="#15181D"/><stop offset="1" stop-color="#4A4F57"/></linearGradient><linearGradient id="cover" x1="0" y1="0" x2="1" y2="1"><stop stop-color="{ORANGE}"/><stop offset="1" stop-color="#5A1B08"/></linearGradient>{tones}</defs>' + "".join(map(frame, range(FRAMES)))), (w, h)


def photograph(body, size, out):
    with tempfile.TemporaryDirectory() as folder:
        page = Path(folder) / "page.html"
        page.write_text(f"<!doctype html><style>body{{margin:0}}svg{{display:block}}</style>{body}")
        subprocess.run([CHROME, "--headless=new", "--hide-scrollbars", "--default-background-color=00000000", f"--user-data-dir={folder}/chrome", f"--window-size={size[0]},{size[1]}", f"--screenshot={out}", page.as_uri()], check=True, capture_output=True, timeout=60)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    photograph(*sheet(), OUT / "finotch.png")
