"""The pirate theme: the ship and its flag, the hero, the footer, the rope and the wanted posters. All original artwork."""
import math

from svgkit import Story, measure, motion, n, noise, svg, text

INK, PAPER, STRAW, RED = "#2B170B", "#EBD3A0", "#FFD54A", "#D92B2B"
SKIES = {
    "dark": dict(sky=("#0A1033", "#2A2F78", "#C65D6B", "#FFB067"), cloud="#4A4A97", shade="#34367F", sea=("#2C3C8C", "#1F2F78", "#162462", "#0E194A"),
                 foam="#A9B8FF", isle="#1B1F55", sand="#8E6B7C", leaf="#1F5A5C", page="#0D1117"),
    "light": dict(sky=("#2FA8EE", "#6CC8F8", "#BDE9FF", "#F2FBFF"), cloud="#FFFFFF", shade="#D3EDFB", sea=("#3DB5E6", "#1E98D6", "#127EC0", "#0B65A4"),
                  foam="#F4FDFF", isle="#4FA96A", sand="#F4DC9B", leaf="#2E8B57", page="#FFFFFF"),
}


def slab(s, x, y, size, fill, edge=INK, rim=.2, anchor="start", tall=1.0, wobble=3):
    """Cut-out lettering: every letter leans its own way, over one thick outline."""
    x -= {"start": 0, "middle": .5, "end": 1}[anchor] * measure(s, size, "slab")
    back = front = ""
    for i, c in enumerate(s):
        w = measure(c, size, "slab")
        lean = wobble * (1 if i % 2 else -1) * (.6 + .4 * math.sin(i * 2.4))
        place = f'<g transform="translate({n(x + w / 2)} {n(y)}) rotate({lean:.1f}) scale(1 {tall:g})">'
        if c != " ":
            back += place + text(c, 0, 0, size, edge, "slab", "middle", extra=f' stroke="{edge}" stroke-width="{n(size * rim)}" stroke-linejoin="round"') + "</g>"
            front += place + text(c, 0, 0, size, fill, "slab", "middle") + "</g>"
        x += w
    return f'<g transform="translate(0 {n(size * .06)})">{back}</g>{back}{front}'


# ---- the flag: an H, crossed bones and a straw hat ---------------------------------

def crest(ink=INK, bone=INK, gap="#FBF3DF"):
    """Around 0,0 and about 100 wide."""
    limb = ('<path d="M-40 0H40" stroke-width="9"/>' + "".join(f'<circle cx="{x}" cy="{y}" r="4.5" stroke-width="5"/>' for x in (-43, 43) for y in (-5, 5)))
    bones = "".join(f'<g transform="translate(0 8) rotate({a})" fill="{bone}" stroke="{bone}" stroke-linecap="round">{limb}</g>' for a in (32, -32))
    h = "M-24-20H-9V0H9V-20H24V34H9V14H-9V34H-24z"
    hat = (f'<path d="M-46-19Q0-38 46-19Q0-3-46-19z" fill="{STRAW}" stroke="{ink}" stroke-width="4" stroke-linejoin="round"/>'
           f'<path d="M-25-24Q-24-52 0-52T25-24Q0-13-25-24z" fill="{STRAW}" stroke="{ink}" stroke-width="4" stroke-linejoin="round"/>'
           f'<path d="M-25.500-33Q0-22 25.500-33L25-24Q0-13-25-24z" fill="{RED}"/>')
    return f'{bones}<path d="{h}" fill="{ink}" stroke="{gap}" stroke-width="5" paint-order="stroke" stroke-linejoin="round"/>{hat}'


