"""The workshop's look: two finishes, the metal frame everything sits in, pictures inside drawings, switches, counters and section plates.

Orange is the signature: what matters, what is lit, what is won. Amber is a machine at work. Green is only for a check that passed.
Every drawing comes in a dark and a light finish. A finish is a T, and it goes first into everything that draws.
"""
import base64
import math
from pathlib import Path
from types import SimpleNamespace

from svgkit import Story, measure, motion, n, svg, text

ART = Path(__file__).parent.parent / "art"  # films and stills from Blender, see scripts/compose.py
ORANGE, AMBER, GREEN, WHITE = "#FF5A1F", "#FFAC44", "#65D6A6", "#F5F5F7"
DARK = SimpleNamespace(end="", dark=True, back="#070809", ground="#111317", plate="#1A1D22", line="#2E343B", ink=WHITE, soft="#A7ADB5", hot="#FF6B35", metal=("#4A5058", "#262B31", "#15181C"), shine="#7E858E", key=("#31363D", "#1C2025", "#101215"))
LIGHT = SimpleNamespace(end="-light", dark=False, back="#E9EBEE", ground=WHITE, plate="#FFFFFF", line="#C9CED4", ink="#111317", soft="#4C535B", hot="#C43A06", metal=("#F4F5F7", "#CDD2D8", "#A7ADB5"), shine="#FFFFFF", key=("#FFFFFF", "#E6E9EC", "#CBD0D6"))
EDGE = 11  # how wide the metal frame is


def data_uri(path):
    return f"data:image/{path.suffix[1:]};base64," + base64.b64encode(path.read_bytes()).decode()


def film(T, name, box, size, look=None):
    """A film in a window. `look` is the part of the picture to show, for phones, where the subject has to fill the frame.

    The still lies underneath. The film is hidden when a visitor asks for less motion, and the still stays."""
    x, y, w, h = box
    a, b, c, d = look or (0, 0, *size)
    still, moving = ART / f"{name}{T.end}.webp", ART / f"{name}{T.end}.avif"
    image = lambda path, more="": f'<image{more} width="{size[0]}" height="{size[1]}" href="{data_uri(path)}"/>'
    return (f'<svg x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}" viewBox="{n(a)} {n(b)} {n(c)} {n(d)}" preserveAspectRatio="xMidYMid slice">'
            + image(still) + (image(moving, ' class="film"') if moving.exists() else "") + "</svg>")


FILM = "@media(prefers-reduced-motion:reduce){.film{display:none}}"


def shade(name, stops, x1=0, y1=0, x2=1, y2=0, color="#070809"):
    """A gradient in one colour. stops: (offset, opacity), ..."""
    return f'<linearGradient id="{name}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">' + "".join(f'<stop offset="{o}" stop-color="{color}" stop-opacity="{a}"/>' for o, a in stops) + "</linearGradient>"


def blend(name, colors, x2=0, y2=1):
    last = len(colors) - 1
    return f'<linearGradient id="{name}" x2="{x2}" y2="{y2}">' + "".join(f'<stop offset="{i / last:g}" stop-color="{c}"/>' for i, c in enumerate(colors)) + "</linearGradient>"


def screw(T, x, y, r=5, turn=30):
    return (f'<g transform="translate({n(x)} {n(y)}) rotate({turn})"><circle r="{r}" fill="url(#mt)" stroke="{T.back if T.dark else T.metal[2]}" stroke-width="1"/>'
            f'<path d="M{n(-r * .62)} 0H{n(r * .62)}" stroke="{"#000000" if T.dark else "#5B626A"}" stroke-width="{n(r * .3)}"/></g>')


