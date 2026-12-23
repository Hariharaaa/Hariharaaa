"""The H mark, the hero, the footer, the buttons and the stack panels."""
import json
import math
from pathlib import Path

from svgkit import MOTION, Story, contours, measure, mix, motion, n, node, noise, signal, smooth, svg, text

THEMES = {
    "dark": dict(bg="#0D1117", ink="#F0F6FC", dim="#8B949E", line="#30363D", violet="#8B5CF6",
                 soft="#A78BFA", sky="#38BDF8", head="#FFFFFF", far="#4A5568", glow=.20),
    "light": dict(bg="#FFFFFF", ink="#1F2328", dim="#59636E", line="#D1D9E0", violet="#7C3AED",
                  soft="#8B5CF6", sky="#0284C7", head="#4C1D95", far="#C3CCD6", glow=.10),
}


# ---- the mark: an H, read as terrain ---------------------------------------------

STEM, SPAN, TALL, BAR = 25, 74, 108, 21  # half sizes


def h_distance(x, y):
    def box(cx, cy, hw, hh, r=9):
        qx, qy = abs(x - cx) - hw + r, abs(y - cy) - hh + r
        return math.hypot(max(qx, 0), max(qy, 0)) + min(max(qx, qy), 0) - r
    parts = (box(-SPAN, 0, STEM, TALL), box(SPAN, 0, STEM, TALL), box(0, 0, SPAN, BAR))
    d = parts[0]
    for p in parts[1:]:  # smooth union, so the joints flow
        m = max(16 - abs(d - p), 0) / 16
        d = min(d, p) - m * m * 4
    return d


def h_terrain(cx, cy, scale=1.0, drift=1.0):
    def f(x, y):
        u, v = (x - cx) / scale, (y - cy) / scale
        d = h_distance(u, v)
        far = max(0, min(1, (d - 2) / 90)) ** 1.15
        return d + drift * far * (64 * noise(u / 128 + 9, v / 104 + 4, 3) + 26 * noise(u / 55 + 2, v / 55, 8))
    return f


H_LEVELS = [-13, 0, 10, 23, 38, 54, 71, 89, 108, 128, 149, 171, 194, 218, 243, 269, 296, 324, 353, 383, 414]


def h_defs(t):
    return (f'<linearGradient id="hf" x1="0" y1="0" x2="1" y2="1"><stop stop-color="{t["violet"]}" stop-opacity=".30"/>'
            f'<stop offset="1" stop-color="{t["sky"]}" stop-opacity=".10"/></linearGradient>'
            f'<linearGradient id="hs" x1="0" y1="0" x2="1" y2="1"><stop stop-color="{t["soft"]}"/>'
            f'<stop offset="1" stop-color="{t["sky"]}"/></linearGradient>'
            f'<radialGradient id="gl"><stop stop-color="{t["violet"]}" stop-opacity="{t["glow"]}"/>'
            f'<stop offset="1" stop-color="{t["violet"]}" stop-opacity="0"/></radialGradient>'
            f'<pattern id="gr" width="40" height="40" patternUnits="userSpaceOnUse">'
            f'<path d="M40 0H0V40" fill="none" stroke="{t["line"]}" stroke-width="1" opacity=".55"/></pattern>')


