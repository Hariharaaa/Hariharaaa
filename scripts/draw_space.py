"""The observatory's look: the palette, the instrument panel everything sits on, pictures inside drawings, buttons and headings.

Cyan is information and navigation. Orange is a discovery, an award or something that matters. Nothing else is orange.
The panels are dark in both of GitHub's themes, like a window at night, so no drawing needs a light twin.
"""
import base64
import random
from pathlib import Path

from svgkit import GLYPHS, Story, fit, measure, mix, motion, n, svg, text

ART = Path(__file__).parent.parent / "art"  # films and stills from Blender, see scripts/compose.py
SPACE, NAVY, GRAPHITE, WHITE, TITAN, CYAN, ORANGE, BLUE = "#030508", "#080E19", "#151B26", "#F2F5FA", "#A5B1C2", "#45D9FF", "#FF713D", "#367AFF"
LINE = "#25303F"


def data_uri(path):
    return f"data:image/{path.suffix[1:]};base64," + base64.b64encode(path.read_bytes()).decode()


def picture(name, x, y, w, h, look="xMidYMid", extra=""):
    """A still, with its film on top. The film is hidden when a visitor asks for less motion, and the still stays."""
    box = f'x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}" preserveAspectRatio="{look} slice"{extra}'
    still, film = ART / f"{name}.webp", ART / f"{name}.avif"
    return f'<image {box} href="{data_uri(still)}"/>' + (f'<image class="film" {box} href="{data_uri(film)}"/>' if film.exists() else "")


FILM = "@media(prefers-reduced-motion:reduce){.film{display:none}}"


def shade(name, stops, x1=0, y1=0, x2=1, y2=0, color=SPACE):
    """A gradient in one colour. stops: (offset, opacity), ..."""
    return f'<linearGradient id="{name}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">' + "".join(f'<stop offset="{o}" stop-color="{color}" stop-opacity="{a}"/>' for o, a in stops) + "</linearGradient>"


def stars(w, h, count, seed=7, top=0, s=None):
    """Dust. A few of them breathe."""
    dice, out = random.Random(seed), ""
    for i in range(count):
        x, y, r = dice.uniform(0, w), dice.uniform(top, h), .5 + 1.1 * dice.random() ** 5
        moves = s.at({(0, 100): "opacity:.95", 50: "opacity:.15"}, dur=3 + i % 5, delay=-(i % 7)) if s and i % 6 == 0 else ""
        out += f'<circle cx="{n(x)}" cy="{n(y)}" r="{r:.1f}" opacity="{dice.uniform(.25, .9):.2f}"{moves}/>'
    return f'<g fill="{WHITE}">{out}</g>'


def corners(w, h, inset=16, size=14, color=TITAN):
    """Registration marks, as on a camera's viewfinder."""
    a, b, c, d = inset, inset + size, w - inset, h - inset
    return f'<path d="M{a} {b}V{a}H{b}M{c - size} {a}H{c}V{b}M{c} {d - size}V{d}H{c - size}M{b} {d}H{a}V{d - size}" fill="none" stroke="{color}" stroke-width="1.5" opacity=".55"/>'


def panel(w, h, title, body, defs="", *stories, css="", size=None, marks=True, back=True):
    """One instrument panel. `size` is how wide it should be on the page, when that isn't the full column."""
    ground = f'<rect width="{w}" height="{h}" fill="url(#back)"/>' if back else ""
    style = motion(*stories).replace("</style>", css + FILM + "</style>")
    out = svg(w, h, title, f'{style}<defs><clipPath id="c"><rect width="{w}" height="{h}" rx="16"/></clipPath><linearGradient id="back" x2="0" y2="1"><stop stop-color="{NAVY}"/><stop offset="1" stop-color="{SPACE}"/></linearGradient>{defs}</defs>'
              f'<g clip-path="url(#c)">{ground}{body}{corners(w, h) if marks else ""}</g><rect x=".75" y=".75" width="{w - 1.5}" height="{h - 1.5}" rx="15.5" fill="none" stroke="{LINE}" stroke-width="1.5"/>')
    return out.replace(f'width="{w}" height="{h}" role', f'width="{size}" height="{n(h * size / w)}" role', 1) if size else out


# ---- words --------------------------------------------------------------------------------------

def clean(s):
    return "".join({"•": "·", "“": '"', "”": '"', "’": "'", "—": "-"}.get(c, c) for c in s)


