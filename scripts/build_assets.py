#!/usr/bin/env python3
"""Generate the glassmorphism SVG assets used by the profile README.

    python scripts/build_assets.py

Every asset is written twice: <name>.svg (dark) and <name>-light.svg (light).
To change the palette, edit ACCENTS (and optionally BASE) and re-run.
No third-party packages are needed.
"""
from __future__ import annotations

import random
import textwrap
from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).resolve().parent.parent / "assets"

# ── Palette ─────────────────────────────────────────────────────────────
# Dark accents glow on deep space; light accents are deeper shades so text
# keeps contrast on a pale background.
ACCENTS = {
    "dark": {"cyan": "#00E5FF", "violet": "#8B5CF6", "pink": "#EC4899"},
    "light": {"cyan": "#0891B2", "violet": "#7C3AED", "pink": "#DB2777"},
}

BASE = {
    "dark": {
        "bg0": "#0A0E1A", "bg1": "#111827", "text": "#E5E7EB", "muted": "#9CA3AF",
        "faint": "#4B5563", "glass_top": 0.10, "glass_bot": 0.03, "stroke": "#FFFFFF",
        "stroke_op": 0.16, "rim_op": 0.45, "shadow": "#000000", "shadow_op": 0.45,
        "blob_op": 0.55, "trace_op": 0.22, "chip": "#0F1629", "ok": "#22C55E",
        "tint_op": 0.35,
    },
    "light": {
        "bg0": "#F8FAFF", "bg1": "#EEF2FF", "text": "#0F172A", "muted": "#475569",
        "faint": "#CBD5E1", "glass_top": 0.80, "glass_bot": 0.50, "stroke": "#0F172A",
        "stroke_op": 0.10, "rim_op": 1.0, "shadow": "#334155", "shadow_op": 0.14,
        "blob_op": 0.32, "trace_op": 0.18, "chip": "#FFFFFF", "ok": "#16A34A",
        "tint_op": 0.20,
    },
}

MONO = "'JetBrains Mono','Fira Code',SFMono-Regular,Consolas,'Liberation Mono',Menlo,monospace"
SANS = "'Space Grotesk',Inter,'Segoe UI',Roboto,Helvetica,Arial,sans-serif"
DISP = "Orbitron,'Space Grotesk',Inter,'Segoe UI',Roboto,Helvetica,Arial,sans-serif"
LIGHTS = ("#FF5F57", "#FEBC2E", "#28C840")


def theme(mode: str) -> dict:
    return {**BASE[mode], **ACCENTS[mode], "mode": mode}


# ── Building blocks ─────────────────────────────────────────────────────
def svg_open(w: int, h: int, title: str, desc: str) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="100%" viewBox="0 0 {w} {h}" '
        f'role="img" aria-labelledby="t d"><title id="t">{escape(title)}</title>'
        f'<desc id="d">{escape(desc)}</desc>'
        f"<style>.mono{{font-family:{MONO}}}.sans{{font-family:{SANS}}}"
        f".disp{{font-family:{DISP}}}text{{white-space:pre}}</style>"
    )


def defs(t: dict, blur: int = 48, extra: str = "") -> str:
    c, v, p = t["cyan"], t["violet"], t["pink"]
    return f"""<defs>
<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{t['bg0']}"/><stop offset="1" stop-color="{t['bg1']}"/></linearGradient>
<linearGradient id="glass" x1="0" y1="0" x2="0.35" y2="1"><stop offset="0" stop-color="#FFFFFF" stop-opacity="{t['glass_top']}"/><stop offset="1" stop-color="#FFFFFF" stop-opacity="{t['glass_bot']}"/></linearGradient>
<linearGradient id="rim" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFFFFF" stop-opacity="{t['rim_op']}"/><stop offset="0.3" stop-color="#FFFFFF" stop-opacity="0"/></linearGradient>
<linearGradient id="accent" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{c}"/><stop offset="0.5" stop-color="{v}"/><stop offset="1" stop-color="{p}"/></linearGradient>
<linearGradient id="accentFade" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{c}" stop-opacity="0"/><stop offset="0.2" stop-color="{c}"/><stop offset="0.5" stop-color="{v}"/><stop offset="0.8" stop-color="{p}"/><stop offset="1" stop-color="{p}" stop-opacity="0"/></linearGradient>
<radialGradient id="fadeR" cx="0.5" cy="0.5" r="0.5"><stop offset="0.6" stop-color="#FFFFFF"/><stop offset="1" stop-color="#000000"/></radialGradient>
<mask id="edge" maskContentUnits="objectBoundingBox"><rect width="1" height="1" fill="url(#fadeR)"/></mask>
<filter id="blur" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="{blur}"/></filter>
<filter id="frost" x="-5%" y="-5%" width="110%" height="110%"><feGaussianBlur stdDeviation="9"/></filter>
<filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="3" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<filter id="shadow" x="-20%" y="-20%" width="140%" height="170%"><feDropShadow dx="0" dy="14" stdDeviation="18" flood-color="{t['shadow']}" flood-opacity="{t['shadow_op']}"/></filter>
{extra}</defs>"""


def blobs(t: dict, spots: list[tuple]) -> str:
    """spots: (cx, cy, r, accent_key, drift, seconds)."""
    out = []
    for cx, cy, r, key, dx, dur in spots:
        out.append(
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{t[key]}" opacity="{t["blob_op"]}">'
            f'<animate attributeName="cx" values="{cx};{cx + dx};{cx}" dur="{dur}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="{t["blob_op"]};{t["blob_op"] * 0.6:.2f};{t["blob_op"]}" dur="{dur * 0.7:.1f}s" repeatCount="indefinite"/></circle>'
        )
    return f'<g filter="url(#blur)">{"".join(out)}</g>'


def traces(t: dict, w: int, h: int, seed: int, n: int, pulses: int = 4) -> str:
    """Orthogonal/45° PCB-style traces with a few travelling signal pulses."""
    rng = random.Random(seed)
    keys = ("cyan", "violet", "pink")
    body, glow = [], []
    for i in range(n):
        x, y = rng.randrange(0, w, 20), rng.randrange(0, h, 20)
        pts, direction = [(x, y)], rng.choice((-1, 1))
        for _ in range(rng.randint(2, 4)):
            if rng.random() < 0.55:
                x += direction * rng.randrange(40, 200, 20)
            else:
                dy = rng.choice((-1, 1)) * rng.randrange(20, 80, 20)
                x += direction * abs(dy)
                y += dy
            pts.append((x, y))
        d = "M" + " L".join(f"{a} {b}" for a, b in pts)
        col = t[keys[i % 3]]
        body.append(f'<path d="{d}" stroke="{col}"/>')
        (sx, sy), (ex, ey) = pts[0], pts[-1]
        body.append(f'<circle cx="{sx}" cy="{sy}" r="2.6" fill="{col}" stroke="none"/>')
        body.append(f'<circle cx="{ex}" cy="{ey}" r="3.4" fill="none" stroke="{col}"/>')
        if i < pulses:
            dur = 3.5 + i * 0.9
            glow.append(
                f'<path d="{d}" stroke="{col}" pathLength="1000" stroke-dasharray="60 1000" stroke-width="2.2">'
                f'<animate attributeName="stroke-dashoffset" values="60;-1000" dur="{dur:.1f}s" '
                f'begin="{i * 0.7:.1f}s" repeatCount="indefinite"/></path>'
            )
    return (
        f'<g fill="none" stroke-width="1.2" stroke-linecap="round" stroke-linejoin="round" '
        f'opacity="{t["trace_op"]}">{"".join(body)}</g>'
        f'<g fill="none" stroke-linecap="round" filter="url(#glow)" opacity="0.9">{"".join(glow)}</g>'
    )