def ship(s, bob=1.0):
    """Sails to the right. 0,0 is the waterline under the main mast, and it is about 400 tall."""
    line = f'stroke="{INK}" stroke-width="4" stroke-linejoin="round" stroke-linecap="round"'
    wood, dark, gold, cloth = "#A8622B", "#7A4118", "#F2B632", "#FBF3DF"
    rock = s.at({(0, 100): f"transform:rotate({-1.6 * bob}deg) translateY(4px)", 50: f"transform:rotate({1.8 * bob}deg) translateY(-7px)"}, dur=6, delay=0)
    puff = s.at({(0, 100): "transform:none", 50: "transform:scaleX(1.05)"}, dur=4, delay=0)
    wave = s.at({(0, 100): "transform:none", 50: "transform:skewY(9deg) scaleX(.92)"}, dur=1.8, delay=0)
    mast = lambda x, top, foot, w: f'<path d="M{x} {foot}V{top}" stroke="{INK}" stroke-width="{w + 7}" stroke-linecap="round"/><path d="M{x} {foot}V{top}" stroke="{dark}" stroke-width="{w}" stroke-linecap="round"/>'
    yard = lambda x1, x2, y: f'<path d="M{x1} {y}H{x2}" stroke="{INK}" stroke-width="12" stroke-linecap="round"/><path d="M{x1} {y}H{x2}" stroke="{gold}" stroke-width="5" stroke-linecap="round"/>'

    def sail(x, y1, y2, a, b, belly, stripes=False):
        d = f"M{x - a} {y1}Q{x} {y1 + 8} {x + a} {y1}Q{x + a + belly} {(y1 + y2) / 2:g} {x + b} {y2}Q{x} {y2 - 26} {x - b} {y2}Q{x - a + belly * .55:g} {(y1 + y2) / 2:g} {x - a} {y1}z"
        fold = f"M{x - a} {y1}Q{x - a + belly * .55:g} {(y1 + y2) / 2:g} {x - b} {y2}Q{x - b * .7:g} {y2 - 11} {x - b * .55:g} {y2 - 15}Q{x - a * .5 + belly * .5:g} {(y1 + y2) / 2:g} {x - a * .6:g} {y1 + 3}z"
        return f'<path d="{d}" fill="{RED if stripes else cloth}"/><path d="{fold}" fill="{INK}" opacity=".13"/><path d="{d}" fill="none" {line}/>'

    out = f'<g fill="none" stroke="{INK}" stroke-width="2.5" opacity=".75"><path d="M208-146L82-272L0-372M-150-104L-92-250L0-330M150-104L82-250"/></g>'
    out += f'<path d="M120-92L212-148" stroke="{INK}" stroke-width="15" stroke-linecap="round"/><path d="M120-92L212-148" stroke="{dark}" stroke-width="8" stroke-linecap="round"/>'
    out += mast(-92, -246, -90, 8) + mast(0, -404, -60, 11) + mast(82, -276, -60, 9)
    out += f'<g transform="translate(86 -268)"><g{puff}><path d="M0 0Q82 52 116 118Q56 126 10 142Q34 70 0 0z" fill="{cloth}" {line}/></g></g>'
    out += f'<g transform="translate(-92 0)"><g{puff}>{sail(0, -232, -126, 32, 46, 24, True)}</g></g>{yard(-128, -56, -232)}'
    out += f'<g transform="translate(82 0)"><g{puff}>{sail(0, -256, -108, 40, 54, 30, True)}</g></g>{yard(38, 126, -256)}'
    out += f'<g{puff}>{sail(0, -364, -300, 42, 56, 18)}</g>{yard(-46, 46, -364)}'
    out += f'<g{puff}>{sail(0, -290, -106, 72, 88, 46)}<g transform="translate(20 -196) scale(1.12)">{crest()}</g></g>{yard(-80, 80, -290)}'
    flag = "M0 0Q-22-10-44-1T-86 0V46Q-64 37-42 46T0 44z"
    out += f'<g transform="translate(0 -418)"><g{wave}><path d="{flag}" fill="#17131F" {line}/><g transform="translate(-43 25) scale(.36)">{crest("#FBF3DF", "#FBF3DF", "#17131F")}</g></g></g>'
    out += f'<circle cy="-420" r="6" fill="{gold}" stroke="{INK}" stroke-width="3"/>'
    hull = "M-172-128L-96-120L-90-76Q10-52 96-78L168-108Q160-52 108 4Q96 34 80 44H-112Q-160-30-172-128z"
    out += (f'<path d="{hull}" fill="{wood}" {line}/>'
            f'<path d="M-168-104L-94-96L-88-54Q10-30 100-56L160-80" fill="none" stroke="{INK}" stroke-width="15"/><path d="M-168-104L-94-96L-88-54Q10-30 100-56L160-80" fill="none" stroke="{gold}" stroke-width="8"/>'
            f'<path d="M-156-52Q-100-26 0-16T140-44M-144-22Q-90 0 0 8T116-4" fill="none" stroke="{dark}" stroke-width="4"/>'
            f'<path d="M-112 44Q-160-30-172-128L-152-126Q-136-20-84 44z" fill="{INK}" opacity=".22"/>')
    out += "".join(f'<rect x="{x}" y="{y}" width="20" height="18" rx="3" fill="{INK}" stroke="{gold}" stroke-width="3"/>' for x, y in ((-60, -34), (-18, -26), (24, -27), (66, -36)))
    out += f'<path d="M-152-88h18v14h-18zM-124-85h18v14h-18z" fill="{STRAW}" stroke="{INK}" stroke-width="3.5"/>'
    out += "".join(f'<path d="M{x} {y}v-17" stroke="{INK}" stroke-width="5"/>' for x, y in ((-168, -128), (-144, -125), (-120, -122), (-98, -120)))
    out += f'<path d="M-172-145L-94-137" stroke="{INK}" stroke-width="9" stroke-linecap="round"/>'
    out += f'<path d="M160-104Q190-120 184-140Q174-152 164-142Q160-132 172-130" fill="none" stroke="{INK}" stroke-width="15" stroke-linecap="round"/><path d="M160-104Q190-120 184-140Q174-152 164-142Q160-132 172-130" fill="none" stroke="{gold}" stroke-width="8" stroke-linecap="round"/>'
    return f"<g{rock}>{out}</g>"


