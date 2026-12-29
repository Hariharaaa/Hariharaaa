"""The type and labels on the rendered covers. scripts/compose.py sets them over the Blender renders.

Each function returns the jobs for one project: which render, where it goes, and what is written on it.
"""
import json
from pathlib import Path

from draw_brand import CLAIM, THEMES
from svgkit import svg, text

RATE, SECONDS = 15, 7  # the same as in blender/hero.py


def job(name, theme, cut, size, body, renders, quality=88, **more):
    """One finished picture. The hairline round it is the same one every other drawing on the page has."""
    t, (w, h), corner = THEMES[theme], size, round(size[0] / 110)
    frame = f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="{corner - 1}" fill="none" stroke="{t["line"]}" stroke-width="2"/>'
    folder, tail = renders / f"{name}-{cut}-{theme}", "-mobile" if cut == "tall" else ""
    still = folder / "still.png"
    return dict(file=f"{name}-{cut}-{theme}", theme=theme, plate=t["plate"], size=size, corner=corner, type=svg(w, h, name, body + frame), quality=quality,
                layers=[(str(still if still.exists() else folder / "draft.png"), (0, 0, w, h))], out=f"assets/{more.pop('folder', 'projects')}/{name}{tail}-{theme}.webp", **more)


def moving(name, theme, cut, renders):
    frames = [renders / f"{name}-{cut}-{theme}/{i:03}.png" for i in range(RATE * SECONDS)]
    return dict(frames=[str(p) for p in frames]) if all(p.exists() for p in frames) else {}


def hero(theme, renders):
    t = THEMES[theme]
    lift = .022 if t["dark"] else 0
    wide = (text("Harihara", 60, 172, 124, t["ink"], "light", track=-3.8) + text("Srinivas T", 60, 292, 124, t["ink"], "light", track=-3.8)
            + text("AI Systems Engineer", 67, 368, 32, t["ink"]) + text("Full-Stack Developer · Founder", 67, 412, 32, t["mid"])
            + text(CLAIM[0], 67, 536, 32, t["mid"]) + text(CLAIM[1], 67, 580, 32, t["ink"]))
    calm = (f'<linearGradient id="calm" x2="0" y2="1"><stop stop-color="{t["plate"]}" stop-opacity="0"/><stop offset=".55" stop-color="{t["plate"]}" stop-opacity=".9"/><stop offset="1" stop-color="{t["plate"]}"/></linearGradient>'
            '<path fill="url(#calm)" d="M0 960H880V1180H0z"/>')  # quiets the reflections under the last two lines
    tall = (calm + text("Harihara", 44, 184, 174, t["ink"], "light", track=-5.4) + text("Srinivas T", 44, 348, 174, t["ink"], "light", track=-5.4)
            + text("AI Systems Engineer", 54, 432, 44, t["ink"]) + text("Full-Stack Developer · Founder", 54, 490, 44, t["mid"])
            + text(CLAIM[0], 54, 1078, 44, t["mid"]) + text(CLAIM[1], 54, 1136, 44, t["ink"]))
    both = dict(folder="hero", ms=round(1000 / RATE), feather=26, film_quality=50)
    return [job("hero", theme, "wide", (1440, 648), wide, renders, halo=(1050, 300, 430, 330, lift), moves=(620, 12, 806, 624), **both, **moving("hero", theme, "wide", renders)),
            job("hero", theme, "tall", (880, 1180), tall, renders, halo=(440, 720, 420, 330, lift), moves=(12, 506, 856, 528), **both, **moving("hero", theme, "tall", renders))]


def heading(t, word, x, y, size):
    return text(word, x, y, size, t["ink"], "light", track=-size / 36)


def lines(t, x, y, size, step, *words):
    """words: (text, colour, style)"""
    return "".join(text(w, x, y + i * step, size, t[c], style) for i, (w, c, style) in enumerate(words))


def spots(name, cut, theme, size, renders):
    """Where the scene's own points landed in this picture, from blender/lighting.py's on_paper."""
    return {k: (x * size[0], y * size[1]) for k, (x, y) in json.loads((renders / f"{name}-{cut}-{theme}/labels.json").read_text()).items()}


WIDE, TALL = (1600, 760), (880, 1180)