def glass(t: dict, x, y, w, h, r, pid: str, scene: str | None = "scene") -> str:
    """Frosted panel: blurred copy of the scene clipped to the panel + translucent fill + rim light."""
    frost = (
        f'<g clip-path="url(#{pid})"><use href="#{scene}" filter="url(#frost)"/></g>' if scene else ""
    )
    return (
        f'<clipPath id="{pid}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}"/></clipPath>'
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{t["bg1"]}" '
        f'fill-opacity="{t["tint_op"]}" filter="url(#shadow)"/>'
        f"{frost}"
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="url(#glass)" '
        f'stroke="{t["stroke"]}" stroke-opacity="{t["stroke_op"]}"/>'
        f'<rect x="{x + 1}" y="{y + 1}" width="{w - 2}" height="{h - 2}" rx="{r - 1}" fill="none" '
        f'stroke="url(#rim)" stroke-width="1.2"/>'
    )


def mini_glass(t: dict, x, y, w, h, r) -> str:
    return (
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="url(#glass)" '
        f'stroke="{t["stroke"]}" stroke-opacity="{t["stroke_op"]}"/>'
    )


def traffic_lights(x: int, y: int) -> str:
    return "".join(
        f'<circle cx="{x + i * 22}" cy="{y}" r="6.5" fill="{c}"/>' for i, c in enumerate(LIGHTS)
    )


def chip(t: dict, cx, cy, s, label: str, sub: str = "", pins: int = 6, pulse: bool = True) -> str:
    """A CPU package with pins, a glowing die and a label."""
    h, out = s / 2, []
    pin_len, pin_w = s * 0.12, max(2.0, s * 0.035)
    for i in range(pins):
        off = -h + s * (i + 0.5) / pins
        col = t["cyan"] if i % 2 == 0 else t["violet"]
        out += [
            f'<rect x="{cx + off - pin_w / 2:.1f}" y="{cy - h - pin_len:.1f}" width="{pin_w:.1f}" height="{pin_len:.1f}" rx="1" fill="{col}"/>',
            f'<rect x="{cx + off - pin_w / 2:.1f}" y="{cy + h:.1f}" width="{pin_w:.1f}" height="{pin_len:.1f}" rx="1" fill="{col}"/>',
            f'<rect x="{cx - h - pin_len:.1f}" y="{cy + off - pin_w / 2:.1f}" width="{pin_len:.1f}" height="{pin_w:.1f}" rx="1" fill="{col}"/>',
            f'<rect x="{cx + h:.1f}" y="{cy + off - pin_w / 2:.1f}" width="{pin_len:.1f}" height="{pin_w:.1f}" rx="1" fill="{col}"/>',
        ]
    die = s * 0.56
    glow = ""
    if pulse:
        glow = (
            f'<circle cx="{cx}" cy="{cy}" r="{s * 0.42:.1f}" fill="{t["cyan"]}" opacity="0.35" filter="url(#blur)">'
            f'<animate attributeName="opacity" values="0.15;0.45;0.15" dur="3.2s" repeatCount="indefinite"/></circle>'
        )
    fs = max(8, s * 0.13)
    label_y = cy + (fs * 0.35 if not sub else -fs * 0.15)
    sub_svg = (
        f'<text x="{cx}" y="{cy + fs * 1.15:.1f}" text-anchor="middle" class="mono" font-size="{fs * 0.72:.1f}" fill="{t["muted"]}">{escape(sub)}</text>'
        if sub else ""
    )
    return (
        f"<g>{glow}{''.join(out)}"
        f'<rect x="{cx - h}" y="{cy - h}" width="{s}" height="{s}" rx="{s * 0.13:.1f}" fill="{t["chip"]}" '
        f'stroke="{t["cyan"]}" stroke-opacity="0.65" stroke-width="1.4"/>'
        f'<rect x="{cx - die / 2:.1f}" y="{cy - die / 2:.1f}" width="{die:.1f}" height="{die:.1f}" rx="{s * 0.07:.1f}" '
        f'fill="url(#accent)" fill-opacity="0.18" stroke="url(#accent)" stroke-width="1.2"/>'
        f'<text x="{cx}" y="{label_y:.1f}" text-anchor="middle" class="mono" font-size="{fs:.1f}" '
        f'font-weight="700" fill="{t["text"]}">{escape(label)}</text>{sub_svg}</g>'
    )


def spans(parts: list[tuple[str, str]], t: dict) -> str:
    """parts: (text, colour key or literal colour)."""
    return "".join(
        f'<tspan fill="{t.get(k, k)}">{escape(s)}</tspan>' for s, k in parts
    )