# ---- sea and sky -------------------------------------------------------------------

def swell(s, y, w, h, period, height, fill, foam, seconds, back=False):
    """One row of cartoon waves that slides by exactly one wave, so the loop never shows."""
    count = math.ceil(w / period) + 2
    crest_ = f"M{-period} {y}" + f"q{n(period * .5)} {n(height * 2)} {n(period)} 0" * count
    slip = s.at({0: "transform:none", 100: f"transform:translateX({period if back else -period}px)"}, dur=seconds, ease="linear", delay=0)
    shift = -period if back else 0
    return (f'<g transform="translate({shift} 0)"><g{slip}><path d="{crest_}V{h + 20}H{-period}z" fill="{fill}"/>'
            f'<path d="{crest_}" fill="none" stroke="{foam}" stroke-width="3.5" stroke-linejoin="round" opacity=".8"/></g></g>')


def cloud(x, y, k, t, op=1):
    puffs = ((-92, -14, 30), (-56, -38, 42), (-4, -62, 56), (52, -40, 44), (92, -16, 32))
    body = lambda dx, dy, c: "".join(f'<circle cx="{a + dx}" cy="{b + dy}" r="{r}" fill="{c}"/>' for a, b, r in puffs) + f'<path d="M-122 {dy}H124V-20H-122z" fill="{c}"/>'
    return (f'<g transform="translate({n(x)} {n(y)}) scale({k:g})" opacity="{op}"><path d="M-120 0H122Q124-16 92-20H-92Q-124-16-120 0z" fill="{t["shade"]}"/>'
            f'{body(0, 0, t["shade"])}{body(-7, -7, t["cloud"]).replace(f"M-122 -7H124V-20H-122z", "M-116-12H112V-26H-116z")}</g>')