def frame(T, w, h):
    """The metal border: a bevel, a bright edge where the light falls and a dark one inside."""
    e = EDGE
    return (f'<path fill="url(#mt)" fill-rule="evenodd" d="M22 0H{w - 22}Q{w} 0 {w} 22V{n(h - 22)}Q{w} {n(h)} {w - 22} {n(h)}H22Q0 {n(h)} 0 {n(h - 22)}V22Q0 0 22 0zM{e + 12} {e}Q{e} {e} {e} {e + 12}V{n(h - e - 12)}Q{e} {n(h - e)} {e + 12} {n(h - e)}H{w - e - 12}Q{w - e} {n(h - e)} {w - e} {n(h - e - 12)}V{e + 12}Q{w - e} {e} {w - e - 12} {e}z"/>'
            f'<rect x=".7" y=".7" width="{w - 1.4}" height="{n(h - 1.4)}" rx="21.3" fill="none" stroke="{T.shine}" stroke-opacity=".55" stroke-width="1.4"/><rect x="{e}" y="{e}" width="{w - 2 * e}" height="{n(h - 2 * e)}" rx="12" fill="none" stroke="{"#000000" if T.dark else "#8A9199"}" stroke-width="1.6"/>')


def panel(T, w, h, title, body, defs="", *stories, css="", size=None, screws=True):
    """One plate of the workshop. `size` is how wide it should be on the page, when that isn't the full column."""
    h, e = round(h), EDGE
    style = motion(*stories).replace("</style>", css + FILM + "</style>")
    q = e + 15
    bolts = "".join(screw(T, x, y, 4.6, a) for x, y, a in ((q, q, 25), (w - q, q, 70), (q, h - q, 110), (w - q, h - q, 150))) if screws else ""
    out = svg(w, h, title, f'{style}<defs><clipPath id="c"><rect x="{e}" y="{e}" width="{w - 2 * e}" height="{h - 2 * e}" rx="12"/></clipPath>{blend("back", (T.ground, T.back))}{blend("mt", T.metal)}{defs}</defs>'
              f'<g clip-path="url(#c)"><rect width="{w}" height="{h}" fill="url(#back)"/>{body}</g>{frame(T, w, h)}{bolts}')
    return out.replace(f'width="{w}" height="{h}" role', f'width="{size}" height="{n(h * size / w)}" role', 1) if size else out


# ---- words --------------------------------------------------------------------------------------

def wrap(s, width, size, style="text"):
    lines, now = [], ""
    for word in s.replace("'", "’").split():
        longer = f"{now} {word}".strip()
        if now and measure(longer, size, style) > width:
            lines.append(now)
            longer = word
        now = longer
    return lines + [now]


def para(s, x, y, width, size, fill, style="text", gap=1.45, anchor="start"):
    """Returns (drawing, y of the line after the last one)."""
    out = ""
    for line in wrap(s, width, size, style):
        out += text(line, x, y, size, fill, style, anchor)
        y += size * gap
    return out, y


def label(s, x, y, size, fill, anchor="start"):
    """Engraved lettering, for names of parts and sections."""
    return text(s.upper(), x, y, size, fill, "monob", anchor, size * .06)


def shrink(s, width, size, style="text"):
    """The largest size, up to `size`, at which the words fit on one line."""
    return min(size, size * width / measure(s, size, style))


def chips(T, words, x, y, width, size=18):
    """What it's made of, as small engraved plates. Returns (drawing, y under the last row)."""
    out, at, high = "", x, size * 1.9
    for word in words:
        wide = measure(word, size) + size * 1.3
        if at + wide > x + width and at > x:
            at, y = x, y + high + size * .5
        out += f'<rect x="{n(at)}" y="{n(y)}" width="{n(wide)}" height="{n(high)}" rx="6" fill="{T.plate}" stroke="{T.line}" stroke-width="1.5"/>' + text(word, at + size * .65, y + high * .665, size, T.ink)
        at += wide + size * .45
    return out, y + high


# ---- parts ---------------------------------------------------------------------------------------

def lamp(s, x, y, color=ORANGE, r=6, dur=4, order=0):
    """A pilot light in its collar. It breathes."""
    glow = s.at({(0, 100): "opacity:1", 50: "opacity:.35"}, dur=dur, delay=-order * .7)
    return f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(r * 1.55)}" fill="#15181C" stroke="#7E858E" stroke-width="1.3"/><g{glow}><circle cx="{n(x)}" cy="{n(y)}" r="{n(r * 2.6)}" fill="{color}" opacity=".18"/><circle cx="{n(x)}" cy="{n(y)}" r="{n(r)}" fill="{color}"/></g>'