def typing(t: dict, phrases: list[str], x: float, y: float, size: int, char_w: float, uid: str = "ty") -> str:
    """Rotating type-and-erase lines. textLength pins each glyph to char_w so the cursor tracks exactly."""
    type_dt, hold, erase_dt, gap = 0.055, 2.3, 0.022, 0.35
    clips, texts, anims, cursor_anims = [], [], [], []
    n = len(phrases)
    for i, phrase in enumerate(phrases):
        full = len(phrase) * char_w
        events, tm = [], 0.0
        for k in range(len(phrase) + 1):
            events.append((tm, k * char_w))
            tm += type_dt
        tm += hold
        for k in range(len(phrase) - 1, -1, -1):
            events.append((tm, k * char_w))
            tm += erase_dt
        dur = tm + gap
        kt = ";".join(f"{e[0] / dur:.4f}" for e in events)
        widths = ";".join(f"{e[1]:.1f}" for e in events)
        xs = ";".join(f"{x + e[1]:.1f}" for e in events)
        begin = f"0s;{uid}{n - 1}.end" if i == 0 else f"{uid}{i - 1}.end"
        base_w = f"{full:.1f}" if i == 0 else "0"
        clips.append(
            f'<clipPath id="{uid}c{i}"><rect x="{x}" y="{y - size}" width="{base_w}" height="{size * 1.5}">'
            f'<animate id="{uid}{i}" attributeName="width" values="{widths}" keyTimes="{kt}" '
            f'calcMode="discrete" dur="{dur:.2f}s" begin="{begin}" fill="freeze"/></rect></clipPath>'
        )
        texts.append(
            f'<text x="{x}" y="{y}" class="mono" font-size="{size}" fill="{t["text"]}" '
            f'textLength="{full:.1f}" lengthAdjust="spacing" clip-path="url(#{uid}c{i})">{escape(phrase)}</text>'
        )
        cursor_anims.append(
            f'<animate attributeName="x" values="{xs}" keyTimes="{kt}" calcMode="discrete" '
            f'dur="{dur:.2f}s" begin="{uid}{i}.begin" fill="freeze"/>'
        )
    first_end = x + len(phrases[0]) * char_w
    cursor = (
        f'<rect x="{first_end + 2:.1f}" y="{y - size * 0.85:.1f}" width="{size * 0.5:.1f}" height="{size * 1.05:.1f}" '
        f'rx="1.5" fill="{t["cyan"]}">{"".join(cursor_anims)}'
        f'<animate attributeName="opacity" values="1;1;0;0" keyTimes="0;0.5;0.5;1" dur="1s" repeatCount="indefinite"/></rect>'
    )
    return "".join(clips) + "".join(texts) + cursor


def fade_in(i: int, step: float = 0.18, start: float = 0.3) -> str:
    """Line reveal that leaves the content visible if SMIL is unsupported."""
    delay = start + i * step
    dur = delay + 0.35
    return (
        f'<animate attributeName="opacity" values="0;0;1" keyTimes="0;{delay / dur:.3f};1" '
        f'dur="{dur:.2f}s" fill="freeze"/>'
    )


def blink(dur: float = 1.0) -> str:
    return (
        f'<animate attributeName="opacity" values="1;1;0;0" keyTimes="0;0.5;0.5;1" '
        f'dur="{dur}s" repeatCount="indefinite"/>'
    )


# ── Assets ──────────────────────────────────────────────────────────────
def hero(t: dict) -> str:
    W, H = 1200, 440
    scene = (
        f'<g id="scene">{blobs(t, [(230, 120, 150, "violet", 60, 16), (980, 330, 170, "cyan", -70, 18), (640, 420, 130, "pink", 50, 14)])}'
        f"{traces(t, W, H, seed=7, n=26, pulses=5)}</g>"
    )
    p = (60, 50, 1080, 340, 24)
    x0 = p[0]
    lines = "".join(
        f'<text x="{x0 + 34}" y="{150 + i * 32}" class="mono" font-size="13" fill="{t["faint"]}" text-anchor="end">{i + 1:02d}</text>'
        for i in range(7)
    )
    tabs = (
        f'<rect x="{x0 + 108}" y="68" width="150" height="28" rx="8" fill="#FFFFFF" fill-opacity="{0.08 if t["mode"] == "dark" else 0.9}" '
        f'stroke="{t["stroke"]}" stroke-opacity="{t["stroke_op"]}"/>'
        f'<circle cx="{x0 + 124}" cy="82" r="4" fill="{t["cyan"]}"/>'
        f'<text x="{x0 + 136}" y="87" class="mono" font-size="13" fill="{t["text"]}">pream.tsx</text>'
        f'<text x="{x0 + 278}" y="87" class="mono" font-size="13" fill="{t["muted"]}">README.md</text>'
        f'<text x="{x0 + 378}" y="87" class="mono" font-size="13" fill="{t["muted"]}">studio.config</text>'
        f'<text x="{x0 + p[2] - 28}" y="87" class="mono" font-size="13" fill="{t["muted"]}" text-anchor="end">studio://preamshah</text>'
    )
    sep = f'<line x1="{x0}" y1="110" x2="{x0 + p[2]}" y2="110" stroke="{t["stroke"]}" stroke-opacity="{t["stroke_op"]}"/>'
    sep2 = f'<line x1="{x0}" y1="356" x2="{x0 + p[2]}" y2="356" stroke="{t["stroke"]}" stroke-opacity="{t["stroke_op"]}"/>'
    body = (
        f'<text x="{x0 + 60}" y="152" class="mono" font-size="16">{spans([("// ", "muted"), ("hello, world", "muted"), (" — ", "muted"), ("I am", "muted")], t)}</text>'
        f'<text x="{x0 + 58}" y="228" class="disp" font-size="70" font-weight="800" letter-spacing="4" fill="url(#accent)" filter="url(#glow)">PREAM SHAH</text>'
        f'<text x="{x0 + 60}" y="274" class="sans" font-size="21" font-weight="500" fill="{t["text"]}">'
        f'Computer Engineer  <tspan fill="{t["cyan"]}">·</tspan>  Full-Stack Developer  <tspan fill="{t["pink"]}">·</tspan>  Founder, Saptari Post</text>'
        f'<text x="{x0 + 60}" y="326" class="mono" font-size="20" fill="{t["cyan"]}">❯</text>'
        + typing(
            t,
            [
                "building secure, scalable web systems",
                "php · laravel · react · node.js · mysql",
                "security by design. performance by default.",
                "from idea to production-ready software",
            ],
            x=x0 + 86, y=326, size=20, char_w=12,
        )
    )
    status = (
        f'<text x="{x0 + 28}" y="378" class="mono" font-size="12" fill="{t["muted"]}">'
        f'⎇ main   ◇ 0 errors   UTF-8   TypeScript</text>'
        f'<circle cx="{x0 + p[2] - 120}" cy="374" r="4" fill="{t["ok"]}">{blink(2)}</circle>'
        f'<text x="{x0 + p[2] - 28}" y="378" class="mono" font-size="12" fill="{t["muted"]}" text-anchor="end">online · Ln 4</text>'
    )
    cpu = chip(t, 975, 232, 118, "PS-01", "core")
    cpu_traces = "".join(
        f'<path d="M{975 + 59 + 14} {232 + dy} H{1100}" stroke="{t[k]}" stroke-width="1.4" fill="none" opacity="0.6" '
        f'pathLength="100" stroke-dasharray="14 100"><animate attributeName="stroke-dashoffset" values="14;-100" dur="{d}s" repeatCount="indefinite"/></path>'
        f'<path d="M{975 - 59 - 14} {232 + dy} H{850}" stroke="{t[k]}" stroke-width="1.4" fill="none" opacity="0.6" '
        f'pathLength="100" stroke-dasharray="14 100"><animate attributeName="stroke-dashoffset" values="-100;14" dur="{d}s" repeatCount="indefinite"/></path>'
        for dy, k, d in ((-29, "cyan", 2.4), (0, "violet", 3.1), (29, "pink", 2.7))
    )
    hexes = " ".join(f"0x{v:02X}" for v in random.Random(3).sample(range(256), 40))
    hex_stream = (
        f'<g clip-path="url(#hexclip)"><clipPath id="hexclip"><rect x="840" y="312" width="270" height="26"/></clipPath>'
        f'<text x="840" y="330" class="mono" font-size="11" fill="{t["violet"]}" opacity="0.55">{hexes}'
        f'<animateTransform attributeName="transform" type="translate" values="0 0;-1200 0" dur="40s" repeatCount="indefinite"/></text></g>'
    )
    return (
        svg_open(W, H, "Pream Shah — Computer Engineer and Full-Stack Developer",
                 "Glass IDE panel with name, title, typing animation and a CPU chip over a circuit-board background.")
        + defs(t, blur=60)
        + f'<rect width="{W}" height="{H}" rx="28" fill="url(#bg)"/>'
        + f'<clipPath id="frame"><rect width="{W}" height="{H}" rx="28"/></clipPath><g clip-path="url(#frame)">'
        + scene + glass(t, *p, pid="panel")
        + traffic_lights(x0 + 28, 82) + tabs + sep + lines + body + sep2 + status
        + cpu_traces + cpu + hex_stream
        + "</g></svg>"
    )