def island(x, y, k, t):
    palm = (f'<path d="M0 0Q14-46 4-92" fill="none" stroke="{INK}" stroke-width="13" stroke-linecap="round"/><path d="M0 0Q14-46 4-92" fill="none" stroke="#9A6233" stroke-width="7" stroke-linecap="round"/>'
            + "".join(f'<path transform="translate(4 -92) rotate({a})" d="M0 0Q26-26 58 4Q28-8 0 0z" fill="{t["leaf"]}" stroke="{INK}" stroke-width="3.500" stroke-linejoin="round"/>' for a in (-150, -178, -100, -55, -10, 28)))
    peak = f'<path d="M-104 0Q-70-60-44-112Q-30-138-8-118Q20-88 34-58Q58-70 72-40L104 0z" fill="{t["isle"]}" stroke="{INK}" stroke-width="4.500" stroke-linejoin="round"/><path d="M-60-80Q-40-60-26-82T4-104Q-14-134-34-126Q-46-116-60-80z" fill="{t["foam"]}" opacity=".85"/>'
    beach = f'<path d="M-140 12Q-110-16 0-14T146 12z" fill="{t["sand"]}" stroke="{INK}" stroke-width="4.500" stroke-linejoin="round"/>'
    chest = (f'<g transform="translate(-52 -8)"><path d="M-22 0V-18Q-22-32 0-32T22-18V0z" fill="#A8622B" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/><path d="M-22-16H22M-10-30V0M10-30V0" stroke="{INK}" stroke-width="3"/><rect x="-5" y="-21" width="10" height="11" rx="2" fill="{STRAW}" stroke="{INK}" stroke-width="2.500"/></g>')
    return f'<g transform="translate({x} {y}) scale({k:g})">{peak}{beach}{chest}<g transform="translate(60 -6)">{palm}</g></g>'


def gull(s, x, y, k, color, wait):
    flap = s.at({(0, 100): "transform:none", 50: "transform:scaleY(.45)"}, dur=2.2, delay=wait)
    return f'<g transform="translate({x} {y}) scale({k:g})"><path d="M-24-7Q-12-18 0 0Q12-18 24-7" fill="none" stroke="{color}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"{flap}/></g>'


def ribbon(x, y, w, h, words, size):
    fold = 26
    return (f'<path d="M{x} {y + 12}H{x + 60}V{y + h + 12}H{x}L{x + 16} {y + h / 2 + 12}zM{x + w} {y + 12}H{x + w - 60}V{y + h + 12}H{x + w}L{x + w - 16} {y + h / 2 + 12}z" fill="#C79F5E" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/>'
            f'<path d="M{x + fold} {y}H{x + w - fold}V{y + h}H{x + fold}z" fill="{PAPER}" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/>'
            + text(words, x + w / 2, y + h / 2 + size * .35, size, INK, "strong", "middle"))


NAME = "Harihara Srinivas T. Full Stack Engineer, AI Systems, Founder."
ROLE = "Full Stack Engineer · AI Systems · Founder"