def vantage(theme, renders):
    t, out = THEMES[theme], []
    for cut, size in (("wide", WIDE), ("tall", TALL)):
        at = spots("vantage", cut, theme, size, renders)
        if cut == "wide":
            body = (heading(t, "Vantage", 66, 168, 122) + lines(t, 74, 236, 31, 44, ("SEBI Jury Award", "accent", "strong"), ("Global Fintech Fest 2026", "mid", "text"))
                    + text("12%", 68, 540, 128, t["accent"], "light", track=-3) + lines(t, 74, 600, 31, 43, ("in one bank, held three ways", "ink", "text"), ("100 wires, ₹1,000 each", "mid", "text"), ("Made-up portfolio", "mid", "text")))
            body += "".join(text(f"Fund {'ABC'[f]}", at[f"fund{f}"][0] - 26, at[f"fund{f}"][1] - 2, 28, t["ink"], anchor="end") + text(("₹50,000", "₹30,000", "₹20,000")[f], at[f"fund{f}"][0] - 26, at[f"fund{f}"][1] + 32, 26, t["mid"], anchor="end") for f in range(3))
        else:
            body = (heading(t, "Vantage", 46, 178, 164) + lines(t, 56, 250, 42, 56, ("SEBI Jury Award", "accent", "strong"), ("Global Fintech Fest 2026", "mid", "text"))
                    + text("12%", 48, 1072, 150, t["accent"], "light", track=-4) + lines(t, 352, 1022, 42, 54, ("in one bank,", "ink", "text"), ("held three ways", "ink", "text")) + text("Made-up portfolio of ₹1,00,000", 56, 1134, 36, t["mid"]))
        out.append(job("vantage", theme, cut, size, body, renders, quality=86, halo=(size[0] * (.68 if cut == "wide" else .5), size[1] * .5, size[0] * .3, size[1] * .42, .016 if t["dark"] else 0)))
    return out


def yonder(theme, renders):
    t, out = THEMES[theme], []
    for cut, size in (("wide", WIDE), ("tall", TALL)):
        if cut == "wide":
            body = (heading(t, "Yonder", 66, 168, 122) + lines(t, 74, 236, 31, 44, ("A space game that runs", "mid", "text"), ("in the browser", "mid", "text"))
                    + text("640 billion stars", 71, 540, 58, t["ink"], "light", track=-1.2) + lines(t, 74, 600, 31, 43, ("None of them stored.", "ink", "text"), ("Each is worked out", "mid", "text"), ("from its coordinates.", "mid", "text")))
        else:
            body = (heading(t, "Yonder", 46, 178, 164) + text("A space game in the browser", 56, 250, 42, t["mid"])
                    + text("640 billion stars", 52, 1018, 92, t["ink"], "light", track=-2.2) + lines(t, 56, 1080, 42, 54, ("None of them stored. Each one is", "mid", "text"), ("worked out from its coordinates.", "mid", "text")))
        out.append(job("yonder", theme, cut, size, body, renders, quality=86, bloom=.8))
    return out


CHECKS = ("Orange or red alert", "Landfall within 72 hours", "Confidence of 70 or more")


def levee(theme, renders):
    t, out = THEMES[theme], []
    for cut, size in (("wide", WIDE), ("tall", TALL)):
        at = spots("levee", cut, theme, size, renders)
        numbers = "".join(text(str(i + 1), at[f"check{i}"][0], at[f"check{i}"][1] - 14, 28 if cut == "wide" else 34, t["ink"], "strong", "middle") for i in range(3))
        if cut == "wide":
            body = (heading(t, "LEVee", 66, 168, 122) + lines(t, 74, 236, 31, 44, ("Hurricane Helene, replayed.", "mid", "text"), ("Paid 53 hours before landfall.", "ink", "text"))
                    + "".join(text(str(i + 1), 74, 510 + i * 44, 30, t["accent"], "strong") + text(c, 108, 510 + i * 44, 30, t["ink"]) for i, c in enumerate(CHECKS))
                    + text("Simulated payouts, PayPal sandbox", 74, 688, 28, t["mid"]) + numbers)
        else:
            body = (heading(t, "LEVee", 46, 178, 164) + lines(t, 56, 250, 42, 56, ("Hurricane Helene, replayed.", "mid", "text"), ("Paid 53 hours before landfall.", "ink", "text"))
                    + "".join(text(str(i + 1), 56, 946 + i * 56, 41, t["accent"], "strong") + text(c, 102, 946 + i * 56, 41, t["ink"]) for i, c in enumerate(CHECKS))
                    + text("Simulated payouts, PayPal sandbox", 56, 1134, 36, t["mid"]) + numbers)
        out.append(job("levee", theme, cut, size, body, renders, quality=86, halo=(size[0] * .66, size[1] * .5, size[0] * .36, size[1] * .5, .014 if t["dark"] else 0)))
    return out


SMALL = {"kavrix": ("Kavrix", ("Warns officers as a", "crowd turns dangerous"), "Simulated crowd"), "finotch": ("Finotch", ("The MacBook notch,", "put to work"), "Focus timer and synced lyrics"),
         "dusk": ("Dusk", ("Fit for duty, without", "sharing the scores"), "Made-up record")}