def signal(s, x, y, color, a, b, r=6, rest=.0):
    """A pilot light that comes on between a and b percent of the story and stays on."""
    return f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(r * 1.55)}" fill="#15181C" stroke="#7E858E" stroke-width="1.3"/><g{s.show(a, b, rest)}><circle cx="{n(x)}" cy="{n(y)}" r="{n(r * 2.5)}" fill="{color}" opacity=".2"/><circle cx="{n(x)}" cy="{n(y)}" r="{n(r)}" fill="{color}"/></g>'


def cog(teeth, r, x=0, y=0, hole=.32):
    """The outline of a gear with straight-sided teeth, and its bore."""
    out, step = [], math.tau / teeth
    deep = min(2.25 * 2 * r / teeth, r * .3)
    for k in range(teeth):
        a = k * step
        for da, rr in ((-.30, r - deep * .55), (-.16, r + deep * .45), (.16, r + deep * .45), (.30, r - deep * .55)):
            out.append(f"{n(x + rr * math.cos(a + da * step))} {n(y + rr * math.sin(a + da * step))}")
    q = r * hole
    return "M" + "L".join(out) + f"zM{n(x + q)} {n(y)}A{n(q)} {n(q)} 0 1 0 {n(x - q)} {n(y)}A{n(q)} {n(q)} 0 1 0 {n(x + q)} {n(y)}z"


def drums(T, s, words, x, y, size, a=8, b=26):
    """A mechanical counter: one drum for each character. Now and then every drum makes one full turn. Returns (drawing, width).

    It comes to rest on the true number only, and shows it when nothing moves."""
    w, h, at, out = size * .74, size * 1.34, x, ""
    count = len(words)
    for i, c in enumerate(words):
        if c in ",. ":
            out += text(c, at, y + h * .74, size, T.ink, "strong") if c != " " else ""
            at += size * .3
            continue
        inside = text(c, w / 2, h * .74, size * .92, WHITE, "strong", "middle")
        if c.isdigit():
            stop = b - (count - 1 - i) * 1.5
            strip = "".join(text(str((int(c) - k) % 10), w / 2, h * (.74 - k), size * .92, WHITE, "strong", "middle") for k in range(1, 11))
            roll = s.at({(0, a): f"transform:translateY({n(h * 10)}px)", (stop, 100): "transform:none"}, ease="cubic-bezier(.35,0,.2,1)")
            inside = f"<g{roll}>{inside}{strip}</g>"
        out += (f'<svg x="{n(at)}" y="{n(y)}" width="{n(w)}" height="{n(h)}"><rect width="{n(w)}" height="{n(h)}" rx="{n(size * .09)}" fill="#0B0C0E"/>{inside}<rect width="{n(w)}" height="{n(h)}" rx="{n(size * .09)}" fill="url(#drum)"/>'
                f'<path d="M0 {n(h / 2)}H{n(w)}" stroke="#000" stroke-opacity=".55" stroke-width="{n(size * .035)}"/><rect x=".7" y=".7" width="{n(w - 1.4)}" height="{n(h - 1.4)}" rx="{n(size * .09)}" fill="none" stroke="#565D66" stroke-width="1.4"/></svg>')
        at += w + size * .07
    return out, at - size * .07 - x


DRUM = '<linearGradient id="drum" x2="0" y2="1"><stop stop-color="#000" stop-opacity=".62"/><stop offset=".36" stop-color="#fff" stop-opacity=".10"/><stop offset=".52" stop-color="#fff" stop-opacity=".02"/><stop offset="1" stop-color="#000" stop-opacity=".62"/></linearGradient>'


def rule(T, x, y, w, step=12, up=True, size=1.0):
    """A machinist's rule: long marks, short marks."""
    side = -1 if up else 1
    d = "".join(f"M{n(x + i * step)} {n(y)}v{n(side * size * (14 if i % 10 == 0 else 10 if i % 5 == 0 else 6))}" for i in range(int(w / step) + 1))
    return f'<path d="{d}" stroke="{T.soft}" stroke-width="1.3" opacity=".6"/>'