def scene(t, s, theme, w, h, sea, moon, clouds, land, boat, size, gulls):
    stops = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in zip((0, .42, .8, 1), t["sky"]))
    defs = (f'<linearGradient id="sky" gradientUnits="userSpaceOnUse" x1="0" x2="0" y1="0" y2="{sea + 10}">{stops}</linearGradient><linearGradient id="gold" x2="0" y2="1"><stop stop-color="#FFF0A0"/><stop offset=".5" stop-color="{STRAW}"/><stop offset="1" stop-color="#FF9F1C"/></linearGradient>'
            f'<radialGradient id="halo"><stop stop-color="#FFF3C4" stop-opacity=".75"/><stop offset="1" stop-color="#FFF3C4" stop-opacity="0"/></radialGradient><clipPath id="c"><rect width="{w}" height="{h}" rx="22"/></clipPath>')
    art = f'<path d="M0 0H{w}V{h}H0z" fill="url(#sky)"/>'
    if theme == "dark":
        for i in range(70):
            x, y = (math.sin(i * 12.9898) * 43758.5453) % 1 * w, (math.sin(i * 78.233) * 12543.123) % 1 * sea * .62
            art += f'<circle cx="{n(x)}" cy="{n(y)}" r="{1 + i % 3 * .6:.1f}" fill="#FFF" opacity="{.35 + i % 4 * .15:.2f}"' + (s.at({(0, 100): "opacity:.9", 50: "opacity:.2"}, dur=3 + i % 4, delay=-i % 5) if i % 5 == 0 else "") + "/>"
    mx, my, r = moon
    art += f'<circle cx="{mx}" cy="{my}" r="{r * 2.5:g}" fill="url(#halo)"/><circle cx="{mx}" cy="{my}" r="{r}" fill="{"#FFF1C9" if theme == "dark" else "#FFE066"}"/>'
    if theme == "dark":
        art += "".join(f'<circle cx="{n(mx + a * r)}" cy="{n(my + b * r)}" r="{n(c * r)}" fill="#EBD49B" opacity=".7"/>' for a, b, c in ((-.35, -.3, .2), (.3, .15, .26), (-.2, .45, .13), (.35, -.5, .1)))
    for i, (x, y, k) in enumerate(clouds):
        drift = s.at({(0, 100): "transform:none", 50: f"transform:translateX({26 if i % 2 else -26}px)"}, dur=22 + 4 * i, delay=0)
        art += f"<g{drift}>{cloud(x, y, k, t)}</g>"
    art += "".join(gull(s, x, y, k, INK if theme == "light" else "#E8ECFF", -i * .7) for i, (x, y, k) in enumerate(gulls))
    a, b, c, d = t["sea"]
    art += swell(s, sea, w, h, 90, 7, a, t["foam"], 9) + island(*land, t) + swell(s, sea + 22, w, h, 120, 10, b, t["foam"], 8, True)
    art += f'<g transform="translate({boat[0]} {boat[1]}) scale({size:g})">{ship(s)}</g>'
    art += swell(s, sea + 50, w, h, 150, 13, c, t["foam"], 7) + swell(s, sea + 82, w, h, 200, 15, d, t["foam"], 8, True)
    return defs, art


def hero(theme):
    t, w, h, s = SKIES[theme], 1200, 460, Story(16, 0)
    defs, art = scene(t, s, theme, w, h, 352, (1010, 92, 46), [(590, 330, .85), (1120, 300, .8), (180, 345, 1.05)], (1090, 368, .78), (838, 388), .8,
                      [(640, 92, 1), (690, 128, .7), (560, 60, .6), (1130, 196, .6)])
    words = slab("Harihara", 44, 152, 104, "url(#gold)", rim=.22) + slab("Srinivas T", 44, 274, 88, "url(#gold)", rim=.22)
    return svg(w, h, NAME, f'{motion(s)}<defs>{defs}</defs><g clip-path="url(#c)">{art}{words}{ribbon(34, 318, 560, 50, ROLE, 23)}</g>')


def hero_mobile(theme):
    t, w, h, s = SKIES[theme], 640, 760, Story(16, 0)
    defs, art = scene(t, s, theme, w, h, 636, (540, 384, 40), [(110, 620, .8), (560, 600, .7)], (560, 650, .6), (300, 676), .76,
                      [(92, 380, 1), (150, 420, .7), (440, 350, .6)])
    words = slab("Harihara", w / 2, 116, 106, "url(#gold)", rim=.22, anchor="middle") + slab("Srinivas T", w / 2, 222, 84, "url(#gold)", rim=.22, anchor="middle")
    return svg(w, h, NAME, f'{motion(s)}<defs>{defs}</defs><g clip-path="url(#c)">{art}{words}{ribbon(10, 252, 620, 56, ROLE, 26)}</g>')


def footer(theme):
    """Open water, with the ship crossing it. The top is see-through, so it sits on the page."""
    t, w, h, s = SKIES[theme], 1200, 190, Story(16, 0)
    a, b, c, d = t["sea"]
    cross = s.at({0: "transform:none", 50: "transform:translateX(760px)", (50.01, 50.02): "transform:translateX(-760px)", 100: "transform:none"}, dur=70, ease="linear", delay=0)
    art = (gull(s, 300, 60, .8, t["sea"][0], 0) + gull(s, 356, 84, .55, t["sea"][0], -1) + gull(s, 860, 50, .7, t["sea"][0], -.5)
           + swell(s, 116, w, h, 90, 7, a, t["foam"], 9) + f'<g{cross}><g transform="translate(600 142) scale(.3)">{ship(s)}</g></g>'
           + swell(s, 136, w, h, 120, 10, b, t["foam"], 8, True) + swell(s, 158, w, h, 150, 11, c, t["foam"], 7))
    return svg(w, h, "A small pirate ship crossing the sea", f'{motion(s)}<defs><clipPath id="c"><path d="M0 0H{w}V{h - 22}Q{w} {h} {w - 22} {h}H22Q0 {h} 0 {h - 22}z"/></clipPath></defs><g clip-path="url(#c)">{art}</g>')