def about(t: dict) -> str:
    W, H = 1000, 520
    scene = (
        f'<g mask="url(#edge)"><g id="scene">{blobs(t, [(160, 160, 120, "cyan", 40, 15), (860, 380, 140, "violet", -50, 17), (520, 470, 90, "pink", 30, 13)])}'
        f"{traces(t, W, H, seed=21, n=14, pulses=0)}</g></g>"
    )
    p = (40, 30, 920, 460, 20)
    k, s, m, c = "violet", "pink", "muted", "cyan"
    rows = [
        [("$ ", c), ("whoami", "text")],
        [("pream-shah", "text"), ("  // computer engineer · full-stack developer", m)],
        [],
        [("$ ", c), ("cat ", "text"), ("profile.json", s)],
        [("{", m)],
        [("  \"role\"", k), (":      ", m), ("\"Full-Stack Developer & Software Engineer\"", s), (",", m)],
        [("  \"building\"", k), (":  ", m), ("\"Saptari Post — news platform & editorial CMS\"", s), (",", m)],
        [("  \"focus\"", k), (":     [", m), ("\"web apps\"", s), (", ", m), ("\"secure architecture\"", s), (", ", m), ("\"performance\"", s), ("],", m)],
        [("  \"stack\"", k), (":     [", m), ("\"PHP\"", s), (", ", m), ("\"Laravel\"", s), (", ", m), ("\"React\"", s), (", ", m), ("\"Node.js\"", s), (", ", m), ("\"MySQL\"", s), ("],", m)],
        [("  \"learning\"", k), (":  [", m), ("\"platform engineering\"", s), (", ", m), ("\"developer experience\"", s), ("],", m)],
        [("  \"open_to\"", k), (":   [", m), ("\"collaboration\"", s), (", ", m), ("\"freelance\"", s), (", ", m), ("\"full-stack roles\"", s), ("]", m)],
        [("}", m)],
    ]
    y0, step = 132, 28
    body = "".join(
        f'<text x="76" y="{y0 + i * step}" class="mono" font-size="15.5">{spans(r, t)}</text>'
        for i, r in enumerate(rows) if r
    )
    last_y = y0 + len(rows) * step
    prompt = (
        f'<text x="76" y="{last_y}" class="mono" font-size="15.5" fill="{t["cyan"]}">$</text>'
        f'<rect x="94" y="{last_y - 14}" width="9" height="18" rx="1.5" fill="{t["cyan"]}">{blink()}</rect>'
    )
    # Side monitor
    mx, my, mw = 780, 112, 150
    bars = ""
    for i, (label, key, vals) in enumerate((
        ("cpu", "cyan", "0.55;0.82;0.64;0.9;0.55"),
        ("mem", "violet", "0.48;0.6;0.52;0.66;0.48"),
        ("focus", "pink", "0.96;1;0.96"),
        ("coffee", "cyan", "0.9;0.7;0.45;0.98;0.9"),
    )):
        by = my + 52 + i * 40
        widths = ";".join(f"{float(v) * (mw - 32):.1f}" for v in vals.split(";"))
        bars += (
            f'<text x="{mx + 16}" y="{by}" class="mono" font-size="11" fill="{t["muted"]}">{label}</text>'
            f'<rect x="{mx + 16}" y="{by + 7}" width="{mw - 32}" height="6" rx="3" fill="{t["stroke"]}" fill-opacity="{t["stroke_op"]}"/>'
            f'<rect x="{mx + 16}" y="{by + 7}" width="{widths.split(";")[0]}" height="6" rx="3" fill="{t[key]}">'
            f'<animate attributeName="width" values="{widths}" dur="{5 + i}s" repeatCount="indefinite"/></rect>'
        )
    monitor = (
        mini_glass(t, mx, my, mw, 216, 14)
        + f'<text x="{mx + 16}" y="{my + 26}" class="mono" font-size="11" font-weight="700" fill="{t["text"]}">sys.monitor</text>'
        + f'<circle cx="{mx + mw - 18}" cy="{my + 22}" r="4" fill="{t["ok"]}">{blink(2)}</circle>'
        + bars
        + chip(t, mx + mw / 2, my + 290, 58, "</>", pins=4)
    )
    title = (
        f'<text x="{W / 2}" y="67" text-anchor="middle" class="mono" font-size="13" fill="{t["muted"]}">'
        f"pream@studio: ~ — zsh</text>"
    )
    sep = f'<line x1="{p[0]}" y1="92" x2="{p[0] + p[2]}" y2="92" stroke="{t["stroke"]}" stroke-opacity="{t["stroke_op"]}"/>'
    return (
        svg_open(W, H, "About Pream Shah — terminal",
                 "Glass terminal window running whoami and cat profile.json with Pream's role, focus, stack and availability.")
        + defs(t, blur=50) + scene + glass(t, *p, pid="panel")
        + traffic_lights(p[0] + 26, 62) + title + sep + body + prompt + monitor + "</svg>"
    )


SECTIONS = [
    ("stack", "01", "Tech Stack", "stack.config", "</>"),
    ("projects", "02", "Featured Projects", "projects/*", "{ }"),
    ("analytics", "03", "GitHub Analytics", "dashboard.live", "%"),
    ("achievements", "04", "Achievements", "trophies.json", "★"),
    ("contributions", "05", "Contribution Graph", "snake.svg", "▦"),
    ("connect", "06", "Connect", "ping --open", "@"),
]