def wrap(s, width, size, style="text"):
    lines, now = [], ""
    for word in clean(s).split():
        longer = f"{now} {word}".strip()
        if now and measure(longer, size, style) > width:
            lines.append(now)
            longer = word
        now = longer
    return lines + [now]


def para(s, x, y, width, size, fill=TITAN, style="text", gap=1.45, anchor="start"):
    """Returns (drawing, y of the line after the last one)."""
    out = ""
    for line in wrap(s, width, size, style):
        out += text(line, x, y, size, fill, style, anchor)
        y += size * gap
    return out, y


def label(s, x, y, size=17, fill=CYAN, anchor="start"):
    return text(clean(s).upper(), x, y, size, fill, "strong", anchor, size * .10)


def chips(words, x, y, width, size=18):
    """What it's made of, in quiet outlines. Returns (drawing, y under the last row)."""
    out, at, high = "", x, size * 1.95
    for word in words:
        wide = measure(word, size) + size * 1.3
        if at + wide > x + width and at > x:
            at, y = x, y + high + size * .5
        out += f'<rect x="{n(at)}" y="{n(y)}" width="{n(wide)}" height="{n(high)}" rx="{n(high / 2)}" fill="{GRAPHITE}" fill-opacity=".72" stroke="{LINE}" stroke-width="1.3"/>' + text(word, at + size * .65, y + high * .665, size, WHITE)
        at += wide + size * .5
    return out, y + high


METALS = {"gold": ("#FFE9BD", "#EBAA3E", "#7E4A12"), "moon": ("#E6F3FF", "#8FB4DC", "#2B4A78"), "metro": ("#F4D3B8", "#C27C4C", "#5E3018"), "shield": ("#EEF2F8", "#A9B4C4", "#4A5566"), "n5": ("#FFD9D0", "#E0705A", "#6E2418")}
EMBLEMS = {  # struck into the middle of each medal, on a grid from -1 to 1
    "gold": '<circle r=".30"/><path d="M-.62 .12C-.3 .34 .5 .1 .62 -.14C.5 -.26 .32 -.2 .27 -.16M-.62 .12C-.6 0 -.42 -.06 -.30 -.04"/>',
    "moon": '<path d="M.26 .40A.50 .50 0 1 1 .02 -.50A.40 .40 0 0 0 .26 .40zM.34 -.42v.24M.22 -.30h.24"/>',
    "metro": '<path d="M-.36 .30V-.20A.36 .36 0 0 1 .36 -.20V.30zM-.36 0H.36M-.18 .30L-.30 .50M.18 .30L.30 .50M-.17 .16h.02M.15 .16h.02"/>',
    "shield": '<path d="M0 -.52L.42 -.36V0C.42 .28 .2 .44 0 .54C-.2 .44 -.42 .28 -.42 0V-.36zM-.17 .02L-.03 .16L.20 -.14"/>',
}


def medal(kind, x, y, r, s=None, order=0):
    """An original medal, struck in metal. A glint crosses it now and then."""
    a, b, c = METALS[kind]
    glint = s.at({(0, 30): "transform:translateX(-2.6px)", (58, 100): "transform:translateX(2.6px)"}, dur=8, delay=round(-8 + order * .9, 1)) if s else ""
    teeth = "".join(f'<rect x="-.045" y="-1.07" width=".09" height=".14" rx=".02" transform="rotate({k * 12})"/>' for k in range(30))
    art = EMBLEMS.get(kind)
    if art:
        face = f'<g fill="none" stroke-linecap="round" stroke-linejoin="round" stroke-width=".085"><g stroke="{c}" transform="translate(.022 .028)">{art}</g><g stroke="#FFFFFF">{art}</g></g>'
    else:  # lettering is made for whole pixels, so it is drawn large and scaled down
        face = f'<g transform="scale(.01)">{text(kind.upper(), 2.4, 24.4, 66, c, "strong", "middle")}{text(kind.upper(), 0, 22, 66, "#FFFFFF", "strong", "middle")}</g>'
    return (f'<g transform="translate({n(x)} {n(y)}) scale({n(r)})"><defs><linearGradient id="{kind}" x1="0" y1="0" x2="1" y2="1"><stop stop-color="{a}"/><stop offset=".5" stop-color="{b}"/><stop offset="1" stop-color="{c}"/></linearGradient><linearGradient id="{kind}2" x1="1" y1="1" x2="0" y2="0"><stop stop-color="{b}"/><stop offset="1" stop-color="{c}"/></linearGradient><radialGradient id="{kind}3"><stop offset=".45" stop-color="{b}" stop-opacity=".34"/><stop offset="1" stop-color="{b}" stop-opacity="0"/></radialGradient><clipPath id="{kind}c"><circle r="1"/></clipPath></defs>'
            f'<circle r="1.9" fill="url(#{kind}3)"/><g fill="url(#{kind})">{teeth}</g><circle r="1" fill="url(#{kind})"/><circle r=".80" fill="url(#{kind}2)"/><circle r=".80" fill="none" stroke="{c}" stroke-width=".03"/><circle r=".90" fill="none" stroke="{a}" stroke-width=".02" stroke-dasharray=".05 .06"/>{face}'
            f'<g clip-path="url(#{kind}c)"><g{glint}><rect x="-.17" y="-1.4" width=".34" height="2.8" fill="#FFFFFF" opacity=".34" transform="rotate(24)"/></g></g></g>')