def rope():
    """The line between two projects."""
    strands = lambda a, b: "".join(f'<path d="M{x} 27q3-13 15-14" />' for x in range(a, b, 13))
    line = (f'<path d="M12 20H552M648 20H1188" stroke="{INK}" stroke-width="15" stroke-linecap="round"/><path d="M12 20H552M648 20H1188" stroke="#D3A259" stroke-width="10" stroke-linecap="round"/>'
            f'<g fill="none" stroke="#7A4E1F" stroke-width="2.500">{strands(12, 540)}{strands(646, 1176)}</g>')
    return svg(1200, 40, "Rope", line + f'<g transform="translate(600 21) scale(.33)"><circle cy="-4" r="54" fill="#FBF3DF" stroke="{INK}" stroke-width="7"/>{crest()}</g>')


# ---- old paper: the posters and the map ----------------------------------------------

def paper(w, h, seed, rough=5):
    """A sheet with worn edges, a few stains and a darker rim. Needs paper_defs."""
    pts, step = [], 22
    wear = lambda q, k: rough * (1 + noise(q / 31, k, seed)) + rough * .8 * max(0, noise(q / 90, k + 9, seed))
    pts += [(x, wear(x, 1)) for x in range(8, w - 8, step)] + [(w - wear(y, 2), y) for y in range(8, h - 8, step)]
    pts += [(x, h - wear(x, 3)) for x in range(w - 8, 8, -step)] + [(wear(y, 4), y) for y in range(h - 8, 8, -step)]
    d = "M" + "L".join(f"{n(x)} {n(y)}" for x, y in pts) + "z"
    stains = "".join(f'<ellipse cx="{n(w * (.5 + .47 * noise(i * 3.3, 1, seed)))}" cy="{n(h * (.5 + .47 * noise(i * 5.1, 2, seed)))}" rx="{30 + 17 * i}" ry="{22 + 11 * i}" fill="#A8772E" opacity=".08"/>' for i in range(6))
    return f'<clipPath id="pc"><path d="{d}"/></clipPath><g clip-path="url(#pc)"><path d="{d}" fill="{PAPER}"/>{stains}<path d="{d}" fill="none" stroke="#B98A45" stroke-width="26" opacity=".28"/></g><path d="{d}" fill="none" stroke="#6B4420" stroke-width="2.500" stroke-linejoin="round"/>'


def poster(scene_svg, alt, bounty):
    """Hangs a project cover on a wanted poster. bounty: one true thing the project is known for."""
    w, h, brown = 760, 700, "#4A2A12"
    picture = scene_svg.replace('width="760" height="498"', 'x="44" y="134" width="672" height="440"', 1)
    size = min(54, 54 * 640 / measure(bounty, 54, "slab"))
    letters = "WANTED"
    gap = (640 - measure(letters, 96, "slab")) / 5
    x, title = 60, ""
    for c in letters:
        title += f'<g transform="translate({n(x)} 118) scale(1 1.12)">{text(c, 0, 0, 96, brown, "slab")}</g>'
        x += measure(c, 96, "slab") + gap
    return svg(w, h + 18, alt, paper(w, h, len(bounty)) + title + f'<rect x="38" y="128" width="684" height="436" rx="22" fill="{brown}"/>{picture}'
               + f'<g transform="translate(380 {n(632 + size * .3)}) scale(1 1.25)">{text(bounty, 0, 0, size, brown, "slab", "middle")}</g>'
               + "".join(f'<circle cx="{x}" cy="22" r="8" fill="#8C939C" stroke="{INK}" stroke-width="3"/>' for x in (28, 732)))