# ---- switches ------------------------------------------------------------------------------------

ICONS = {  # drawn for this page, on a 24 by 24 grid
    "globe": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3 2.7 4 6 4 9s-1 6.3-4 9c-3-2.7-4-6-4-9s1-6.3 4-9z"/>',
    "gear": f'<path d="{cog(10, 8.2, 12, 12, .40)}"/>',
    "mail": '<rect x="3" y="5.5" width="18" height="13" rx="2"/><path d="M3.6 7l8.4 6.4L20.4 7"/>',
    "in": '<rect x="3.2" y="3.2" width="17.6" height="17.6" rx="3"/><path d="M7.6 10.6V17M7.6 7.2V7.4M11.4 17V10.6M11.4 13.4C11.4 11.5 12.7 10.5 14 10.5 15.6 10.5 16.5 11.6 16.5 13.4V17"/>',
    "file": '<path d="M6 3h8.5L19 7.5V21H6zM14 3v5h5M9 12.5h7M9 16.5h7"/>',
    "window": '<rect x="3" y="4.5" width="18" height="15" rx="2"/><path d="M3 9h18M6 6.8h.1M8.6 6.8h.1M12 12.2l3 2.1-3 2.1z"/>',
    "play": '<circle cx="12" cy="12" r="9"/><path d="M10 8.2l6 3.8-6 3.8z"/>',
    "code": '<path d="M8.5 7L3.5 12l5 5M15.5 7l5 5-5 5M13.4 4.8l-2.8 14.4"/>',
    "medal": '<circle cx="12" cy="14.5" r="5.8"/><path d="M8.6 9.8L5.4 3h4.4l2.2 4.6L14.2 3h4.4l-3.2 6.8M12 12v5M10.6 13l1.4-1"/>',
    "book": '<path d="M12 6.4C9.8 4.8 6.6 4.4 3.4 4.8v13.6c3.2-.4 6.4 0 8.6 1.6 2.2-1.6 5.4-2 8.6-1.6V4.8C17.4 4.4 14.2 4.8 12 6.4zM12 6.4V20"/>',
    "down": '<path d="M12 3.5v11M7.4 10.4L12 15l4.6-4.6M4 16.5V20h16v-3.500"/>',
}


def button(T, icon, word, over="", hot=False, order=0, wide=300):
    """A rocker switch on a metal plate, already pressed on. A light runs along its edge now and then, and its lamp breathes."""
    w, h, s = wide, 104, Story(9, 0)
    size = shrink(word, w - 128, 27, "strong")
    k = T.key
    run = s.at({(0, 6): "transform:translateX(-120px);opacity:0", 10: "opacity:1", 30: "opacity:1", (36, 100): f"transform:translateX({w}px);opacity:0"}, delay=round(-9 + order * .45, 2), ease="linear")
    defs = blend("mt", T.metal) + blend("face", k) + blend("rock", ("#0B0C0E", "#24282E", "#343A42")) + '<linearGradient id="beam"><stop stop-color="#FF5A1F" stop-opacity="0"/><stop offset=".5" stop-color="#FFAC44"/><stop offset="1" stop-color="#FF5A1F" stop-opacity="0"/></linearGradient>'
    y = 71 if over else 62
    body = (f'<rect width="{w}" height="{h}" rx="16" fill="url(#mt)"/><rect x=".8" y=".8" width="{w - 1.6}" height="{h - 1.6}" rx="15.2" fill="none" stroke="{T.shine}" stroke-opacity=".6" stroke-width="1.5"/>'
            f'<rect x="7" y="7" width="{w - 14}" height="{h - 14}" rx="10" fill="url(#face)" stroke="{"#000" if T.dark else "#8A9199"}" stroke-width="1.4"/><rect x="7" y="{h - 9.4}" width="{w - 14}" height="2.4" fill="{ORANGE}" opacity=".85"/><rect x="0" y="{h - 9.4}" width="120" height="2.4" fill="url(#beam)"{run}/>'
            # the rocker: the lower half is pushed in
            f'<rect x="18" y="19" width="62" height="66" rx="9" fill="#050607" stroke="#5E656E" stroke-width="1.6"/><rect x="22" y="23" width="54" height="58" rx="6" fill="url(#rock)"/><path d="M22 74.500h54" stroke="{ORANGE if hot else "#6B727B"}" stroke-width="2"/>'
            f'<g transform="translate(31.600 32) scale(1.45)" fill="none" stroke="{AMBER if hot else WHITE}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">{ICONS[icon]}</g>'
            + (text(over, 96, 41, 19, T.soft) if over else "") + text(word, 95, y, size, T.ink, "strong") + lamp(s, w - 25, 26, ORANGE, 3.6, order=order))
    return svg(w, h, f"{over} {word}".strip(), f"{motion(s)}<defs>{defs}</defs>{body}")