# ---- buttons ------------------------------------------------------------------------------------

ICONS = {  # drawn for this page, on a 24 by 24 grid
    "planet": '<circle cx="12" cy="12" r="5"/><path d="M7.6 14.4C4.4 16.7 2.4 18.6 2.9 19.4 3.7 20.6 9.2 18.2 14.6 14.6 19.9 11 22 6.1 21.1 4.6 20.6 3.8 18 4.6 14.8 6.2" />',
    "mail": '<rect x="3" y="5.5" width="18" height="13" rx="2"/><path d="M3.6 7l8.4 6.4L20.4 7"/>',
    "in": '<rect x="3.2" y="3.2" width="17.6" height="17.6" rx="3"/><path d="M7.6 10.6V17M7.6 7.2V7.4M11.4 17V10.6M11.4 13.4C11.4 11.5 12.7 10.5 14 10.5 15.6 10.5 16.5 11.6 16.5 13.4V17"/>',
    "file": '<path d="M6 3h8.5L19 7.5V21H6zM14 3v5h5M9 12.5h7M9 16.5h7"/>',
    "window": '<rect x="3" y="4.5" width="18" height="15" rx="2"/><path d="M3 9h18M6 6.8h.1M8.6 6.8h.1M12 12.2l3 2.1-3 2.1z"/>',
    "play": '<circle cx="12" cy="12" r="9"/><path d="M10 8.2l6 3.8-6 3.8z"/>',
    "code": '<path d="M8.5 7L3.5 12l5 5M15.5 7l5 5-5 5M13.4 4.8l-2.8 14.4"/>',
    "medal": '<circle cx="12" cy="14.5" r="5.8"/><path d="M8.6 9.8L5.4 3h4.4l2.2 4.6L14.2 3h4.4l-3.2 6.8M12 12v5M10.6 13l1.4-1"/>',
    "book": '<path d="M12 6.4C9.8 4.8 6.6 4.4 3.4 4.8v13.6c3.2-.4 6.4 0 8.6 1.6 2.2-1.6 5.4-2 8.6-1.6V4.8C17.4 4.4 14.2 4.8 12 6.4zM12 6.4V20"/>',
    "branch": '<circle cx="6.5" cy="5.5" r="2.5"/><circle cx="6.5" cy="18.5" r="2.5"/><circle cx="17.5" cy="8.5" r="2.5"/><path d="M6.5 8v8M17.5 11c0 3.6-4.4 4.4-8.6 5.6"/>',
    "down": '<path d="M12 3.5v11M7.4 10.4L12 15l4.6-4.6M4 16.5V20h16v-3.5"/>',
    "globe": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3 2.7 4 6 4 9s-1 6.3-4 9c-3-2.7-4-6-4-9s1-6.3 4-9z"/>',
}