def header(t: dict, num: str, title: str, tag: str, glyph: str) -> str:
    W, H = 1000, 100
    scene = f'<g mask="url(#edge)"><g id="scene">{blobs(t, [(120, 50, 46, "cyan", 30, 12), (880, 50, 46, "violet", -30, 14)])}</g></g>'
    p = (20, 20, 960, 60, 18)
    line = (
        f'<rect x="44" y="78.2" width="912" height="1.6" fill="url(#accentFade)"/>'
        f'<line x1="44" y1="79" x2="956" y2="79" stroke="#FFFFFF" stroke-width="2" pathLength="1000" '
        f'stroke-dasharray="40 1000" opacity="0.8" filter="url(#glow)">'
        f'<animate attributeName="stroke-dashoffset" values="40;-1000" dur="5s" repeatCount="indefinite"/></line>'
    )
    return (
        svg_open(W, H, f"{title} section", f"Section {num}: {title}")
        + defs(t, blur=28) + scene + glass(t, *p, pid="panel")
        + chip(t, 62, 50, 30, glyph, pins=3)
        + f'<text x="98" y="57" class="mono" font-size="15" fill="{t["cyan"]}">{num}</text>'
        + f'<text x="124" y="57" class="mono" font-size="15" fill="{t["faint"]}">/</text>'
        + f'<text x="142" y="58" class="sans" font-size="23" font-weight="600" fill="{t["text"]}">{escape(title)}</text>'
        + f'<text x="952" y="56" text-anchor="end" class="mono" font-size="13" fill="{t["muted"]}">{escape(tag)}</text>'
        + line + "</svg>"
    )


def divider(t: dict) -> str:
    W, H = 1000, 44
    pulses = "".join(
        f'<line x1="500" y1="22" x2="{x2}" y2="22" stroke="{t[k]}" stroke-width="2.2" pathLength="100" '
        f'stroke-dasharray="8 100" filter="url(#glow)"><animate attributeName="stroke-dashoffset" values="8;-100" dur="3.2s" repeatCount="indefinite"/></line>'
        for x2, k in ((80, "cyan"), (920, "pink"))
    )
    nodes = "".join(
        f'<circle cx="{x}" cy="22" r="3" fill="{t["bg0"] if t["mode"] == "dark" else "#FFFFFF"}" stroke="{t[k]}" stroke-width="1.5"/>'
        for x, k in ((300, "cyan"), (700, "pink"))
    )
    return (
        svg_open(W, H, "Section divider", "Glowing circuit line with a chip in the middle")
        + defs(t, blur=10)
        + f'<rect x="40" y="21.3" width="920" height="1.4" fill="url(#accentFade)"/>'
        + pulses + nodes + chip(t, 500, 22, 20, "", pins=3) + "</svg>"
    )


PROJECTS = [
    ("saptari", "saptaripost.com", "Saptari Post", "news platform & editorial CMS",
     "Custom publishing platform with reader, editor and super-admin workflows, OTP auth, RBAC, story scheduling, comment moderation and technical SEO.",
     ["PHP", "MySQL", "PDO", "JavaScript", "LiteSpeed"], ("cyan", "violet")),
    ("anx", "anxfashion.com", "ANX Fashion", "luxury e-commerce platform",
     "Faceted catalog search, variant-aware cart, multi-gateway payments, inventory management and role-based access with reusable Blade components.",
     ["Laravel", "PHP", "MySQL", "Tailwind", "Alpine.js"], ("pink", "violet")),
]


def project(t: dict, domain, name, tagline, desc, tech, keys) -> str:
    W, H = 600, 340
    a, b = keys
    scene = (
        f'<g mask="url(#edge)"><g id="scene">{blobs(t, [(120, 90, 110, a, 40, 13), (480, 280, 120, b, -40, 16)])}'
        f"{traces(t, W, H, seed=len(name) * 11, n=10, pulses=2)}</g></g>"
    )
    p = (16, 16, 568, 308, 20)
    desc_lines = "".join(
        f'<text x="44" y="{182 + i * 23}" class="sans" font-size="15" fill="{t["text"]}" opacity="0.9">{escape(line)}</text>'
        for i, line in enumerate(textwrap.wrap(desc, 62))
    )
    cx, chips = 44, ""
    for item in tech:
        w = len(item) * 7.8 + 22
        chips += (
            f'<rect x="{cx}" y="252" width="{w:.0f}" height="26" rx="13" fill="{t[a]}" fill-opacity="0.12" '
            f'stroke="{t[a]}" stroke-opacity="0.45"/>'
            f'<text x="{cx + w / 2:.0f}" y="269.5" text-anchor="middle" class="mono" font-size="12" fill="{t["text"]}">{escape(item)}</text>'
        )
        cx += w + 8
    return (
        svg_open(W, H, f"{name} — {tagline}", desc)
        + defs(t, blur=46) + scene + glass(t, *p, pid="panel")
        + traffic_lights(44, 46)
        + f'<text x="118" y="51" class="mono" font-size="12.5" fill="{t["muted"]}">{escape(domain)}</text>'
        + f'<circle cx="502" cy="46" r="4" fill="{t["ok"]}">{blink(2)}</circle>'
        + f'<text x="556" y="51" text-anchor="end" class="mono" font-size="12" fill="{t["muted"]}">live</text>'
        + f'<line x1="16" y1="70" x2="584" y2="70" stroke="{t["stroke"]}" stroke-opacity="{t["stroke_op"]}"/>'
        + f'<text x="44" y="118" class="sans" font-size="30" font-weight="700" fill="{t["text"]}">{escape(name)}</text>'
        + f'<text x="44" y="145" class="mono" font-size="13.5" fill="{t[a]}">// {escape(tagline)}</text>'
        + desc_lines + chips
        + f'<text x="556" y="304" text-anchor="end" class="mono" font-size="13" fill="{t[a]}">visit ↗</text>'
        + "</svg>"
    )


