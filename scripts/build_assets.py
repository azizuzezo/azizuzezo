#!/usr/bin/env python3
"""Generate the animated SVG assets used by the profile README.

Run from the repo root:  python3 scripts/build_assets.py
Every asset is written in a dark and a light version to assets/.
Edit PROJECTS / PHRASES below and re-run to change the content.
"""
import random
import textwrap
from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).resolve().parent.parent / "assets"
OUT.mkdir(exist_ok=True)

SANS = "-apple-system, 'Segoe UI', Inter, Helvetica, Arial, sans-serif"
MONO = "ui-monospace, 'SF Mono', Menlo, Consolas, 'DejaVu Sans Mono', monospace"

THEMES = {
    "dark": dict(bg1="#0d1117", bg2="#1b1233", text="#f0f6fc", sub="#c9d1d9", muted="#8b949e",
                 card="#161b22", border="#30363d", chip="#21262d", star="#ffffff", term="#0b0f14"),
    "light": dict(bg1="#ffffff", bg2="#f1ecff", text="#1f2328", sub="#424a53", muted="#656d76",
                  card="#ffffff", border="#d0d7de", chip="#eef1f5", star="#7c6cff", term="#0b0f14"),
}

PINK = ("#ff5c7a", "#ff9a5c")
BLUE = ("#7c6cff", "#3fd0ff")
GREEN = ("#22c55e", "#3fd0ff")
AMBER = ("#f59e0b", "#ff5c7a")

PHRASES = [
    "building web apps people actually use.",
    "shipping mobile apps for daily commuters.",
    "automating the boring stuff.",
    "making AI tools that speak Indonesian.",
]

PROJECTS = [
    dict(slug="duacincin-code", title="DuaCincin Code", kind="CLI · npm", icon="term", grad=BLUE,
         desc="A coding agent for your terminal, in Indonesian, with several accounts and automatic switching.",
         tags=["npm i -g duacincin-code"]),
    dict(slug="duacincin", title="Duacincin.id", kind="Web platform", icon="rings", grad=PINK,
         desc="The journey before marriage in one place: digital invitations, RSVP, guest check-in, and wedding planning.",
         tags=["Invitations", "RSVP", "Check-in"]),
    dict(slug="teman-kereta", title="Teman Kereta", kind="Mobile app", icon="train", grad=GREEN,
         desc="A companion for Jabodetabek commuter trains: stops left, routes, fares, and how crowded it is.",
         tags=["Flutter", "Dart"]),
    dict(slug="animated-presence", title="Animated Presence", kind="VS Code extension", icon="play", grad=BLUE,
         desc="An animated Discord Rich Presence for VS Code that shows your language and AI agent.",
         tags=["VS Code", "Discord RPC"]),
    dict(slug="ruangbaru", title="RuangBaru", kind="Web app", icon="kanban", grad=AMBER,
         desc="A workspace for small teams: kanban, calendar, tasks, and reminders.",
         tags=["Next.js", "Kanban"]),
    dict(slug="muter", title="Muter", kind="Playground", icon="loop", grad=PINK,
         desc="My playground for AI tools, tutorials, and experiments.",
         tags=["AI", "Tutorials"]),
]


def grad(id_, c, x2="1", y2="1"):
    return (f'<linearGradient id="{id_}" x1="0" y1="0" x2="{x2}" y2="{y2}">'
            f'<stop offset="0" stop-color="{c[0]}"/><stop offset="1" stop-color="{c[1]}"/></linearGradient>')


def typing_timeline(phrases, type_s=0.07, hold_s=1.8, del_s=0.03, gap_s=0.45):
    """Return (total_seconds, per-phrase list of (t, chars)) for discrete SMIL typing."""
    t, frames = 0.0, []
    for p in phrases:
        steps = []
        for n in range(len(p) + 1):
            steps.append((t, n)); t += type_s
        t += hold_s
        for n in range(len(p) - 1, -1, -1):
            t += del_s; steps.append((t, n))
        t += gap_s
        frames.append(steps)
    return t, frames


