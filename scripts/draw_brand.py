"""The colours, the buttons and the stack panels."""
import json
from pathlib import Path

from draw_sea import INK
from svgkit import measure, n, svg, text

THEMES = {
    "dark": dict(bg="#0D1117", ink="#F0F6FC", dim="#8B949E", line="#30363D", gold="#F59E0B", red="#F4574B"),
    "light": dict(bg="#FFFFFF", ink="#1F2328", dim="#59636E", line="#D1D9E0", gold="#B45309", red="#C81E1E"),
}


# ---- buttons ---------------------------------------------------------------------------

GLYPH = {  # 24x24 line icons, drawn for this page
    "wheel": '<circle cx="12" cy="12" r="6.500"/><circle cx="12" cy="12" r="2"/><path d="M12 1.500V10M12 14v8.500M1.500 12H10M14 12h8.500M4.600 4.600l6 6M13.400 13.400l6 6M19.400 4.600l-6 6M10.600 13.400l-6 6"/>',
    "chest": '<path d="M3 20V10.500Q3 5 8 5h8q5 0 5 5.500V20zM3 12h7M14 12h7M7 5.200V20M17 5.200V20"/><rect x="10" y="10" width="4" height="4.500" rx="1"/>',
    "map": '<path d="M3 6l6-2.500 6 2.500 6-2.500V18l-6 2.500L9 18l-6 2.500zM6 14.500l1.500-1.500M10.500 12l1.500.500"/><path d="M15.500 9.500l3 3M18.500 9.500l-3 3"/>',
    "bottle": '<path d="M9 2.500h6M10 2.500v4.500Q6.500 9 6.500 13v6q0 2.500 2.500 2.500h6q2.500 0 2.500-2.500v-6Q17.500 9 14 7V2.500"/><path d="M9.500 12.500h5v5.500h-5zM11 14.500h2"/>',
}
BUTTONS = {"yonder": ("wheel", "Play Yonder"), "vantage": ("chest", "Explore Vantage"),
           "portfolio": ("map", "View Portfolio"), "contact": ("bottle", "Contact Me")}


def button(theme, icon, words):
    """A nailed-up wooden sign."""
    w, h, cream = 296, 76, "#FFF3D6"
    wood, grain = ("#7A4620", "#5C3213") if theme == "dark" else ("#94582A", "#7A4620")
    x = 60
    body = (f'<path d="M7 5L289 3L293 20L289 38L293 57L288 72L8 73L3 56L7 39L3 21z" fill="{wood}" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/>'
            f'<path d="M8 27Q90 21 160 28T290 25M8 52Q70 57 150 51T290 54" fill="none" stroke="{grain}" stroke-width="2.500"/>'
            + "".join(f'<circle cx="{a}" cy="{b}" r="2.800" fill="{INK}"/>' for a in (13, 283) for b in (13, 63))
            + f'<g transform="translate(21 23) scale(1.25)" fill="none" stroke="#FFD54A" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{GLYPH[icon]}</g>'
            + text(words, x, 47, 25, cream, "strong"))
    ax = x + measure(words, 25, "strong") + 10
    body += f'<path d="M{n(ax)} 45l11-11m-9 0h9v9" fill="none" stroke="#FFD54A" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>'
    return svg(w, h, words, body)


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
    fill, rim = ("#1B130C", "#6B4420") if theme == "dark" else ("#FBF1D9", "#C79F5E")
    body = (f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="10" fill="{fill}" stroke="{rim}" stroke-width="2"/>'
            + text(title, 18, 28, 14, t["gold"], "slab"))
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