def connect(t: dict) -> str:
    W, H = 1000, 250
    scene = (
        f'<g mask="url(#edge)"><g id="scene">{blobs(t, [(200, 120, 100, "violet", 40, 14), (820, 140, 110, "cyan", -40, 16)])}'
        f"{traces(t, W, H, seed=42, n=10, pulses=2)}</g></g>"
    )
    p = (40, 20, 920, 210, 20)
    rows = [
        [("portfolio ", "violet"), ("  →  ", "muted"), ("preamshah.com", "text")],
        [("linkedin  ", "violet"), ("  →  ", "muted"), ("in/preamshah", "text")],
        [("email     ", "violet"), ("  →  ", "muted"), ("infopreamshah@gmail.com", "text")],
        [("status    ", "violet"), ("  →  ", "muted"), ("open to collaboration · freelance · full-stack roles", "pink")],
    ]
    body = "".join(
        f'<text x="76" y="{122 + i * 26}" class="mono" font-size="15">{spans(r, t)}</text>'
        for i, r in enumerate(rows)
    )
    return (
        svg_open(W, H, "Connect with Pream Shah",
                 "Portfolio preamshah.com, LinkedIn in/preamshah, email infopreamshah@gmail.com. Open to collaboration, freelance and full-stack roles.")
        + defs(t, blur=44) + scene + glass(t, *p, pid="panel")
        + traffic_lights(p[0] + 26, 50)
        + f'<text x="{W / 2}" y="55" text-anchor="middle" class="mono" font-size="13" fill="{t["muted"]}">~/connect</text>'
        + f'<line x1="40" y1="76" x2="960" y2="76" stroke="{t["stroke"]}" stroke-opacity="{t["stroke_op"]}"/>'
        + f'<text x="76" y="{122 - 26 + 0}" class="mono" font-size="15">{spans([("$ ", "cyan"), ("ping ", "text"), ("pream", "pink"), (" --open", "muted")], t)}</text>'
        + body
        + chip(t, 862, 130, 52, "@", pins=4)
        + "</svg>"
    )


def footer(t: dict) -> str:
    W, H = 1200, 210
    scene = blobs(t, [(300, 150, 110, "violet", 60, 16), (900, 150, 110, "cyan", -60, 18), (600, 190, 90, "pink", 30, 12)])
    circuit = (
        '<path d="M40 60 H380 L410 40 H560 M640 40 H790 L820 60 H1160" fill="none" stroke="url(#accentFade)" stroke-width="1.6"/>'
        + "".join(
            f'<path d="{d}" fill="none" stroke="{t[k]}" stroke-width="2.4" pathLength="100" stroke-dasharray="6 100" filter="url(#glow)">'
            f'<animate attributeName="stroke-dashoffset" values="6;-100" dur="{dur}s" repeatCount="indefinite"/></path>'
            for d, k, dur in (("M560 40 H410 L380 60 H40", "cyan", 3.6), ("M640 40 H790 L820 60 H1160", "pink", 3.6))
        )
        + "".join(
            f'<circle cx="{x}" cy="{y}" r="3" fill="{t["bg0"] if t["mode"] == "dark" else "#FFFFFF"}" stroke="{t[k]}" stroke-width="1.5"/>'
            for x, y, k in ((40, 60, "cyan"), (410, 40, "cyan"), (790, 40, "pink"), (1160, 60, "pink"))
        )
        + chip(t, 600, 40, 30, "", pins=3)
    )
    quote = spans(
        [("while", "pink"), (" (", "muted"), ("alive", "violet"), (") { ", "muted"),
         ("code", "cyan"), ("(); ", "muted"), ("learn", "cyan"), ("(); ", "muted"),
         ("build", "cyan"), ("(); }", "muted")],
        t,
    )
    return (
        svg_open(W, H, "while(alive) { code(); learn(); build(); }", "Footer with a glowing circuit line and a code quote")
        + defs(t, blur=56) + f'<g opacity="0.7">{scene}</g>' + circuit
        + f'<text x="588" y="128" text-anchor="middle" class="mono" font-size="24" font-weight="600" textLength="619" lengthAdjust="spacing">{quote}</text>'
        + f'<rect x="902" y="108" width="12" height="24" rx="2" fill="{t["cyan"]}">{blink()}</rect>'
        + f'<text x="600" y="170" text-anchor="middle" class="sans" font-size="14" fill="{t["muted"]}" letter-spacing="2">'
        f'DESIGNED &amp; ENGINEERED BY PREAM SHAH  ·  PREAMSHAH.COM</text>'
        + "</svg>"
    )


# ── Project banners (assets/projects/*.svg) ─────────────────────────────
# Self-contained dark cards (own background), so one file works in both GitHub themes.
BANNERS = [
    dict(slug="pre-portfolio", num="01", title=["Pream Shah –", "Portfolio"],
         tagline="Personal portfolio & engineering journal", tags=["HTML", "CSS"],
         url="https://preamshah.com", live=True, accent="#8B5CF6", accent2="#00E5FF", art="portfolio"),
    dict(slug="image-compressor", num="02", title=["Image Compressor"],
         tagline="Privacy-first JPG, PNG & WebP compression, 100% in the browser",
         tags=["JavaScript", "Canvas API", "HTML", "CSS"],
         url="github.com/preamshah/image-compressor", live=False, accent="#00E5FF", accent2="#8B5CF6", art="compressor"),
    dict(slug="laboratry-webpages", num="03", title=["Mahi Pathology Lab"],
         tagline="Responsive website for a pathology lab in Janakpur, Nepal",
         tags=["HTML", "CSS", "JavaScript"],
         url="https://mahipathology.netlify.app", live=True, accent="#2DD4BF", accent2="#00E5FF", art="lab"),
    dict(slug="construction-site", num="04", title=["Construction &", "Engineering"],
         tagline="Responsive website for a construction & engineering consultancy",
         tags=["HTML", "CSS", "JavaScript"],
         url="https://anitaconstruction.netlify.app", live=True, accent="#F59E0B", accent2="#8B5CF6", art="construction"),
]


def art_portfolio(t: dict, a: str, b: str) -> str:
    lines = [(0, 120, a), (1, 150, b), (2, 96, t["text"]), (2, 130, b), (1, 70, a), (0, 40, t["text"])]
    code = "".join(
        f'<rect x="{490 + ind * 16}" y="{252 + i * 17}" width="{w}" height="7" rx="3.5" fill="{c}" opacity="0.75"/>'
        for i, (ind, w, c) in enumerate(lines)
    )
    return (
        mini_glass(t, 470, 112, 262, 248, 14)
        + "".join(f'<circle cx="{488 + i * 14}" cy="130" r="4" fill="{t["muted"]}" opacity="0.6"/>' for i in range(3))
        + f'<line x1="470" y1="146" x2="732" y2="146" stroke="#FFFFFF" stroke-opacity="0.12"/>'
        + f'<clipPath id="av"><circle cx="522" cy="196" r="30"/></clipPath>'
        + f'<circle cx="522" cy="196" r="30" fill="{a}" fill-opacity="0.18" stroke="{a}" stroke-width="1.5"/>'
        + f'<g clip-path="url(#av)" fill="{a}"><circle cx="522" cy="188" r="11"/><ellipse cx="522" cy="222" rx="21" ry="15"/></g>'
        + f'<rect x="566" y="182" width="124" height="10" rx="5" fill="{t["text"]}" opacity="0.85"/>'
        + f'<rect x="566" y="201" width="84" height="8" rx="4" fill="{b}" opacity="0.7"/>'
        + code
        + f'<rect x="{490 + 40 + 6}" y="{252 + 5 * 17 - 3}" width="7" height="13" rx="1.5" fill="{b}">{blink()}</rect>'
    )