def compact(theme, renders):
    """Three on one plate, and each on its own for the site."""
    t, out = THEMES[theme], []
    shot = lambda name: str(next(p for p in (renders / f"{name}-square-{theme}/still.png", renders / f"{name}-square-{theme}/draft.png") if p.exists()))
    body, layers = "", []
    for i, (name, (label, claim, _)) in enumerate(SMALL.items()):
        x = 533 * i
        body += heading(t, label, x + 48, 112, 78) + lines(t, x + 52, 164, 29, 38, *((c, "mid", "text") for c in claim))
        body += f'<path d="M{x} 0V720" stroke="{t["line"]}" stroke-width="2"/>' if i else ""
        layers.append((shot(name), (x - 12, 172, 556, 556)))
    out.append({**job("compact", theme, "wide", (1600, 720), body, renders, quality=86), "layers": layers})
    body, layers = "", []
    for i, (name, (label, claim, _)) in enumerate(SMALL.items()):
        y = 440 * i
        body += heading(t, label, 48, y + 176, 104) + lines(t, 56, y + 240, 33, 44, *((c, "mid", "text") for c in claim))
        body += f'<path d="M0 {y}H880" stroke="{t["line"]}" stroke-width="2"/>' if i else ""
        layers.append((shot(name), (408, y - 24, 484, 484)))
    out.append({**job("compact", theme, "tall", (880, 1320), body, renders, quality=86), "layers": layers})
    for name, (_, _, note) in SMALL.items():
        out.append({**job(name, theme, "square", (760, 560), text(note, 728, 528, 20, t["mid"], anchor="end"), renders, quality=86), "layers": [(shot(name), (56, -44, 648, 648))]})
    return out


TOP = next(e for e in json.loads((Path(__file__).parent.parent / "data/achievements.json").read_text()) if e.get("top"))
AWARD_WORDS = f"{TOP['status']}: {TOP['event']}, {TOP['host']}, for {TOP['project']}, {TOP['date']}."


def award(theme, renders):
    """The one real award gets a seal of its own. What it says comes from data/achievements.json."""
    t, out = THEMES[theme], []
    shot = str(next(p for p in (renders / f"award-square-{theme}/still.png", renders / f"award-square-{theme}/draft.png") if p.exists()))
    glow = .018 if t["dark"] else 0
    body = (text(TOP["status"], 74, 158, 31, t["accent"], "strong") + heading(t, TOP["event"], 66, 262, 104) + text(TOP["host"], 74, 330, 36, t["mid"]) + text(f"{TOP['project']}, {TOP['date']}", 74, 380, 31, t["ink"]))
    out.append({**job("award", theme, "wide", (1600, 520), body, renders, quality=86, folder="timeline", halo=(1200, 250, 380, 260, glow)), "melt": .14, "layers": [(shot, (900, -62, 640, 640))]})
    body = (text(TOP["status"], 56, 802, 42, t["accent"], "strong") + heading(t, TOP["event"], 47, 912, 112) + text(TOP["host"], 56, 982, 42, t["mid"]) + text(f"{TOP['project']}, {TOP['date']}", 56, 1040, 42, t["ink"]))
    out.append({**job("award", theme, "tall", (880, 1100), body, renders, quality=86, folder="timeline", halo=(440, 370, 360, 330, glow)), "melt": .14, "layers": [(shot, (50, -18, 780, 780))]})
    return out


CLOSING = ("Building something", "where the details matter?")


def closing(theme, renders):
    t = THEMES[theme]
    wide = heading(t, CLOSING[0], 67, 210, 58) + heading(t, CLOSING[1], 67, 282, 58)
    tall = heading(t, CLOSING[0], 48, 122, 74) + heading(t, CLOSING[1], 48, 208, 74)
    return [job("closing", theme, "wide", (1600, 440), wide, renders, quality=86, folder="hero"), job("closing", theme, "tall", (880, 760), tall, renders, quality=86, folder="hero")]


COMPACT_WORDS = ("Three more. Kavrix: a drone over a crowd of small figures, where the most tightly packed ones glow orange. Finotch: a laptop whose notch has opened into a panel with sound bars and a focus timer. "
                 "Dusk: test results sit unreadable under a smoked glass dome, and only a tick and a fingerprint are out in the open.")
def mark(theme, renders):
    """The sculpture on its own, for the site: what stands there until the live one starts, and stays without WebGL 2.
    The size and place match the camera in site/mark.js, so the change from one to the other can't be seen."""
    return [{**job("mark", theme, "wide", (1051, 695), "", renders, quality=88, folder="hero"), "clear": True, "melt": .03, "layers": [(job("hero", theme, "tall", (880, 1180), "", renders)["layers"][0][0], (86, -442, 880, 1180))]}]


COVERS = {"hero": hero, "vantage": vantage, "yonder": yonder, "levee": levee, "compact": compact, "award": award, "closing": closing, "mark": mark}