def awake(t, s, cx, cy, scale, box, route, spurs, seed_lines):
    """The mark, coming alive: the ground breathes, light walks its edge, then the nodes answer in turn."""
    lines = contours(h_terrain(cx, cy, scale), box, 5 * min(scale, 1.2), H_LEVELS)
    breathe = [s.at({(0, 100): "transform:none", 50: f"transform:scale({1.012 + .006 * g:.3f})"}, dur=16, delay=g * 1.1 - 16) for g in range(4)]
    glow = [s.at({(0, 100): "opacity:1", 50: "opacity:.62"}, dur=16, delay=g * 1.1 - 16) for g in range(4)]
    width, groups, letter, inner, flows = 1.3, [""] * 4, "", "", ""
    for i, lv in enumerate(H_LEVELS):
        d = "".join(smooth(p) for p in lines[lv] if len(p) > 8)
        if not d:
            continue
        if lv < 0:
            inner = f'<path d="{d}" stroke="{t["soft"]}" stroke-width="{width}" opacity=".45"/>'
        elif lv == 0:
            sweep = s.at({0: "stroke-dashoffset:0", 100: "stroke-dashoffset:-100px"}, dur=16, ease="linear")
            letter = (f'<path d="{d}" fill="url(#hf)" stroke="url(#hs)" stroke-width="{width * 2}"/>'
                      f'<path d="{d}" pathLength="100" stroke="{t["sky"]}" stroke-width="{width * 4.6:.1f}" stroke-dasharray="15 85" stroke-linecap="round" opacity=".30"{sweep}/>'
                      f'<path d="{d}" pathLength="100" stroke="{t["head"]}" stroke-width="{width * 2.2:.1f}" stroke-dasharray="7 93" stroke-dashoffset="-5" stroke-linecap="round" opacity=".9"{s.at({0: "stroke-dashoffset:-5px", 100: "stroke-dashoffset:-105px"}, dur=16, ease="linear")}/>')
        else:
            k = (i - 2) / (len(H_LEVELS) - 3)
            groups[min(3, (i - 2) // 5)] += (f'<path d="{d}" stroke="{mix(t["violet"], t["far"], k * 2.1)}" '
                                            f'stroke-width="{n(width) if i % 5 else n(width * 1.5)}" opacity="{.9 - .35 * k:.2f}"/>')
        if lv in seed_lines:  # a few sparks drift along the ground itself
            longest = smooth(max(lines[lv], key=len))
            drift = s.at({0: "stroke-dashoffset:0", 100: "stroke-dashoffset:-100px"}, dur=seed_lines[lv], ease="linear")
            flows += (f'<path d="{longest}" pathLength="100" stroke="{t["soft"]}" stroke-width="{width * 3.4:.1f}" stroke-dasharray="0 33.33" '
                      f'stroke-linecap="round"{drift}/>')
    land = "".join(f'<g transform="translate({cx} {cy})"><g{breathe[g]}><g transform="translate({-cx} {-cy})"{glow[g]}>{groups[g]}</g></g></g>'
                   for g in range(3, -1, -1))
    out = f'<g fill="none" stroke-linejoin="round">{land}{flows}{letter}{inner}</g>'
    # the signal, and the nodes it wakes
    lx, rx, top, bot = cx - SPAN * scale, cx + SPAN * scale, cy - 74 * scale, cy + 74 * scale
    r = 6 * max(scale, .85)
    for d, x, y, a in spurs:
        out += (f'<path d="{d}" fill="none" stroke="{t["soft"]}" stroke-width="1.4" stroke-dasharray="2 6" stroke-linecap="round"/>'
                + s.run(d, t["soft"], a, a + 12, t["head"], 2, 20) + node(x, y, 4 * scale, t["soft"], t["bg"], False) + s.ring(x, y, 5, t["soft"], a + 12, a + 22, 3.4, 1.6))
    out += f'<path d="{route}" fill="none" stroke="{t["ink"]}" stroke-width="{n(1.8 * scale)}" opacity=".45"/>'
    out += s.run(route, t["sky"], 2, 46, t["head"], 2.8 * scale, 12) + s.run(route, t["soft"], 30, 88, t["head"], 2 * scale, 8)
    for i, (x, y, c) in enumerate(((lx, bot, "soft"), (lx, cy, "soft"), (rx, cy, "sky"), (rx, top, "sky"))):
        a = 17 + i * 5
        halo = s.at({(0, a): "transform:none;opacity:.16", a + 3: "transform:scale(1.5);opacity:.5", (a + 18, 100): "transform:none;opacity:.16"})
        core = s.at({(0, a): f"fill:{t['bg']}", a + 3: f"fill:{t[c]}", (a + 18, 100): f"fill:{t['bg']}"})
        out += (f'<g transform="translate({n(x)} {n(y)})"><circle r="{n(r * 2.4)}" fill="{t[c]}" opacity=".16"{halo}/>'
                f'<circle r="{n(r)}" fill="{t["bg"]}" stroke="{t[c]}" stroke-width="{n(r * .45)}"{core}/></g>')
    return out


def living_defs(t, s):
    """h_defs, with the outline's colours trading places very slowly."""
    a = s.at({(0, 100): f"stop-color:{t['soft']}", 50: f"stop-color:{t['sky']}"}, dur=16)
    b = s.at({(0, 100): f"stop-color:{t['sky']}", 50: f"stop-color:{t['violet']}"}, dur=16)
    d = h_defs(t)
    old = f'<stop stop-color="{t["soft"]}"/><stop offset="1" stop-color="{t["sky"]}"/>'
    assert old in d
    return d.replace(old, f'<stop stop-color="{t["soft"]}"{a}/><stop offset="1" stop-color="{t["sky"]}"{b}/>')


NAME = "Harihara Srinivas T. Full Stack Engineer, AI Systems, Founder."


def hero(theme):
    t, w, h, cx, cy = THEMES[theme], 1200, 300, 880, 150
    s = Story(16, 0)
    lx, rx = cx - SPAN, cx + SPAN
    route = (f"M440 262C600 262 {lx} 340 {lx} 262V{cy + 16}Q{lx} {cy} {lx + 16} {cy}"
             f"H{rx - 16}Q{rx} {cy} {rx} {cy - 16}V64C{rx} -8 {rx + 70} 30 {rx + 134} 34S1140 14 1200 18")
    spurs = [(f"M{cx} {cy}C{cx} 214 {cx + 54} 222 {cx + 44} 272", cx + 44, 272, 34),
             (f"M{rx} {cy}C{rx + 70} {cy} {rx + 70} 214 {rx + 140} 220", rx + 140, 220, 40),
             (f"M{lx} {cy}C{lx - 60} {cy} {lx - 70} 70 {lx - 130} 60", lx - 130, 60, 28)]
    defs = (living_defs(t, s) + '<linearGradient id="fx"><stop offset=".39" stop-color="#fff" stop-opacity="0"/>'
            '<stop offset=".58" stop-color="#fff"/><stop offset=".9" stop-color="#fff"/>'
            '<stop offset="1" stop-color="#fff" stop-opacity=".15"/></linearGradient>'
            '<linearGradient id="fy" x2="0" y2="1"><stop stop-color="#000"/><stop offset=".12" stop-color="#000" stop-opacity="0"/>'
            '<stop offset=".88" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000"/></linearGradient>'
            f'<mask id="m" maskUnits="userSpaceOnUse" x="0" y="0" width="{w}" height="{h}">'
            f'<path fill="url(#fx)" d="M0 0H{w}V{h}H0z"/><path fill="url(#fy)" d="M0 0H{w}V{h}H0z"/></mask>')
    slide = s.at({0: "transform:none", 100: "transform:translate(-40px,40px)"}, dur=16, ease="linear")
    art = (f'<g mask="url(#m)"><path fill="url(#gr)" d="M400-60H{w + 60}V{h + 20}H400z"{slide}/>'
           f'<ellipse cx="{cx}" cy="{cy}" rx="330" ry="200" fill="url(#gl)"/>'
           + awake(t, s, cx, cy, 1, (440, -20, 1210, 320), route, spurs, {23: 48, 71: 64}) + "</g>")
    copy = (text("Harihara", 0, 122, 96, t["ink"], "display") + text("Srinivas T", 0, 216, 96, t["ink"], "display")
            + text("Full Stack Engineer · AI Systems · Founder", 3, 268, 24, t["dim"]))
    return svg(w, h, NAME, f"{motion(s)}<defs>{defs}</defs>{art}{copy}")


def hero_mobile(theme):
    t, w, h, cx, cy, z = THEMES[theme], 640, 330, 508, 124, .8
    s = Story(16, 0)
    lx, rx = n(cx - SPAN * z), n(cx + SPAN * z)
    route = (f"M300 250C400 250 {lx} 290 {lx} 210V{cy + 14}Q{lx} {cy} {float(lx) + 14:g} {cy}"
             f"H{float(rx) - 14:g}Q{rx} {cy} {rx} {cy - 14}V60C{rx} 4 {rx} 20 640 14")
    defs = (living_defs(t, s) + '<radialGradient id="rm" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="1" '
            f'gradientTransform="translate({cx} {cy}) scale(262 140)"><stop offset=".5" stop-color="#fff"/>'
            '<stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>'
            f'<mask id="m" maskUnits="userSpaceOnUse" x="0" y="0" width="{w}" height="{h}"><path fill="url(#rm)" d="M0 0H{w}V{h}H0z"/></mask>')
    slide = s.at({0: "transform:none", 100: "transform:translate(-40px,40px)"}, dur=16, ease="linear")
    art = (f'<g mask="url(#m)"><path fill="url(#gr)" d="M200-60H{w + 60}V{h}H200z"{slide}/><ellipse cx="{cx}" cy="{cy}" rx="230" ry="150" fill="url(#gl)"/>'
           + awake(t, s, cx, cy, z, (210, -20, 660, 290), route, [], {23: 48}) + "</g>")
    copy = (text("Harihara", 0, 134, 86, t["ink"], "display") + text("Srinivas T", 0, 220, 86, t["ink"], "display")
            + text("Full Stack Engineer · AI Systems · Founder", 2, 296, 30, t["dim"]))
    return svg(w, h, NAME, f"{motion(s)}<defs>{defs}</defs>{art}{copy}")


# ---- buttons ---------------------------------------------------------------------------

GLYPH = {  # 24x24 line icons, drawn for this page
    "orbit": '<circle cx="12" cy="12" r="4.5"/><path d="M5.5 16.500c-2.300 2.600-3.200 4.600-2.300 5.400 1.500 1.500 7.200-1.900 12.200-6.900S23.800 4.200 22.300 2.700c-.9-.8-3 .1-5.600 2.400"/>',
    "overlap": '<circle cx="9" cy="12" r="6.500"/><circle cx="15" cy="12" r="6.500"/>',
    "frame": '<rect x="3" y="4.500" width="18" height="15" rx="3"/><path d="M3 9.500h18M7 7h.01M10 7h.01"/>',
    "mail": '<rect x="3" y="5" width="18" height="14" rx="3"/><path d="M4 7.500l8 6 8-6"/>',
}
BUTTONS = {"yonder": ("orbit", "Play Yonder", "#D97706", "#FBBF24"), "vantage": ("overlap", "Explore Vantage", "#059669", "#34D399"),
           "portfolio": ("frame", "View Portfolio", "#7C3AED", "#A78BFA"), "contact": ("mail", "Contact Me", "#0284C7", "#38BDF8")}


def button(theme, icon, words, on_light, on_dark):
    t, w, h = THEMES[theme], 296, 76
    c = on_dark if theme == "dark" else on_light
    x = 62
    body = (f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="18" fill="{c}" fill-opacity=".09" stroke="{c}" stroke-opacity=".45" stroke-width="2"/>'
            f'<g transform="translate(20 22) scale(1.33)" fill="none" stroke="{c}" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">{GLYPH[icon]}</g>'
            + text(words, x, 47, 25, t["ink"], "strong"))
    ax = x + measure(words, 25, "strong") + 11
    body += f'<path d="M{n(ax)} 45l11-11m-9 0h9v9" fill="none" stroke="{c}" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>'
    return svg(w, h, words, body)


# ---- footer ---------------------------------------------------------------------------

def footer(theme):
    """The hero's terrain, seen from further away and settling flat."""
    t, w, h = THEMES[theme], 1200, 112
    s, cx, cy = .26, 600, 56

    def land(x, y):
        calm = max(0, 1 - abs(x - cx) / 620)
        return h_distance((x - cx) / s, (y - cy) / s) * s + 13 * min(1, abs(x - cx) / 90) * (noise(x / 95, y / 60, 14) * (.35 + calm))

    levels = [0, 6, 13, 21, 30, 40, 51, 64, 80, 100, 124, 152, 184, 220, 260, 304, 352, 404, 460, 520, 584]
    lines, art = contours(land, (0, -6, 1200, 138), 3, levels), ""
    for i, lv in enumerate(levels):
        d = "".join(smooth(p, 4) for p in lines[lv])
        if i == 0:
            art += f'<path d="{d}" fill="url(#hf)" stroke="url(#hs)" stroke-width="1.8"/>'
        else:
            art += f'<path d="{d}" stroke="{mix(t["violet"], t["far"], i / 9)}" stroke-width="1.1" opacity="{.85 - .025 * i:.2f}"/>'
    defs = (h_defs(t) + '<linearGradient id="fx"><stop stop-color="#fff" stop-opacity="0"/><stop offset=".3" stop-color="#fff"/>'
            '<stop offset=".7" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
            '<linearGradient id="fy" x2="0" y2="1"><stop stop-color="#000"/><stop offset=".25" stop-color="#000" stop-opacity="0"/>'
            '<stop offset=".75" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000"/></linearGradient>'
            f'<mask id="m" maskUnits="userSpaceOnUse" x="0" y="0" width="{w}" height="{h}">'
            f'<path fill="url(#fx)" d="M0 0H{w}V{h}H0z"/><path fill="url(#fy)" d="M0 0H{w}V{h}H0z"/></mask>')
    return svg(w, h, "Contour lines settling around the letter H",
               f'{MOTION}<defs>{defs}</defs><g mask="url(#m)"><g fill="none">{art}</g>'
               + signal(f"M0 {cy}H1200", t["sky"], t["head"], 1.6, 9) + "</g>")


# ---- technology stack -------------------------------------------------------------------

ICONS = json.loads((Path(__file__).parent / "icons.json").read_text())  # Simple Icons, CC0
STACK = {
    "languages": ("Languages", [("python", "Python"), ("typescript", "TypeScript"), ("swift", "Swift"),
                                ("javascript", "JavaScript"), ("dart", "Dart"), ("rust", "Rust")]),
    "frontend": ("Frontend & Mobile", [("nextdotjs", "Next.js"), ("react", "React"), ("tailwindcss", "Tailwind"),
                                       ("flutter", "Flutter"), ("figma", "Figma")]),
    "backend": ("Backend & Databases", [("fastapi", "FastAPI"), ("flask", "Flask"), ("nodedotjs", "Node.js"),
                                        ("postgresql", "Postgres"), ("supabase", "Supabase")]),
    "ai": ("AI & Machine Learning", [("claude", "Claude"), ("googlegemini", "Gemini"), ("huggingface", "Hugging Face"),
                                     ("mediapipe", "MediaPipe"), ("streamlit", "Streamlit")]),
    "cloud": ("Cloud & Infrastructure", [("amazonwebservices", "AWS"), ("vercel", "Vercel"), ("docker", "Docker"),
                                         ("firebase", "Firebase"), ("githubactions", "Actions")]),
    "chain": ("Blockchain & Payments", [("stellar", "Stellar"), (None, "Midnight"), ("ethereum", "Ethereum"),
                                        ("ipfs", "IPFS"), ("paypal", "PayPal")]),
}


def stack(theme, title, items):
    t, w, h = THEMES[theme], 416, 108
    fill = "#0F141B" if theme == "dark" else "#F9FAFB"
    body = (f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="12" fill="{fill}" stroke="{t["line"]}"/>'
            + text(title, 18, 27, 14, t["ink"], "strong"))
    slot = (w - 24) / len(items)
    for i, (icon, name) in enumerate(items):
        x = 12 + slot * (i + .5)
        if icon:
            body += f'<path transform="translate({n(x - 13)} 41) scale(1.083)" fill="{t["ink"]}" d="{ICONS[icon]}"/>'
        else:  # Midnight has no public-domain icon, so its name is set as a monogram
            body += (f'<rect x="{n(x - 12)}" y="42" width="24" height="24" rx="6" fill="none" stroke="{t["ink"]}" stroke-width="1.8"/>'
                     + text("M", x, 59.5, 15, t["ink"], "strong", "middle"))
        body += text(name, x, 90, 12, t["dim"], "text", "middle")
    names = ", ".join(name for _, name in items)
    return svg(w, h, f"{title.replace('&', 'and')}: {names}", body)