def art_compressor(t: dict, a: str, b: str) -> str:
    def picture(x, y, w, h, col):
        return (
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{w * 0.09:.0f}" fill="{col}" fill-opacity="0.12" stroke="{col}" stroke-width="1.6"/>'
            f'<circle cx="{x + w * 0.72:.0f}" cy="{y + h * 0.3:.0f}" r="{w * 0.08:.0f}" fill="{col}"/>'
            f'<path d="M{x + w * 0.08:.0f} {y + h * 0.88:.0f} L{x + w * 0.38:.0f} {y + h * 0.45:.0f} L{x + w * 0.58:.0f} {y + h * 0.7:.0f} '
            f'L{x + w * 0.72:.0f} {y + h * 0.55:.0f} L{x + w * 0.92:.0f} {y + h * 0.88:.0f} Z" fill="{col}" fill-opacity="0.55"/>'
        )
    return (
        picture(470, 140, 144, 114, b)
        + f'<text x="542" y="278" text-anchor="middle" class="mono" font-size="12" fill="{t["muted"]}">2.4 MB</text>'
        + f'<line x1="628" y1="197" x2="660" y2="197" stroke="{a}" stroke-width="2" stroke-dasharray="4 5">'
        f'<animate attributeName="stroke-dashoffset" values="9;0" dur="0.8s" repeatCount="indefinite"/></line>'
        + f'<path d="M658 190 L668 197 L658 204" fill="none" stroke="{a}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>'
        + picture(676, 171, 64, 51, a)
        + f'<text x="708" y="244" text-anchor="middle" class="mono" font-size="12" fill="{t["muted"]}">720 KB</text>'
        + f'<g filter="url(#glow)"><rect x="670" y="128" width="76" height="28" rx="14" fill="{a}">'
        f'<animate attributeName="opacity" values="0.85;1;0.85" dur="3s" repeatCount="indefinite"/></rect></g>'
        + f'<text x="708" y="147" text-anchor="middle" class="mono" font-size="14" font-weight="700" fill="{t["bg0"]}">−70%</text>'
        + f'<path d="M534 322 v-7 a8 8 0 0 1 16 0 v7" fill="none" stroke="{a}" stroke-width="2"/>'
        + f'<rect x="528" y="321" width="28" height="22" rx="5" fill="{a}" fill-opacity="0.2" stroke="{a}" stroke-width="1.6"/>'
        + f'<circle cx="542" cy="331" r="2.6" fill="{a}"/>'
        + f'<text x="568" y="337" class="mono" font-size="12" fill="{t["muted"]}">on-device · no uploads</text>'
    )


def art_lab(t: dict, a: str, b: str) -> str:
    bubbles = "".join(
        f'<circle cx="{cx}" cy="318" r="{r}" fill="{a}" opacity="0.8">'
        f'<animate attributeName="cy" values="322;286" dur="{d}s" begin="{bg}s" repeatCount="indefinite"/>'
        f'<animate attributeName="opacity" values="0;0.9;0" dur="{d}s" begin="{bg}s" repeatCount="indefinite"/></circle>'
        for cx, r, d, bg in ((540, 4, 2.6, 0), (562, 3, 3.1, 0.8), (580, 4.5, 2.8, 1.5))
    )
    return (
        f'<circle cx="694" cy="150" r="34" fill="{a}" fill-opacity="0.14" stroke="{a}" stroke-width="1.6"/>'
        + f'<g fill="{a}"><rect x="686" y="130" width="16" height="40" rx="3"/><rect x="674" y="142" width="40" height="16" rx="3"/></g>'
        + f'<path d="M545 160 V212 L506 316 Q502 332 518 332 H602 Q618 332 614 316 L575 212 V160" fill="{a}" fill-opacity="0.06" stroke="{t["text"]}" stroke-opacity="0.75" stroke-width="2" stroke-linejoin="round"/>'
        + f'<path d="M522 276 H598 L614 316 Q618 332 602 332 H518 Q502 332 506 316 Z" fill="{a}" fill-opacity="0.4"/>'
        + f'<line x1="536" y1="160" x2="584" y2="160" stroke="{t["text"]}" stroke-opacity="0.75" stroke-width="2.4" stroke-linecap="round"/>'
        + bubbles
        + f'<rect x="648" y="214" width="28" height="120" rx="14" fill="{b}" fill-opacity="0.06" stroke="{t["text"]}" stroke-opacity="0.75" stroke-width="2"/>'
        + f'<path d="M651 274 H673 V320 a11 11 0 0 1 -22 0 Z" fill="{b}" fill-opacity="0.55"/>'
        + f'<rect x="642" y="208" width="40" height="7" rx="3.5" fill="{t["text"]}" opacity="0.75"/>'
        + f'<path d="M696 300 H710 L716 286 L724 318 L730 300 H742" fill="none" stroke="{a}" stroke-width="2" '
        f'stroke-linecap="round" stroke-linejoin="round" pathLength="100" stroke-dasharray="100" filter="url(#glow)">'
        f'<animate attributeName="stroke-dashoffset" values="100;0;0;-100" keyTimes="0;0.4;0.7;1" dur="3s" repeatCount="indefinite"/></path>'
    )