def smil_discrete(attr, pairs, total, fmt):
    """pairs: list of (t, value). Builds <animate> with normalised keyTimes."""
    pairs = sorted(pairs)
    if pairs[0][0] > 0:
        pairs.insert(0, (0.0, pairs[0][1]))
    kt = ";".join(f"{min(t / total, 1):.5f}" for t, _ in pairs)
    vals = ";".join(fmt(v) for _, v in pairs)
    return (f'<animate attributeName="{attr}" calcMode="discrete" dur="{total:.2f}s" '
            f'repeatCount="indefinite" keyTimes="{kt}" values="{vals}"/>')


def typing_block(phrases, x, y, size, color, cursor_color, id_prefix, cw_ratio=0.6):
    """Animated typewriter: each phrase is typed, held, deleted, next one starts."""
    cw = size * cw_ratio
    total, frames = typing_timeline(phrases)
    defs, body, cursor_pairs = [], [], []
    for i, (p, steps) in enumerate(zip(phrases, frames)):
        start, end = steps[0][0], steps[-1][0]
        pairs = [(t, n * cw) for t, n in steps]
        pairs = [(0.0, 0)] + pairs if start > 0 else pairs
        anim = smil_discrete("width", pairs, total, lambda v: f"{v:.1f}")
        defs.append(f'<clipPath id="{id_prefix}{i}"><rect x="{x}" y="{y - size}" width="0" '
                    f'height="{size * 1.5}">{anim}</rect></clipPath>')
        body.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" font-family="{MONO}" '
                    f'textLength="{len(p) * cw:.1f}" lengthAdjust="spacingAndGlyphs" '
                    f'clip-path="url(#{id_prefix}{i})">{escape(p)}</text>')
        cursor_pairs += [(t, x + n * cw + 2) for t, n in steps]
    cur_anim = smil_discrete("x", cursor_pairs, total, lambda v: f"{v:.1f}")
    body.append(f'<rect x="{x}" y="{y - size * 0.82:.1f}" width="{size * 0.42:.1f}" height="{size:.1f}" '
                f'rx="2" fill="{cursor_color}">{cur_anim}'
                f'<animate attributeName="opacity" values="1;1;0;0" keyTimes="0;0.5;0.5;1" dur="1s" '
                f'repeatCount="indefinite"/></rect>')
    return "".join(defs), "".join(body)