# ---- section plates --------------------------------------------------------------------------------

def heading(T, stops, title, line, phone=False):
    """A section begins: its name, and a small gear that rolls along a rack to this section's mark. stops: (which, of how many)."""
    k, many = stops
    s = Story(12, 0)
    w, h, size, small = (640, 268, 58, 27) if phone else (1200, 214, 74, 24)
    x, foot, r, teeth = (38, h - 38, 17, 14) if phone else (52, h - 40, 17, 14)
    size = shrink(title, w - 2 * x, size, "display")
    words, _ = para(line, x + 2, (138 if phone else 132), w - 2 * x - 40, small, T.soft)
    out = text(title, x - 3, 88 if not phone else 92, size, T.ink, "display") + words
    left, right = x + 6, w - x - 6
    pitch = math.tau * r / teeth  # the rack has the teeth the gear needs, so it rolls and never slips
    rack = "".join(f"l{n(pitch * .2)} -6h{n(pitch * .3)}l{n(pitch * .2)} 6h{n(pitch * .3)}" for _ in range(int((right - left) / pitch)))
    wide = int((right - left) / pitch) * pitch
    at = lambda i: left + round(i * wide / (many - 1) / pitch) * pitch
    here, back = at(k), at(k - 1) if k else at(0)
    out += f'<path d="M{n(left)} {foot + 8}v8h{n(wide)}v-8" fill="{T.line}"/><path d="M{n(left)} {foot + 8}{rack}V{foot + 12}H{n(left)}z" fill="{T.line}"/><path d="M{n(left)} {foot + 14}H{n(here)}" stroke="{ORANGE}" stroke-width="3"/>'
    out += "".join(f'<circle cx="{n(at(i))}" cy="{foot + 14}" r="4.5" fill="{ORANGE if i <= k else T.back}" stroke="{ORANGE if i <= k else T.soft}" stroke-width="1.6"/>' for i in range(many))
    y = foot + 8 - r + 1
    turns = (here - back) / r * 180 / math.pi
    if k:
        go = s.at({(0, 8): f"transform:translateX({n(back - here)}px)", (46, 94): "transform:none", 100: f"transform:translateX({n(back - here)}px)"}, delay=-7)
        spin = s.at({(0, 8): f"transform:rotate({n(-turns)}deg)", (46, 94): "transform:none", 100: f"transform:rotate({n(-turns)}deg)"}, delay=-7)
    else:
        go, spin = "", s.at({(0, 8): "transform:none", (60, 100): "transform:rotate(360deg)"}, delay=-7)
    wheel = f'<path fill="url(#mt)" stroke="{"#000" if T.dark else "#7C838B"}" stroke-width="1" fill-rule="evenodd" d="{cog(teeth, r)}"/><circle r="3" cx="0" cy="{n(-r * .56)}" fill="{ORANGE}"/>'
    out += f'<g{go}><g transform="translate({n(here)} {n(y)})"><g{spin}>{wheel}</g></g></g>'
    return panel(T, w, h, f"{title}. {line}", out, "", s)