def art_construction(t: dict, a: str, b: str) -> str:
    windows = "".join(
        f'<rect x="{492 + c * 30}" y="{248 + r * 26}" width="16" height="14" rx="2" fill="{b}" fill-opacity="0.25" stroke="{b}" stroke-opacity="0.7"/>'
        for r in range(4) for c in range(3)
    )
    lattice = "".join(
        f'<line x1="{640 if i % 2 == 0 else 656}" y1="{150 + i * 21}" x2="{656 if i % 2 == 0 else 640}" y2="{150 + (i + 1) * 21}"/>'
        for i in range(10)
    )
    jib = "".join(
        f'<line x1="{600 + i * 14}" y1="{140 if i % 2 == 0 else 152}" x2="{600 + (i + 1) * 14}" y2="{152 if i % 2 == 0 else 140}"/>'
        for i in range(10)
    )
    return (
        f'<pattern id="bp" width="20" height="20" patternUnits="userSpaceOnUse"><path d="M20 0H0V20" fill="none" stroke="{b}" stroke-opacity="0.22"/></pattern>'
        + f'<rect x="460" y="104" width="284" height="268" rx="12" fill="url(#bp)"/>'
        + f'<g stroke="{t["muted"]}" stroke-width="1"><line x1="478" y1="220" x2="582" y2="220"/><line x1="478" y1="215" x2="478" y2="225"/><line x1="582" y1="215" x2="582" y2="225"/></g>'
        + f'<text x="530" y="212" text-anchor="middle" class="mono" font-size="11" fill="{t["muted"]}">18.0 m</text>'
        + f'<rect x="478" y="232" width="104" height="128" rx="3" fill="{b}" fill-opacity="0.08" stroke="{b}" stroke-width="1.6"/>'
        + windows
        + f'<g stroke="{a}" stroke-width="2" stroke-linecap="round"><line x1="640" y1="140" x2="640" y2="360"/><line x1="656" y1="140" x2="656" y2="360"/></g>'
        + f'<g stroke="{a}" stroke-width="1.2" opacity="0.8">{lattice}{jib}</g>'
        + f'<g stroke="{a}" stroke-width="2" stroke-linecap="round"><line x1="586" y1="140" x2="740" y2="140"/><line x1="586" y1="152" x2="740" y2="152"/>'
        f'<path d="M640 140 L648 116 L656 140" fill="none"/><line x1="648" y1="116" x2="740" y2="140" stroke-width="1"/><line x1="648" y1="116" x2="590" y2="140" stroke-width="1"/></g>'
        + f'<rect x="588" y="154" width="24" height="16" rx="2" fill="{a}" fill-opacity="0.7"/>'
        + f'<g><animateTransform attributeName="transform" type="rotate" values="-3 716 152;3 716 152;-3 716 152" dur="5s" repeatCount="indefinite"/>'
        f'<line x1="716" y1="152" x2="716" y2="226" stroke="{t["text"]}" stroke-opacity="0.7" stroke-width="1.4"/>'
        f'<path d="M716 226 v8 a5 5 0 1 1 -6 5" fill="none" stroke="{t["text"]}" stroke-opacity="0.8" stroke-width="1.8"/>'
        f'<rect x="698" y="244" width="36" height="9" rx="2" fill="{a}" fill-opacity="0.75"/></g>'
        + f'<line x1="468" y1="360" x2="740" y2="360" stroke="{t["muted"]}" stroke-width="1.4"/>'
    )


ARTS = {"portfolio": art_portfolio, "compressor": art_compressor, "lab": art_lab, "construction": art_construction}


def banner(spec: dict) -> str:
    W, H = 800, 420
    a, b = spec["accent"], spec["accent2"]
    t = {**theme("dark"), "cyan": a, "violet": b, "pink": a}
    scene = (
        f'<g id="scene">{blobs(t, [(160, 110, 130, "cyan", 40, 15), (660, 330, 150, "violet", -40, 18)])}'
        f"{traces(t, W, H, seed=len(spec['slug']) * 7, n=12, pulses=2)}</g>"
    )
    p = (28, 28, 744, 364, 20)
    title_y = [176 + i * 42 for i in range(len(spec["title"]))]
    title = "".join(
        f'<text x="60" y="{y}" class="sans" font-size="34" font-weight="700" fill="{t["text"]}">{escape(line)}</text>'
        for y, line in zip(title_y, spec["title"])
    )
    tag_y0 = title_y[-1] + 34
    tagline = "".join(
        f'<text x="60" y="{tag_y0 + i * 23}" class="sans" font-size="16" fill="{t["muted"]}">{escape(line)}</text>'
        for i, line in enumerate(textwrap.wrap(spec["tagline"], 38))
    )
    cx, pills = 60, ""
    for tag in spec["tags"]:
        w = len(tag) * 7.6 + 24
        pills += (
            f'<rect x="{cx}" y="318" width="{w:.0f}" height="26" rx="13" fill="{a}" fill-opacity="0.14" stroke="{a}" stroke-opacity="0.5"/>'
            f'<text x="{cx + w / 2:.0f}" y="335.5" text-anchor="middle" class="mono" font-size="12" fill="{t["text"]}">{escape(tag)}</text>'
        )
        cx += w + 8
    status = (
        f'<circle cx="676" cy="58" r="4" fill="{t["ok"]}">{blink(2)}</circle>'
        f'<text x="744" y="62.5" text-anchor="end" class="mono" font-size="12" fill="{t["muted"]}">live</text>'
        if spec["live"] else
        f'<text x="744" y="62.5" text-anchor="end" class="mono" font-size="12" fill="{t["muted"]}">◆ open source</text>'
    )
    name = " ".join(spec["title"]).replace("– ", "— ")
    return (
        svg_open(W, H, f"{name} — {spec['tagline']}", f"Project banner for {spec['slug']}. Built with {', '.join(spec['tags'])}.")
        + defs(t, blur=60)
        + f'<rect width="{W}" height="{H}" rx="24" fill="url(#bg)"/>'
        + f'<clipPath id="frame"><rect width="{W}" height="{H}" rx="24"/></clipPath><g clip-path="url(#frame)">'
        + scene + glass(t, *p, pid="panel")
        + traffic_lights(56, 58)
        + f'<rect x="124" y="45" width="{len(spec["url"]) * 7.4 + 36:.0f}" height="26" rx="13" fill="#FFFFFF" fill-opacity="0.06" stroke="#FFFFFF" stroke-opacity="0.12"/>'
        + f'<text x="142" y="62.5" class="mono" font-size="12" fill="{t["muted"]}">{escape(spec["url"])}</text>'
        + status
        + f'<line x1="28" y1="86" x2="772" y2="86" stroke="#FFFFFF" stroke-opacity="0.12"/>'
        + f'<text x="60" y="128" class="mono" font-size="13" fill="{a}">// {spec["num"]} · project</text>'
        + title + tagline + pills
        + ARTS[spec["art"]](t, a, b)
        + "</g></svg>"
    )


def main() -> None:
    OUT.mkdir(exist_ok=True)
    (OUT / "projects").mkdir(exist_ok=True)
    written = []
    for spec in BANNERS:
        path = OUT / "projects" / f"{spec['slug']}.svg"
        path.write_text('<?xml version="1.0" encoding="UTF-8"?>\n' + banner(spec) + "\n", encoding="utf-8")
        written.append(path.name)
    for mode in ("dark", "light"):
        t = theme(mode)
        suffix = "" if mode == "dark" else "-light"
        files = {
            "hero": hero(t),
            "about-terminal": about(t),
            "divider": divider(t),
            "connect": connect(t),
            "footer": footer(t),
        }
        for slug, num, title, tag, glyph in SECTIONS:
            files[f"header-{slug}"] = header(t, num, title, tag, glyph)
        for slug, *rest in PROJECTS:
            files[f"project-{slug}"] = project(t, *rest)
        for name, svg in files.items():
            path = OUT / f"{name}{suffix}.svg"
            path.write_text('<?xml version="1.0" encoding="UTF-8"?>\n' + svg + "\n", encoding="utf-8")
            written.append(path.name)
    print(f"wrote {len(written)} files to {OUT}")


if __name__ == "__main__":
    main()