def button(icon, word, over="", hot=False, order=0, wide=300):
    """A key from the control panel. A light crosses it now and then, and its lamp breathes. Orange only for awards."""
    w, h, s, c = wide, 104, Story(9, 0), ORANGE if hot else CYAN
    size = 27
    while measure(word, size, "strong") > w - 116:
        size -= 1
    sweep = s.at({(0, 8): "transform:translateX(-90px)", (34, 100): f"transform:translateX({w + 90}px)"}, delay=round(-9 + order * .45, 2))
    lamp = s.at({(0, 100): "opacity:1", 50: "opacity:.35"}, dur=4, delay=-order * .6)
    defs = (f'<linearGradient id="k" x2="0" y2="1"><stop stop-color="#1D2532"/><stop offset=".5" stop-color="{GRAPHITE}"/><stop offset="1" stop-color="#0B101A"/></linearGradient><clipPath id="c"><rect x="7" y="7" width="{w - 14}" height="{h - 14}" rx="15"/></clipPath>'
            + shade("g", ((0, 0), (.5, .16), (1, 0)), color="#FFFFFF"))
    y = 64 if over else 61
    body = (f'<rect width="{w}" height="{h}" rx="20" fill="{SPACE}"/><rect x=".8" y=".8" width="{w - 1.6}" height="{h - 1.6}" rx="19.2" fill="none" stroke="{LINE}" stroke-width="1.6"/><rect x="7" y="7" width="{w - 14}" height="{h - 14}" rx="15" fill="url(#k)"/>'
            f'<path d="M24 8.4H{w - 24}" stroke="#FFFFFF" stroke-width="1.4" opacity=".22"/><rect x="18" y="20" width="64" height="64" rx="12" fill="{SPACE}" stroke="{LINE}" stroke-width="1.5"/>'
            f'<g transform="translate(30.8 32.8) scale(1.6)" fill="none" stroke="{c}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">{ICONS[icon]}</g>'
            + (text(over, 98, 41, 19, TITAN) if over else "") + text(word, 97, y + (6 if over else 0), size, WHITE, "strong")
            + f'<circle cx="{w - 22}" cy="24" r="3.6" fill="{c}"{lamp}/><g clip-path="url(#c)"><g{sweep}><path d="M0 0h70l-30 {h}h-70z" fill="url(#g)"/></g></g>')
    return svg(w, h, f"{over} {word}".strip(), f"{motion(s)}<defs>{defs}</defs>{body}")


# ---- headings -----------------------------------------------------------------------------------

STOPS = ("orbit", "moon", "mars", "jupiter", "saturn", "neptune", "home")  # the way out, one world for each section


def heading(world, title, line, phone=False):
    """A section begins at the next world on the route. The craft moves one stop along the line at the foot."""
    k, s = STOPS.index(world), Story(14, 0)
    w, h, size, small = (640, 320, 54, 27) if phone else (1200, 250, 66, 23)
    x, foot = (36, h - 40) if phone else (48, h - 38)
    side = 340 if phone else 760
    out = f'<g mask="url(#in)">{picture(f"world-{world}", w - side, 0, side, h, "xMaxYMid")}</g>' if (ART / f"world-{world}.webp").exists() else ""
    words, _ = para(line, x + 2, (140 if phone else 138), (430 if phone else 660), small)
    out += text(title, x, 86, size, WHITE, "display") + words
    reach = (w * .60 if phone else 620) / (len(STOPS) - 1)
    at = lambda i: x + 4 + i * reach
    route = f"M{n(at(0))} {foot}H{n(at(len(STOPS) - 1))}"
    out += f'<path d="{route}" stroke="{LINE}" stroke-width="2"/><path d="M{n(at(0))} {foot}H{n(at(k))}" stroke="{CYAN}" stroke-width="2"/>'
    out += "".join(f'<circle cx="{n(at(i))}" cy="{foot}" r="{4 if i != k else 6}" fill="{CYAN if i < k else ORANGE if i == k else SPACE}" stroke="{CYAN if i < k else ORANGE if i == k else TITAN}" stroke-width="1.5"/>' for i in range(len(STOPS)))
    if k:
        go = s.at({(0, 10): f"transform:translateX({n(-reach)}px);opacity:0", 14: f"transform:translateX({n(-reach)}px);opacity:1", (50, 90): "transform:none;opacity:1", 100: "transform:none;opacity:0"}, delay=-9)
        out += f'<g{go}><path d="M{n(at(k) - 26)} {foot}h14" stroke="{CYAN}" stroke-width="2" opacity=".6"/><path d="M{n(at(k) + 13)} {foot}l-20 -7 4 7-4 7z" fill="{WHITE}"/></g>'
    out += s.ring(at(k), foot, 7, ORANGE, 52, 82, 3, 1.5)
    return panel(w, h, f"{title}. {line}", out, shade("fade", ((0, 0), (.5, .22), (.8, .8), (1, 1)) if phone else ((0, 0), (.5, .8), (1, 1)), color="#FFFFFF") + f'<mask id="in"><rect x="{w - side}" width="{side}" height="{h}" fill="url(#fade)"/></mask>', s)