def hero(theme):
    T = THEMES[theme]
    W, H = 1200, 360
    rnd = random.Random(7)
    stars = []
    for _ in range(38):
        sx, sy = rnd.uniform(20, W - 20), rnd.uniform(15, H - 15)
        r, d, b = rnd.uniform(0.8, 2.0), rnd.uniform(2.5, 6), rnd.uniform(0, 5)
        lo = 0.08 if theme == "light" else 0.15
        stars.append(f'<circle cx="{sx:.0f}" cy="{sy:.0f}" r="{r:.1f}" fill="{T["star"]}" opacity="{lo}">'
                     f'<animate attributeName="opacity" values="{lo};{0.55 if theme == "dark" else 0.35};{lo}" '
                     f'dur="{d:.1f}s" begin="{b:.1f}s" repeatCount="indefinite"/></circle>')
    tdefs, tbody = typing_block(PHRASES, 104, 236, 26, T["sub"], BLUE[1], "ty")
    blob_op = 0.35 if theme == "dark" else 0.22
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Abdul Aziz Setiawan. I turn everyday problems into useful digital products.">
<defs>
{grad("bg", (T["bg1"], T["bg2"]))}{grad("a", PINK)}{grad("b", BLUE)}{grad("u", (PINK[0], BLUE[1]), "1", "0")}
<filter id="blur" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="60"/></filter>
<clipPath id="frame"><rect width="{W}" height="{H}" rx="20"/></clipPath>
{tdefs}
</defs>
<style>
.spin{{animation:spin 14s linear infinite;transform-box:fill-box;transform-origin:center}}
.back{{animation-direction:reverse}}
.float{{animation:float 9s ease-in-out infinite}}
.float2{{animation:float 11s ease-in-out infinite reverse}}
.rise{{animation:rise .9s ease-out both}}
.d1{{animation-delay:.15s}}.d2{{animation-delay:.3s}}.d3{{animation-delay:.45s}}
.grow{{animation:grow 1.4s .5s cubic-bezier(.2,.8,.2,1) both;transform-origin:72px 0}}
.pulse{{animation:pulse 2s ease-out infinite;transform-box:fill-box;transform-origin:center}}
@keyframes spin{{to{{transform:rotate(360deg)}}}}
@keyframes float{{0%,100%{{transform:translate(0,0)}}50%{{transform:translate(40px,-25px)}}}}
@keyframes rise{{from{{opacity:0;transform:translateY(14px)}}to{{opacity:1;transform:none}}}}
@keyframes grow{{from{{transform:scaleX(0)}}to{{transform:scaleX(1)}}}}
@keyframes pulse{{0%{{transform:scale(1);opacity:.6}}100%{{transform:scale(2.6);opacity:0}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>
<g clip-path="url(#frame)">
<rect width="{W}" height="{H}" fill="url(#bg)"/>
<g filter="url(#blur)" opacity="{blob_op}">
<circle class="float" cx="980" cy="90" r="130" fill="{PINK[0]}"/>
<circle class="float2" cx="1080" cy="300" r="120" fill="{BLUE[0]}"/>
</g>
{"".join(stars)}
</g>
<rect width="{W}" height="{H}" rx="20" fill="none" stroke="{T["border"]}"/>
<text class="rise" x="72" y="104" font-size="22" fill="{T["muted"]}" font-family="{SANS}">Hi there, I'm</text>
<text class="rise d1" x="70" y="166" font-size="58" font-weight="700" fill="{T["text"]}" font-family="{SANS}">Abdul Aziz Setiawan</text>
<rect class="grow" x="72" y="184" width="300" height="5" rx="2.5" fill="url(#u)"/>
<text x="72" y="236" font-size="26" fill="{PINK[0]}" font-family="{MONO}" font-weight="700">&gt;</text>
{tbody}
<g class="rise d3">
<rect x="72" y="270" width="356" height="40" rx="20" fill="{T["chip"]}" stroke="{T["border"]}"/>
<circle class="pulse" cx="96" cy="290" r="6" fill="#22c55e"/>
<circle cx="96" cy="290" r="6" fill="#22c55e"/>
<text x="112" y="296" font-size="17" fill="{T["sub"]}" font-family="{SANS}">Now building <tspan font-weight="700" fill="{T["text"]}">DuaCincin Code</tspan></text>
<text x="452" y="296" font-size="17" fill="{T["muted"]}" font-family="{MONO}">Web · Mobile · AI · Automation · Indonesia</text>
</g>
<g fill="none" stroke-width="16" stroke-linecap="round">
<g transform="translate(955 175)"><circle class="spin" r="72" stroke="url(#a)" stroke-dasharray="380 73"/>
<circle r="7" fill="{T["text"]}" stroke="none"><animateMotion dur="6s" repeatCount="indefinite" path="M72,0 A72,72 0 1,1 -72,0 A72,72 0 1,1 72,0"/></circle></g>
<g transform="translate(1041 175)"><circle class="spin back" r="72" stroke="url(#b)" stroke-dasharray="380 73"/>
<circle r="7" fill="{T["text"]}" stroke="none"><animateMotion dur="7s" repeatCount="indefinite" keyPoints="1;0" keyTimes="0;1" calcMode="linear" path="M72,0 A72,72 0 1,1 -72,0 A72,72 0 1,1 72,0"/></circle></g>
</g>
</svg>
'''


def icon(kind, c):
    w = 'fill="none" stroke="#fff" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"'
    if kind == "term":
        return (f'<path d="M-11,-8 L-3,0 L-11,8" {w}/><rect x="0" y="6" width="12" height="3.2" rx="1.6" fill="#fff">'
                f'<animate attributeName="opacity" values="1;1;0;0" keyTimes="0;.5;.5;1" dur="1s" repeatCount="indefinite"/></rect>')
    if kind == "rings":
        return (f'<g {w}><circle cx="-5" cy="0" r="9"/><circle cx="5" cy="0" r="9"/></g>')
    if kind == "train":
        return (f'<g {w}><rect x="-10" y="-13" width="20" height="22" rx="5"/><path d="M-10,-2 H10"/>'
                f'<path d="M-6,14 L-9,18 M6,14 L9,18"/></g><circle cx="-5" cy="4" r="1.8" fill="#fff"/><circle cx="5" cy="4" r="1.8" fill="#fff"/>')
    if kind == "play":
        return '<path d="M-6,-10 L10,0 L-6,10 Z" fill="#fff"/>'
    if kind == "kanban":
        return ''.join(
            f'<rect x="{x}" y="-12" width="6" height="{h}" rx="2" fill="#fff">'
            f'<animate attributeName="height" values="{h};{h2};{h}" dur="3s" begin="{b}s" repeatCount="indefinite"/></rect>'
            for x, h, h2, b in [(-12, 24, 14, 0), (-3, 14, 24, 0.4), (6, 19, 10, 0.8)])
    if kind == "loop":
        return (f'<g><path d="M8,-8 A11,11 0 1,0 11,3" {w}/><path d="M3,-10 L9,-8 L8,-2" {w}/>'
                f'<animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="4s" repeatCount="indefinite"/></g>')
    return ""


def card(p, theme):
    T = THEMES[theme]
    W, H = 600, 230
    g1, g2 = p["grad"]
    lines = textwrap.wrap(p["desc"], 60)[:3]
    desc = "".join(f'<text x="32" y="{124 + i * 25}" font-size="17" fill="{T["sub"]}" font-family="{SANS}">{escape(l)}</text>'
                   for i, l in enumerate(lines))
    chips, cx = [], 32
    for t in p["tags"]:
        mono = t.startswith("npm ")
        cw = len(t) * (8.4 if mono else 7.6) + 24
        chips.append(f'<rect x="{cx}" y="{H - 52}" width="{cw:.0f}" height="28" rx="14" fill="{T["chip"]}" stroke="{T["border"]}"/>'
                     f'<text x="{cx + 12}" y="{H - 33}" font-size="14" fill="{T["muted"]}" '
                     f'font-family="{MONO if mono else SANS}">{escape(t)}</text>')
        cx += cw + 8
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{escape(p["title"])}: {escape(p["desc"])}">
<defs>{grad("g", (g1, g2))}<linearGradient id="run" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{g1}"/><stop offset="1" stop-color="{g2}"/></linearGradient></defs>
<style>
.in{{animation:in .8s ease-out both}}
.arrow{{animation:nudge 2.4s ease-in-out infinite}}
.glow{{animation:glow 3s ease-in-out infinite;transform-box:fill-box;transform-origin:center}}
@keyframes in{{from{{opacity:0;transform:translateY(10px)}}to{{opacity:1;transform:none}}}}
@keyframes nudge{{0%,100%{{transform:translate(0,0)}}50%{{transform:translate(4px,-4px)}}}}
@keyframes glow{{0%,100%{{opacity:.25;transform:scale(1)}}50%{{opacity:.45;transform:scale(1.12)}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="18" fill="{T["card"]}" stroke="{T["border"]}" stroke-width="1.5"/>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="18" fill="none" stroke="url(#run)" stroke-width="3" pathLength="1000" stroke-dasharray="140 860" stroke-linecap="round">
<animate attributeName="stroke-dashoffset" from="1000" to="0" dur="5s" repeatCount="indefinite"/></rect>
<g class="in">
<g transform="translate(60 62)"><circle class="glow" r="31" fill="{g1}"/><rect x="-26" y="-26" width="52" height="52" rx="14" fill="url(#g)"/>{icon(p["icon"], p["grad"])}</g>
<text x="104" y="58" font-size="26" font-weight="700" fill="{T["text"]}" font-family="{SANS}">{escape(p["title"])}</text>
<text x="104" y="84" font-size="15" fill="{T["muted"]}" font-family="{SANS}">{escape(p["kind"])}</text>
<g class="arrow"><path d="M548,48 L566,30 M554,30 H566 V42" fill="none" stroke="{T["muted"]}" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/></g>
{desc}
{"".join(chips)}
</g>
</svg>
'''


def terminal():
    W, H = 900, 330
    x0, size = 28, 17
    cw = size * 0.6
    rows = [  # (kind, text, color)
        ("type", "npm i -g duacincin-code", "#e6edf3"),
        ("out", "added 1 package in 3s", "#8b949e"),
        ("type", "dccode", "#e6edf3"),
        ("out", "◆ DuaCincin Code", BLUE[1]),
        ("out", "  Halo! Mau bikin apa hari ini?", "#c9d1d9"),
        ("type", "bikinin landing page buat toko kopi", "#e6edf3"),
        ("out", "  ⠿ lagi baca struktur project…", "#8b949e"),
        ("out", "  ↻ kuota akun 1 habis, pindah ke akun 2 otomatis", "#f59e0b"),
        ("out", "  ✓ 4 file dibuat, landing page siap dicek", "#22c55e"),
    ]
    t, plan = 0.6, []
    for kind, text, col in rows:
        if kind == "type":
            plan.append((t, kind, text, col)); t += len(text) * 0.06 + 0.5
        else:
            t += 0.35; plan.append((t, kind, text, col))
    total = t + 3.0
    defs, body = [], []
    y = 84
    for i, (start, kind, text, col) in enumerate(plan):
        prompt = ""
        if kind == "type":
            prompt = (f'<text x="{x0}" y="{y}" font-size="{size}" fill="{PINK[0]}" font-family="{MONO}" '
                      f'font-weight="700">{"$" if i < 4 else "&gt;"}</text>')
            tx = x0 + 2 * cw
            pairs = [(0.0, 0)] + [(start + n * 0.06, n * cw) for n in range(len(text) + 1)] + [(total - 0.01, 0)]
            defs.append(f'<clipPath id="c{i}"><rect x="{tx}" y="{y - size}" width="0" height="{size * 1.6}">'
                        f'{smil_discrete("width", pairs, total, lambda v: f"{v:.1f}")}</rect></clipPath>')
            line = (f'<text x="{tx}" y="{y}" font-size="{size}" fill="{col}" font-family="{MONO}" '
                    f'textLength="{len(text) * cw:.1f}" lengthAdjust="spacingAndGlyphs" clip-path="url(#c{i})">{escape(text)}</text>')
        else:
            line = f'<text x="{x0}" y="{y}" font-size="{size}" fill="{col}" font-family="{MONO}" xml:space="preserve">{escape(text)}</text>'
        vis = smil_discrete("opacity", [(0.0, 0), (start, 1), (total - 0.01, 0)], total, str)
        body.append(f'<g opacity="0">{vis}{prompt}{line}</g>')
        y += 27
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Terminal demo: installing and running DuaCincin Code">
<defs>{"".join(defs)}</defs>
<rect width="{W}" height="{H}" rx="14" fill="{THEMES["dark"]["term"]}" stroke="#30363d"/>
<rect width="{W}" height="40" rx="14" fill="#161b22"/><rect y="26" width="{W}" height="14" fill="#161b22"/>
<circle cx="24" cy="20" r="6.5" fill="#ff5f57"/><circle cx="46" cy="20" r="6.5" fill="#febc2e"/><circle cx="68" cy="20" r="6.5" fill="#28c840"/>
<text x="{W / 2}" y="25" font-size="14" fill="#8b949e" text-anchor="middle" font-family="{SANS}">aziz@cachyos: ~/toko-kopi</text>
{"".join(body)}
</svg>
'''


def divider(theme):
    T = THEMES[theme]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="24" viewBox="0 0 1200 24" role="img" aria-label="">
<defs><linearGradient id="s" x1="0" y1="0" x2="1" y2="0" gradientUnits="objectBoundingBox">
<stop offset="0" stop-color="{T["border"]}"/><stop offset=".45" stop-color="{PINK[0]}"/><stop offset=".55" stop-color="{BLUE[1]}"/><stop offset="1" stop-color="{T["border"]}"/>
<animateTransform attributeName="gradientTransform" type="translate" values="-1 0;1 0" dur="4s" repeatCount="indefinite"/></linearGradient></defs>
<rect x="0" y="11" width="1200" height="2" rx="1" fill="{T["border"]}"/>
<rect x="0" y="11" width="1200" height="2" rx="1" fill="url(#s)"/>
<g transform="translate(600 12)" fill="none" stroke-width="2.4"><circle cx="-5" r="7" stroke="{PINK[0]}"/><circle cx="5" r="7" stroke="{BLUE[1]}"/></g>
</svg>
'''


def main():
    for theme in THEMES:
        (OUT / f"hero-{theme}.svg").write_text(hero(theme))
        (OUT / f"divider-{theme}.svg").write_text(divider(theme))
        for p in PROJECTS:
            (OUT / f"card-{p['slug']}-{theme}.svg").write_text(card(p, theme))
    (OUT / "terminal.svg").write_text(terminal())
    print("wrote", len(list(OUT.glob("*.svg"))), "svg files to", OUT)


if __name__ == "__main__":
    main()
