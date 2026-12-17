#!/usr/bin/env python3
"""Draw every image in assets/ for the VED2107 profile README.

    python scripts/build_art.py

Standard library only. The output is deterministic: same script, same SVGs.

Everything is drawn in code: the room, the landscape outside it, the five
times of day and the project prints. Screenshots of real products are read
from art/shots/*.jpg (made by scripts/capture_shots.py) and embedded so each
SVG is self-contained. Text inside the art uses a hand-made 5x7 pixel font,
because GitHub shows SVGs in an <img> sandbox that cannot load web fonts.

Animation is CSS inside each SVG. It stops under prefers-reduced-motion, and
every animated thing has a resting position that looks right on its own.
"""
from __future__ import annotations

import base64
import math
import random
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
SHOTS = ROOT / "art" / "shots"

# ---------------------------------------------------------------- primitives

def f(v: float) -> str:
    return f"{v:.1f}".rstrip("0").rstrip(".")


def rect(x, y, w, h, fill, rx=0, extra=""):
    r = f' rx="{f(rx)}"' if rx else ""
    return f'<rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}"{r} fill="{fill}"{extra}/>'


def poly(pts, fill, extra=""):
    return f'<path d="M{" L".join(f"{f(x)} {f(y)}" for x, y in pts)}Z" fill="{fill}"{extra}/>'


def circ(x, y, r, fill, extra=""):
    return f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}" fill="{fill}"{extra}/>'


def blobs(items):
    """Many circles as one path: [(x, y, r)]."""
    return "".join(f"M{f(x - r)} {f(y)}a{f(r)} {f(r)} 0 1 0 {f(2 * r)} 0a{f(r)} {f(r)} 0 1 0 {f(-2 * r)} 0"
                   for x, y, r in items)


# ---------------------------------------------------------------- pixel font

FONT = {
    "A": ".###.#...##...#######...##...##...#", "B": "####.#...#####.#...##...##...#####.",
    "C": ".#####....#....#....#....#.....####", "D": "####.#...##...##...##...##...#####.",
    "E": "######....#....####.#....#....#####", "F": "######....####.#....#....#....#....",
    "G": ".#####....#....#..###...##...#.####", "H": "#...##...#######...##...##...##...#",
    "I": "#####..#....#....#....#....#..#####", "K": "#...##..#.###..#..#.#...##...##...#",
    "L": "#....#....#....#....#....#....#####", "M": "#...###.###.#.##...##...##...##...#",
    "N": "#...###..##.#.##..###...##...##...#", "O": ".###.#...##...##...##...##...#.###.",
    "P": "####.#...##...#####.#....#....#....", "R": "####.#...##...#####.#.#..#..#.#...#",
    "S": ".#####....#.....###.....#....#####.", "T": "#####..#....#....#....#....#....#..",
    "U": "#...##...##...##...##...##...#.###.", "V": "#...##...##...##...#.#.#..#.#...#..",
    "W": "#...##...##...##.#.##.#.##.#.#.#.#.", "X": "#...##...#.#.#...#...#.#.#...##...#",
    "Y": "#...##...#.#.#...#....#....#....#..", "0": ".###.#...##..###.#.###..##...#.###.",
    "1": "..#..##....#....#....#....#...#####", "2": ".###.#...#....#...#...#...#...#####",
    "3": "####.....#....#.###.....#....#####.", "4": "...#...##..#.#.#..#.#####...#....#.",
    "5": "######....####.....#....##...#.###.", "6": ".###.#....#....####.#...##...#.###.",
    "7": "#####....#...#...#...#....#....#...", "8": ".###.#...##...#.###.#...##...#.###.",
    "9": ".###.#...##...#.####....#....#.###.", ".": "..............................##...",
    ":": ".....##...##.........##...##.......", ">": ".#.....#.....#.....#...#...#...#...",
    "'": "..#....#...#.......................", "-": "...............###.................",
    " ": "",
}


def pixel_text(txt, x, y, px, fill, extra=""):
    """5x7 pixel glyphs, one path. `px` is the size of one pixel."""
    d = []
    for i, ch in enumerate(txt):
        g = FONT[ch]
        for k, bit in enumerate(g):
            if bit == "#":
                cx, cy = x + (i * 6 + k % 5) * px, y + (k // 5) * px
                d.append(f"M{f(cx)} {f(cy)}h{f(px)}v{f(px)}h{f(-px)}z")
    return f'<path d="{"".join(d)}" fill="{fill}"{extra}/>'


def pixel_width(txt, px):
    return (len(txt) * 6 - 1) * px


# Hex S, the SNOWBROS symbol (256-unit master from VED2107/snowbros brand).
HEX_S = [(66, 20.61), (190, 20.61), (216.71, 66.87), (97.03, 66.87), (75.09, 104.87),
         (238.65, 104.87), (252, 128), (190, 235.39), (66, 235.39), (39.29, 189.13),
         (158.97, 189.13), (180.91, 151.13), (17.35, 151.13), (4, 128)]


def hex_s(cx, cy, size, fill):
    s = size / 256
    return poly([(cx + (x - 128) * s, cy + (y - 128) * s) for x, y in HEX_S], fill)


# ---------------------------------------------------------------- palettes

SKIES = {
    "morning": dict(sky=("#A9C8D6", "#D4E2E2", "#F6E2C4"), sun=(0.10, 0.56, "#FFF6DF", "#F7D9A8"),
                    cloud="#FBF6EC", cloudsh="#E3D9CC", far="#A7BBC2", near="#86A096", forest="#5F806A",
                    fields=("#93AF77", "#A9C182", "#819F66"), rail="#6D6A63", pole="#5B5650",
                    wire="#5B5650", roof="#4C5866", house="#E9E0CF", lit=None, haze="#F2E6D3"),
    "afternoon": dict(sky=("#7CABC6", "#A8C9D8", "#EEEBDD"), sun=(0.45, 0.16, "#FFFDF2", "#FFF3CC"),
                      cloud="#FFFDF7", cloudsh="#DCE3E3", far="#8DA7B5", near="#6C8D84", forest="#496653",
                      fields=("#7FA25E", "#97B66C", "#6E9152"), rail="#5E5A53", pole="#4E4A45",
                      wire="#4E4A45", roof="#3E4A58", house="#F1E9DA", lit=None, haze="#E9EDE6"),
    "room": dict(sky=("#86AEC6", "#BBD3DA", "#F7DFB4"), sun=(0.86, 0.30, "#FFF8E2", "#F8DCA0"),
                 cloud="#FFFAF0", cloudsh="#E8D8C6", far="#9FAFB8", near="#7A968A", forest="#4D6A55",
                 fields=("#8CA965", "#A6BD74", "#789A57"), rail="#5E5A53", pole="#4E4A45",
                 wire="#4E4A45", roof="#3E4A58", house="#F1E7D4", lit=None, haze="#F4E4C6"),
    "golden": dict(sky=("#9CB3C4", "#F0C69C", "#F8DA9E"), sun=(0.78, 0.62, "#FFF3D0", "#F2A477"),
                   cloud="#FCE6C8", cloudsh="#E7A884", far="#B79D9E", near="#8F7E7C", forest="#5F5C4B",
                   fields=("#B49C61", "#C8AE6E", "#9F8A55"), rail="#5A4D45", pole="#4A3F39",
                   wire="#4A3F39", roof="#4A4249", house="#F0D9BA", lit=None, haze="#F7D7A4"),
    "evening": dict(sky=("#26384A", "#6B5B7A", "#E39A7B"), sun=(0.93, 0.92, "#F8C89A", "#BC6250"),
                    cloud="#8B6E83", cloudsh="#5C4D66", far="#4E5068", near="#3B4053", forest="#2E383C",
                    fields=("#3C4743", "#44504A", "#35403C"), rail="#2B2A2E", pole="#222128",
                    wire="#222128", roof="#22262F", house="#4A4A55", lit="#F5D68B", haze="#C98C80"),
    "night": dict(sky=("#0E1826", "#1A2A3D", "#2D3D55"), sun=(0.80, 0.24, "#F5EBDD", "#3B4D69"),
                  cloud="#2C3B52", cloudsh="#1F2B3E", far="#22324A", near="#1A2639", forest="#142029",
                  fields=("#17242B", "#1B2A30", "#142026"), rail="#11161E", pole="#0D1219",
                  wire="#0D1219", roof="#0F141C", house="#253041", lit="#F5D68B", haze="#2B3B52"),
}

NIGHTLIKE = {"evening", "night"}

# ---------------------------------------------------------------- landscape


def ridge(rng, w, base, amp, n=140):
    p = [rng.uniform(0, math.tau) for _ in range(4)]
    pts = []
    for i in range(n + 1):
        u = i / n
        y = base - amp * (0.50 * math.sin(math.tau * u * 0.9 + p[0]) + 0.28 * math.sin(math.tau * u * 2.3 + p[1])
                          + 0.14 * math.sin(math.tau * u * 5.9 + p[2]) + 0.08 * math.sin(math.tau * u * 13 + p[3]))
        pts.append((u * w, y))
    return pts


def cloud(rng, cx, cy, s, pal):
    puffs = [(cx + dx * s, cy - abs(dy) * s, r * s) for dx, dy, r in
             [(-60, 2, 26), (-30, 14, 34), (6, 22, 40), (44, 10, 30), (72, 0, 22), (-84, -6, 16), (96, 4, 14)]]
    puffs = [(x + rng.uniform(-4, 4) * s, y, r) for x, y, r in puffs]
    shade = [(x, y + 6 * s, r) for x, y, r in puffs]
    return (f'<path d="{blobs(shade)}" fill="{pal["cloudsh"]}"/>'
            f'<path d="{blobs(puffs)}" fill="{pal["cloud"]}"/>'
            )


def train(x, y, s, pal, night):
    """Two-car countryside train, cream over green, resting at (x, y) = left, rail level."""
    body, stripe, roof = ("#EFE6D2", "#496653", "#8E948F") if not night else ("#C9C3B3", "#2F4A3B", "#4A5058")
    win = "#F5D68B" if night else "#5E7E8E"
    out = []
    for car in range(2):
        cx = x + car * 214 * s
        out += [rect(cx, y - 52 * s, 206 * s, 44 * s, body, 6 * s),
                rect(cx, y - 24 * s, 206 * s, 12 * s, stripe),
                rect(cx + 4 * s, y - 57 * s, 198 * s, 7 * s, roof, 3 * s),
                rect(cx + 2 * s, y - 9 * s, 202 * s, 4 * s, "#2B2B2B")]
        for k in range(7):
            out.append(rect(cx + (14 + k * 26) * s, y - 46 * s, 18 * s, 14 * s, win, 2 * s))
        for wx in (30, 172):
            out.append(circ(cx + wx * s, y - 4 * s, 5 * s, "#2B2B2B"))
    # pantograph on the first car
    px = x + 90 * s
    out.append(f'<path d="M{f(px)} {f(y - 57 * s)}l{f(14 * s)} {f(-14 * s)}l{f(14 * s)} {f(14 * s)}M{f(px + 2 * s)} {f(y - 71 * s)}h{f(24 * s)}" '
               f'stroke="#3C3C3C" stroke-width="{f(1.6 * s)}" fill="none"/>')
    if night:
        out.append(circ(x + 3 * s, y - 20 * s, 3 * s, "#FFE9B0"))
    return "".join(out)


def landscape(uid, w, h, tod, seed=7, anim=True, train_at=0.30, rail_frac=0.80, cycle=38, birds=False,
              cloud_scale=1.0):
    """A countryside view w x h in local units. Returns (defs, body, css)."""
    pal = SKIES[tod]
    night = tod in NIGHTLIKE
    rng = random.Random(seed)
    s = h / 420  # element scale: designed against a 420-unit-tall view
    defs = [f'<linearGradient id="{uid}sky" x1="0" y1="0" x2="0" y2="1">'
            f'<stop offset="0" stop-color="{pal["sky"][0]}"/><stop offset=".55" stop-color="{pal["sky"][1]}"/>'
            f'<stop offset="1" stop-color="{pal["sky"][2]}"/></linearGradient>',
            f'<radialGradient id="{uid}glow"><stop offset="0" stop-color="{pal["sun"][3]}" stop-opacity=".9"/>'
            f'<stop offset="1" stop-color="{pal["sun"][3]}" stop-opacity="0"/></radialGradient>',
            f'<linearGradient id="{uid}haze" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{pal["haze"]}" stop-opacity="0"/>'
            f'<stop offset="1" stop-color="{pal["haze"]}" stop-opacity=".75"/></linearGradient>']
    b = [rect(0, 0, w, h, f"url(#{uid}sky)")]
    css = []

    if night:
        for _ in range(int(90 * w / 1600 + 30)):
            sx, sy = rng.uniform(0, w), rng.uniform(0, h * 0.55)
            b.append(circ(sx, sy, rng.choice((0.6, 0.8, 1.1, 1.5)) * max(s, 0.55), "#F5EBDD",
                          f' opacity="{f(rng.uniform(.35, .95))}"'))
    su, sv, scol, gcol = pal["sun"]
    sx, sy = su * w, sv * h
    b.append(circ(sx, sy, 150 * s, f"url(#{uid}glow)"))
    if tod == "night":
        b.append(circ(sx, sy, 20 * s, scol) + circ(sx + 7 * s, sy - 5 * s, 17 * s, pal["sky"][1]))  # crescent
    else:
        b.append(circ(sx, sy, (26 if tod in ("golden", "evening") else 20) * s, scol))

    # clouds: one set, repeated one width to the left, drifting right
    cl = []
    for i in range(max(3, int(w / 380))):
        cx = (i + 0.5) * w / max(3, int(w / 380)) + rng.uniform(-60, 60)
        cy = rng.uniform(0.12, 0.34) * h
        cl.append(cloud(rng, cx, cy, s * rng.uniform(0.7, 1.1) * cloud_scale, pal))
    cl = "".join(cl)
    b.append(f'<g class="{uid}cl">{cl}<g transform="translate({f(-w)} 0)">{cl}</g></g>')
    css.append(f".{uid}cl{{animation:{uid}drift {int(w / 9)}s linear infinite}}"
               f"@keyframes {uid}drift{{to{{transform:translateX({f(w)}px)}}}}")

    if birds:
        bd = "".join(f"M{f(bx)} {f(by)}q{f(5 * s)} {f(-5 * s)} {f(10 * s)} 0q{f(5 * s)} {f(-5 * s)} {f(10 * s)} 0"
                     for bx, by in [(w * .30, h * .30), (w * .33, h * .26), (w * .315, h * .36)])
        b.append(f'<path class="{uid}bd" d="{bd}" stroke="{pal["pole"]}" stroke-width="{f(1.8 * s)}" fill="none" stroke-linecap="round"/>')
        css.append(f".{uid}bd{{animation:{uid}fly 30s linear infinite}}"
                   f"@keyframes {uid}fly{{0%{{transform:translate(0,0)}}100%{{transform:translate({f(w * .5)}px,{f(-h * .1)}px)}}}}")

    # mountains
    far = ridge(rng, w, 0.56 * h, 0.16 * h)
    b.append(poly(far + [(w, h), (0, h)], pal["far"]))
    near = ridge(rng, w, 0.66 * h, 0.10 * h)
    b.append(poly(near + [(w, h), (0, h)], pal["near"]))
    b.append(rect(0, 0.40 * h, w, 0.32 * h, f"url(#{uid}haze)"))
    # forest edge
    trees = []
    x = -10.0
    while x < w + 10:
        r = rng.uniform(7, 13) * s
        trees.append((x, 0.70 * h + rng.uniform(-4, 4) * s, r))
        x += r * 1.1
    b.append(f'<path d="{blobs(trees)}" fill="{pal["forest"]}"/>')
    b.append(rect(0, 0.70 * h, w, 0.04 * h, pal["forest"]))
    # paddy fields
    y0, k = 0.74 * h, 0
    while y0 < h:
        hh = (8 + k * 7) * s
        b.append(rect(0, y0, w, hh + 1, pal["fields"][k % 3]))
        b.append(rect(0, y0, w, max(0.8, 1.2 * s), pal["haze"], extra=' opacity=".35"'))
        y0 += hh
        k += 1
    # farmhouses
    for hx in (0.12, 0.47, 0.88):
        bx, by = hx * w, 0.735 * h
        b.append(rect(bx, by - 16 * s, 34 * s, 16 * s, pal["house"]))
        b.append(poly([(bx - 6 * s, by - 15 * s), (bx + 6 * s, by - 27 * s), (bx + 28 * s, by - 27 * s), (bx + 40 * s, by - 15 * s)], pal["roof"]))
        if pal["lit"]:
            b.append(rect(bx + 6 * s, by - 11 * s, 6 * s, 6 * s, pal["lit"]) + rect(bx + 20 * s, by - 11 * s, 6 * s, 6 * s, pal["lit"]))
    # railway on a low embankment
    ry = rail_frac * h
    b.append(poly([(0, ry + 2 * s), (w, ry + 2 * s), (w, ry + 12 * s), (0, ry + 12 * s)], pal["rail"], ' opacity=".55"'))
    b.append(rect(0, ry - 1.5 * s, w, 2.4 * s, pal["rail"]))
    # station platform and shelter
    stx = 0.18 * w
    b.append(rect(stx, ry - 9 * s, 150 * s, 9 * s, "#B9B2A4" if not night else "#2A323F"))
    b.append(rect(stx + 30 * s, ry - 46 * s, 4 * s, 37 * s, pal["pole"]) + rect(stx + 110 * s, ry - 46 * s, 4 * s, 37 * s, pal["pole"]))
    b.append(poly([(stx + 18 * s, ry - 46 * s), (stx + 126 * s, ry - 46 * s), (stx + 120 * s, ry - 54 * s), (stx + 24 * s, ry - 54 * s)], pal["roof"]))
    b.append(rect(stx + 52 * s, ry - 20 * s, 40 * s, 3 * s, pal["pole"]))  # bench
    if night:
        b.append(circ(stx + 72 * s, ry - 42 * s, 3 * s, "#FFE3A3") + circ(stx + 72 * s, ry - 42 * s, 16 * s, "#FFE3A3", ' opacity=".18"'))
    # the train
    tw = 420 * s * 0.6
    tx = train_at * w
    t = f'<g transform="translate({f(tx)} {f(ry - 1.5 * s)}) scale(.6)">{train(0, 0, s, pal, night)}</g>'
    if anim:
        a, z = -(tx + tw + 40), (w - tx + 40)
        b.append(f'<g class="{uid}tr">{t}</g>')
        css.append(f".{uid}tr{{animation:{uid}run {cycle}s linear infinite}}"
                   f"@keyframes {uid}run{{0%{{transform:translateX({f(a)}px)}}34%{{transform:translateX({f(z)}px)}}100%{{transform:translateX({f(z)}px)}}}}")
    else:
        b.append(t)
    # level crossing, poles and wires in front of the train
    cx = 0.66 * w
    b.append(rect(cx, ry - 62 * s, 4 * s, 62 * s, "#2B2B2B"))
    for i in range(6):
        b.append(rect(cx, ry - 62 * s + i * 10 * s, 4 * s, 5 * s, "#F5D68B"))
    b.append(f'<path d="M{f(cx - 14 * s)} {f(ry - 66 * s)}l{f(32 * s)} {f(-14 * s)}M{f(cx - 14 * s)} {f(ry - 80 * s)}l{f(32 * s)} {f(14 * s)}" '
             f'stroke="#2B2B2B" stroke-width="{f(4 * s)}"/>')
    lamp = "#6B2E26" if not night else "#E0513E"
    b.append(circ(cx - 7 * s, ry - 52 * s, 4.5 * s, lamp) + circ(cx + 11 * s, ry - 52 * s, 4.5 * s, lamp))
    poles = [i * 260 * s + 60 * s for i in range(int(w / (260 * s)) + 2)]
    for px in poles:
        b.append(rect(px, ry - 150 * s, 4 * s, 150 * s, pal["pole"]) + rect(px - 14 * s, ry - 140 * s, 32 * s, 3 * s, pal["pole"]))
    wd = []
    for a, c in zip(poles, poles[1:]):
        for off in (-12, 14):
            wd.append(f"M{f(a + off * s)} {f(ry - 140 * s)}Q{f((a + c) / 2)} {f(ry - 122 * s)} {f(c + off * s)} {f(ry - 140 * s)}")
    b.append(f'<path d="{"".join(wd)}" stroke="{pal["wire"]}" stroke-width="{f(max(.8, 1.1 * s))}" fill="none" opacity=".8"/>')
    return "".join(defs), "".join(b), "".join(css)


# ---------------------------------------------------------------- the room

ROOM = {
    "day": dict(wall="#EEDCC0", wall2="#E6D0AE", paper="#E9D5B5", frame="#F4EBDD", frame2="#D8C6A9",
                curtain="#FBF4E8", fold="#E9DCC6", wood="#B07A4F", wood2="#8C5C39", wood3="#6A452C", desk="#BC855A",
                beige="#E9DEC6", beige2="#CFC09F", beige3="#AE9F80", screen="#1F2E37", glow="#3E5A60",
                phosphor="#F5C96B", ink="#302B29", light="#FFE7A6", shadow="#5A3E2A", cork="#C99B6A", cat="#D48A55"),
    "night": dict(wall="#2A3040", wall2="#232836", paper="#2E3446", frame="#3B4254", frame2="#2D3343",
                  curtain="#46506A", fold="#3A4359", wood="#5B4535", wood2="#47362A", wood3="#2E231C", desk="#574233",
                  beige="#8E8879", beige2="#736E62", beige3="#5D594F", screen="#203842", glow="#3D7A80",
                  phosphor="#FFD47E", ink="#1A1D26", light="#FFD992", shadow="#11141C", cork="#6E5642", cat="#A86A42"),
}

W, H = 1600, 800


def notebook(c, night):
    out = [poly([(520, 640), (770, 640), (790, 700), (500, 700)], "#F6EFE2" if not night else "#B9B2A3"),
           poly([(645, 640), (647, 640), (647, 700), (645, 700)], c["beige3"])]
    for i in range(6):
        y = 650 + i * 8
        out.append(f'<path d="M{f(522 - i * 3.3)} {y}H{f(642)}M{f(650)} {y}H{f(772 + i * 3.3)}" stroke="#A8C9D8" stroke-width=".8" opacity=".7"/>')
    # benzene ring (AMR) on the left page, a graph with one red cycle (Atlas) on the right
    cx, cy, r = 572, 667, 13
    hexp = [(cx + r * math.cos(math.radians(30 + 60 * i)), cy + r * 0.55 * math.sin(math.radians(30 + 60 * i))) for i in range(6)]
    out.append(f'<path d="M{" L".join(f"{f(x)} {f(y)}" for x, y in hexp)}Z M{f(cx + r * .55)} {cy}a{f(r * .55)} {f(r * .3)} 0 1 0 .1 0" stroke="{c["ink"]}" stroke-width="1.3" fill="none"/>')
    out.append(f'<path d="M{f(hexp[0][0])} {f(hexp[0][1])}l16 -4M{f(hexp[3][0])} {f(hexp[3][1])}l-14 5" stroke="{c["ink"]}" stroke-width="1.3"/>')
    nodes = [(690, 655), (722, 652), (745, 668), (712, 684), (676, 678)]
    out.append(f'<path d="M690 655L722 652L712 684L690 655M722 652L745 668M712 684L676 678" stroke="{c["ink"]}" stroke-width="1.1" fill="none"/>')
    out.append(f'<path d="M690 655L722 652L712 684Z" stroke="#BC6250" stroke-width="1.6" fill="none"/>')
    out += [circ(x, y, 3.2, c["ink"]) for x, y in nodes]
    out.append(f'<path d="M560 712L700 690" stroke="#F5D68B" stroke-width="5" stroke-linecap="round"/>'
               f'<path d="M700 690l7 -1" stroke="#302B29" stroke-width="5"/><path d="M560 712l-6 1" stroke="#E7A99B" stroke-width="5" stroke-linecap="round"/>')
    return "".join(out)


def monitor(c, night):
    o = [poly([(1004, 590), (1236, 590), (1252, 612), (988, 612)], c["beige2"]),  # stand
         poly([(1290, 312), (1322, 330), (1322, 570), (1290, 588)], c["beige3"]),  # case depth
         rect(950, 296, 344, 296, c["beige"], 20),
         rect(950, 560, 344, 32, c["beige2"], 10),
         rect(978, 322, 288, 224, c["beige2"], 14),
         ]
    o.append(circ(1268, 576, 3.4, "#7FD38B" if not night else "#9BF0A6"))
    for i in range(5):
        o.append(rect(1180 + i * 14, 572, 8, 3, c["beige3"], 1.5))
    o.append(hex_s(1270, 312, 22, "#BC6250"))  # the studio sticker
    return "".join(o)


def screen(c, night, late=False):
    x0, px = 994 + (256 - pixel_width("VED.EXE", 4.6)) / 2, 4.6
    o = [rect(994, 336, 256, 196, c["screen"], 18),
         '<rect x="994" y="336" width="256" height="196" rx="18" fill="url(#scr)"/>',
         pixel_text("VED.EXE", x0, 372, px, c["phosphor"]),
         pixel_text("V26.12 SUMMER BUILD", x0, 418, 1.6, c["phosphor"], ' opacity=".75"'),
         pixel_text("GOOD NIGHT." if late else "STILL HERE." if night else "READY.", x0, 452, 2.4, c["phosphor"], ' opacity=".9"'),
         pixel_text(">", x0, 478, 2.4, c["phosphor"]),
         rect(x0 + 16, 478, 11, 17, c["phosphor"], extra=' class="cur"'),
         '<rect x="994" y="336" width="256" height="196" rx="18" fill="url(#scan)" opacity=".35"/>',
         '<path d="M1006 350Q1080 340 1150 346L1010 470Z" fill="#FFFFFF" opacity=".07"/>']
    return "".join(o)


def headphones(c):
    return (f'<path d="M1296 330C1300 280 1350 268 1372 300" stroke="{c["ink"]}" stroke-width="7" fill="none" stroke-linecap="round"/>'
            + rect(1284, 322, 22, 40, "#BC6250", 9) + rect(1360, 296, 22, 40, "#BC6250", 9)
            + rect(1288, 328, 6, 28, "#8E4436", 3))


def keyboard(c):
    o = [poly([(940, 626), (1268, 626), (1290, 672), (918, 672)], c["beige2"]),
         poly([(944, 622), (1264, 622), (1284, 664), (924, 664)], c["beige"])]
    for row in range(3):
        y = 628 + row * 12
        x0 = 950 - row * 6
        for k in range(18):
            o.append(rect(x0 + k * 17.5 + row * 3, y, 14, 8, c["beige2"], 2))
    o.append(rect(1040, 664 - 14 + 2, 120, 8, c["beige2"], 2))
    o.append(f'<path d="M1330 650C1320 610 1300 600 1250 598" stroke="{c["beige3"]}" stroke-width="2.5" fill="none"/>')
    o.append(f'<ellipse cx="1338" cy="656" rx="17" ry="11" fill="{c["beige"]}" stroke="{c["beige3"]}" stroke-width="1.5"/>')
    return "".join(o)


def walkman(c):
    o = [rect(812, 604, 112, 70, "#3A5368", 8), rect(820, 612, 96, 50, "#26384A", 5),
         rect(826, 618, 84, 38, "#F5EBDD", 3), rect(826, 618, 84, 11, "#F2A477", 3)]
    o.append(pixel_text("AMR", 832, 620, 1.2, "#302B29"))
    for rx in (846, 890):
        o.append(circ(rx, 642, 7, "#302B29") + circ(rx, 642, 3, "#F5EBDD"))
        o.append(f'<path d="M{rx - 7} 642h14M{rx} 635v14" stroke="#F5EBDD" stroke-width="1"/>')
    o.append(rect(856, 638, 24, 8, "#5B4A3C", 2))
    o.append(f'<path d="M812 630C790 620 788 600 800 590" stroke="#2B2B2B" stroke-width="2" fill="none"/>')
    return "".join(o)


def camera(c):
    o = [rect(410, 650, 96, 58, "#C9C6BF", 8), rect(410, 650, 96, 12, "#B3AFA6", 6),
         rect(422, 668, 50, 34, "#1C232A", 3),
         rect(424, 670, 46, 30, "#A8C9D8"),
         poly([(424, 700), (440, 684), (452, 694), (462, 686), (470, 700)], "#496653"),
         circ(458, 677, 4, "#F5D68B"),
         circ(490, 680, 5, "#8E8A82"), circ(490, 694, 5, "#8E8A82"), rect(480, 656, 16, 4, "#BC6250", 2)]
    return "".join(o)


def mug_and_lamp(c, night):
    o = []
    # lamp
    o.append(f'<ellipse cx="1510" cy="652" rx="38" ry="9" fill="#3C5545"/>')
    o.append(f'<path d="M1510 648L1540 500L1450 440" stroke="#496653" stroke-width="7" fill="none" stroke-linecap="round" stroke-linejoin="round"/>')
    o.append(circ(1540, 500, 6, "#3C5545"))
    o.append(poly([(1438, 424), (1470, 446), (1452, 494), (1398, 470)], "#496653"))
    o.append(f'<path d="M1398 470Q1420 492 1452 494" stroke="#3C5545" stroke-width="3" fill="none"/>')
    # mug
    o.append(rect(1380, 614, 42, 48, "#F5EBDD" if not night else "#B8B0A2", 6))
    o.append(f'<path d="M1422 626c14 0 14 24 0 24" stroke="{"#F5EBDD" if not night else "#B8B0A2"}" stroke-width="6" fill="none"/>')
    o.append(rect(1380, 630, 42, 8, "#BC6250"))
    o.append(f'<path class="steam" d="M1396 600c-8 -10 8 -16 0 -28M1408 602c-8 -10 8 -16 0 -28" stroke="#FFFFFF" stroke-width="2.2" fill="none" opacity=".45" stroke-linecap="round"/>')
    return "".join(o)


def wall_things(c, night, clock_h, clock_m):
    o = []
    # shelf with books, tapes and a paper plane
    o.append(rect(1340, 190, 230, 10, c["wood2"]) + rect(1340, 200, 230, 5, c["wood3"]))
    x = 1350
    for wdt, hgt, col in [(16, 70, "#26384A"), (12, 62, "#BC6250"), (18, 74, "#496653"), (10, 58, "#F5D68B"),
                          (14, 66, "#A8C9D8"), (20, 70, "#302B29")]:
        o.append(rect(x, 190 - hgt, wdt, hgt, col, 1.5) + rect(x + 2, 190 - hgt + 10, wdt - 4, 3, "#F5EBDD", extra=' opacity=".5"'))
        x += wdt + 2
    for i in range(3):
        o.append(rect(1458, 182 - i * 9, 44, 8, ["#F2A477", "#F5EBDD", "#A8C9D8"][i], 1.5))
    o.append(poly([(1514, 184), (1566, 166), (1530, 190)], "#FBF7EE" if not night else "#8C8E97")
             + poly([(1530, 190), (1566, 166), (1534, 182)], "#D8D2C4" if not night else "#6D707A"))
    # corkboard
    o.append(rect(1346, 250, 210, 170, c["wood2"], 4) + rect(1354, 258, 194, 154, c["cork"], 2))
    # postcard from Patan: Rani ki Vav, the stepwell
    o.append(f'<g transform="rotate(-4 1410 320)">' + rect(1364, 272, 96, 66, "#FBF4E6")
             + rect(1369, 277, 86, 56, "#F5D68B") + "".join(
                 rect(1369 + i * 6, 300 + i * 7, 86 - i * 12, 7, ["#C98E6A", "#B57A58", "#C98E6A", "#A86E4E", "#8E5A40"][i]) for i in range(5))
             + "".join(rect(1374 + k * 10, 293, 2, 7, "#8E5A40") for k in range(8))
             + rect(1440, 279, 12, 14, "#BC6250", 1) + '</g>')
    o.append(circ(1410, 276, 3.5, "#BC6250"))
    # sticky note
    o.append(f'<g transform="rotate(5 1505 300)">' + rect(1474, 270, 64, 60, "#F5D68B")
             + pixel_text("TODO:", 1482, 284, 1.6, "#302B29") + pixel_text("SLEEP", 1482, 304, 1.6, "#BC6250")
             + '</g>')
    # NOVA, a burned CD
    o.append(f'<circle cx="1490" cy="374" r="28" fill="url(#cd)"/>' + circ(1490, 374, 7, c["cork"]) + circ(1490, 374, 10, "none", ' stroke="#FFFFFF" stroke-opacity=".6" stroke-width="2"'))
    o.append(f'<path d="M1474 360q10 -6 20 0" stroke="#302B29" stroke-width="1.6" fill="none"/>')
    o.append(f'<g transform="rotate(-6 1400 380)">' + rect(1370, 352, 60, 50, "#FBF7EE") + rect(1375, 357, 50, 34, "#496653")
             + circ(1414, 366, 5, "#F5D68B") + poly([(1375, 391), (1392, 372), (1405, 384), (1425, 368), (1425, 391)], "#26384A") + '</g>')
    o.append(circ(1490, 346, 3.5, "#496653"))
    # clock
    o.append(circ(1452, 100, 34, c["wood2"]) + circ(1452, 100, 29, "#FBF4E6" if not night else "#B5AE9F"))
    for i in range(12):
        a = math.radians(i * 30)
        o.append(circ(1452 + 23 * math.sin(a), 100 - 23 * math.cos(a), 1.6, c["ink"]))
    ha, ma = math.radians((clock_h % 12 + clock_m / 60) * 30), math.radians(clock_m * 6)
    o.append(f'<path d="M1452 100l{f(13 * math.sin(ha))} {f(-13 * math.cos(ha))}M1452 100l{f(21 * math.sin(ma))} {f(-21 * math.cos(ma))}" '
             f'stroke="{c["ink"]}" stroke-width="2.6" stroke-linecap="round"/>' + circ(1452, 100, 2.5, "#BC6250"))
    return "".join(o)


def windowsill(c, night):
    o = [rect(60, 520, 840, 24, c["frame"], 3), rect(60, 540, 840, 8, c["frame2"])]
    # trailing pothos
    o.append(f'<g transform="translate(70 0)">')
    o.append(rect(128, 476, 54, 46, "#BC6250", 4) + rect(124, 470, 62, 12, "#A3523F", 3))
    leaves = [(140, 466, 12), (162, 456, 14), (176, 470, 11), (150, 448, 10), (186, 486, 9), (130, 486, 9)]
    o.append(f'<path d="{blobs(leaves)}" fill="#496653"/>')
    o.append(f'<path d="M132 520c-6 30 -20 50 -10 80" stroke="#496653" stroke-width="2.5" fill="none"/>'
             + f'<path d="{blobs([(126, 556, 7), (118, 578, 6), (124, 598, 6)])}" fill="#5F806A"/></g>')
    # the cat, asleep in the sun (and later, in the moonlight)
    o.append(f'<ellipse cx="760" cy="506" rx="58" ry="20" fill="{c["cat"]}"/>')
    o.append(f'<path d="M714 512c-30 6 -34 -10 -8 -14" stroke="{c["cat"]}" stroke-width="10" fill="none" stroke-linecap="round"/>')
    o.append(circ(806, 498, 18, c["cat"]))
    o.append(poly([(794, 486), (798, 468), (808, 482)], c["cat"]) + poly([(808, 482), (818, 468), (822, 488)], c["cat"]))
    o.append(f'<path d="M798 500q4 3 8 0M810 500q4 3 8 0" stroke="#302B29" stroke-width="1.6" fill="none"/>')
    o.append(f'<path d="M740 494q10 -4 20 0M752 502q10 -4 20 0" stroke="#B06C3E" stroke-width="2" fill="none" opacity=".5"/>')
    return "".join(o)


def furin(c):
    return ('<g class="sway">'
            f'<path d="M300 82V112" stroke="{c["ink"]}" stroke-width="1.2"/>'
            '<path d="M286 128C286 108 314 108 314 128Z" fill="#DDEFF5" opacity=".85" stroke="#A8C9D8"/>'
            '<circle cx="296" cy="120" r="2.4" fill="#BC6250"/><circle cx="304" cy="124" r="1.8" fill="#BC6250"/>'
            f'<path d="M300 128V146" stroke="{c["ink"]}" stroke-width="1"/>'
            '<rect x="294" y="146" width="12" height="40" rx="1" fill="#F2A477"/></g>')


def curtains(c):
    out = []
    for x0, side in ((30, 1), (836, -1)):
        d = f"M{x0} 50H{x0 + 104}C{x0 + 96 - side * 6} 250 {x0 + 112} 420 {x0 + 96} 566H{x0 + 8}C{x0 + 16} 400 {x0 - 4} 240 {x0} 50Z"
        out.append(f'<g class="drape"><path d="{d}" fill="{c["curtain"]}" opacity=".88"/>')
        for k in range(4):
            fx = x0 + 18 + k * 22
            out.append(f'<path d="M{fx} 56C{fx - 6} 230 {fx + 10} 420 {fx + 2} 560" stroke="{c["fold"]}" stroke-width="7" fill="none" opacity=".8"/>')
        out.append("</g>")
    out.append(rect(20, 42, 930, 8, c["wood2"], 4) + circ(20, 46, 8, c["wood2"]) + circ(950, 46, 8, c["wood2"]))
    return "".join(out)


def room(mode, late=False):
    c = ROOM[mode]
    night = mode == "night"
    tod = "night" if night else "room"
    vx, vy, vw, vh = 92, 64, 776, 456
    ldefs, lbody, lcss = landscape("v", vw, vh, tod, seed=11, train_at=2.0 if late else 0.36, rail_frac=0.82, anim=not late)
    defs = [ldefs,
            f'<clipPath id="pane"><rect x="{vx}" y="{vy}" width="{vw}" height="{vh}"/></clipPath>',
            '<clipPath id="frame"><rect width="1600" height="800" rx="22"/></clipPath>',
            f'<radialGradient id="scr" cx=".5" cy=".45" r=".7"><stop offset="0" stop-color="{c["glow"]}" stop-opacity=".9"/><stop offset="1" stop-color="{c["screen"]}" stop-opacity="0"/></radialGradient>',
            '<pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="2" fill="#000"/></pattern>',
            '<linearGradient id="cd" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#E9EEF2"/><stop offset=".3" stop-color="#F5D68B"/>'
            '<stop offset=".5" stop-color="#A8C9D8"/><stop offset=".7" stop-color="#F2A477"/><stop offset="1" stop-color="#DCE3EA"/></linearGradient>',
            f'<linearGradient id="shaft" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{c["light"]}" stop-opacity="{".55" if not night else ".14"}"/>'
            f'<stop offset="1" stop-color="{c["light"]}" stop-opacity="0"/></linearGradient>',
            '<radialGradient id="lampcone" cx=".5" cy="0" r="1"><stop offset="0" stop-color="#FFE1A0" stop-opacity=".55"/><stop offset="1" stop-color="#FFE1A0" stop-opacity="0"/></radialGradient>',
            f'<radialGradient id="monglow" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="{c["glow"]}" stop-opacity="{".05" if not night else ".55"}"/><stop offset="1" stop-color="{c["glow"]}" stop-opacity="0"/></radialGradient>',
            '<radialGradient id="vig" cx=".5" cy=".45" r=".75"><stop offset=".6" stop-color="#1A140F" stop-opacity="0"/><stop offset="1" stop-color="#1A140F" stop-opacity=".28"/></radialGradient>',
            '<filter id="grain" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".85" numOctaves="2" stitchTiles="stitch"/>'
            '<feColorMatrix values="0 0 0 0 .2  0 0 0 0 .15  0 0 0 0 .1  0 0 0 .55 0"/></filter>']
    b = [rect(0, 0, W, H, c["wall"])]
    # wallpaper: faint vertical pinstripes
    b.append(f'<path d="{"".join(f"M{x} 0V800" for x in range(950, 1600, 26))}" stroke="{c["paper"]}" stroke-width="7"/>')
    b.append(rect(0, 560, W, 40, c["wall2"]))
    # window: view, frame, glass
    b.append(f'<g clip-path="url(#pane)"><g transform="translate({vx} {vy})">{lbody}</g></g>')
    fr = c["frame"]
    b.append(f'<path d="M70 44H890V540H70ZM{vx} {vy}V{vy + vh}H{vx + vw}V{vy}Z" fill="{fr}" fill-rule="evenodd"/>')
    b.append(rect(vx, 214, vw, 12, fr) + rect(474, vy, 14, vh, fr) + rect(vx, vy, vw, 6, c["frame2"]) + rect(vx, 226, vw, 4, c["frame2"]))
    b.append(f'<path d="M140 520L320 64H360L180 520ZM560 520L700 64H724L584 520Z" fill="#FFFFFF" opacity="{".10" if not night else ".05"}"/>')
    b.append(furin(c))
    b.append(windowsill(c, night))
    # light falling into the room
    b.append(poly([(890, 70), (890, 520), (1420, 800), (1600, 800), (1600, 470)], "url(#shaft)") if not night
             else poly([(890, 90), (890, 520), (1200, 800), (1380, 800)], "url(#shaft)"))
    b.append(curtains(c))
    b.append(wall_things(c, night, *((4, 40) if not night else (11, 50))))
    b.append(circ(1122, 440, 360, "url(#monglow)"))
    # desk
    b.append(rect(0, 592, W, 126, c["desk"]))
    b.append(f'<path d="M0 610H1600M0 632C400 628 900 636 1600 630M0 666H1600M0 690C500 694 1100 686 1600 692" stroke="{c["wood"]}" stroke-width="1.4" opacity=".55" fill="none"/>')
    b.append(rect(0, 714, W, 10, c["wood2"]) + rect(0, 724, W, 76, c["wood3"]))
    b.append(rect(560, 742, 60, 9, c["wood"], 4))
    b.append(monitor(c, night))
    b.append(screen(c, night, late))
    b.append(headphones(c))
    b.append(keyboard(c))
    b.append(walkman(c))
    b.append(notebook(c, night))
    b.append(camera(c))
    b.append(mug_and_lamp(c, night))
    # dust in the sunbeam (day) or nothing at all (night)
    if not night:
        rng = random.Random(3)
        for i in range(16):
            x, y = rng.uniform(940, 1480), rng.uniform(160, 560)
            b.append(circ(x, y, rng.uniform(1.2, 2.4), "#FFF4CF",
                          f' class="dust" opacity=".7" style="animation-delay:-{f(rng.uniform(0, 14))}s"'))
    if night:  # the room goes dark; only the screen, the lamp and the moon are left
        b.append(rect(0, 0, W, H, "#0B1220", extra=' opacity=".38"'))
        if late:
            b.append(rect(0, 0, W, H, "#0B1220", extra=' opacity=".25"'))
        b.append(screen(c, night, late))
        b.append(circ(1122, 440, 300, "url(#monglow)"))
        if not late:  # lights out for the farewell: only the screen is left on
            b.append(poly([(1452, 490), (1400, 468), (1240, 700), (1600, 700)], "url(#lampcone)"))
            b.append(f'<ellipse cx="1426" cy="482" rx="22" ry="7" fill="#FFF3C9" transform="rotate(28 1426 482)"/>')
    b.append(rect(0, 0, W, H, "url(#vig)"))
    b.append(rect(0, 0, W, H, "#000", extra=' filter="url(#grain)" opacity=".22"'))
    css = (lcss + ".cur{animation:blink 1.1s steps(1) infinite}@keyframes blink{50%{opacity:0}}"
           ".drape{transform-box:fill-box;transform-origin:50% 0;animation:drape 7s ease-in-out infinite alternate}"
           "@keyframes drape{from{transform:skewX(1.4deg)}to{transform:skewX(-1.4deg)}}"
           ".sway{transform-box:fill-box;transform-origin:50% 0;animation:sway 3.5s ease-in-out infinite alternate}"
           "@keyframes sway{from{transform:rotate(-5deg)}to{transform:rotate(5deg)}}"
           ".dust{animation:dust 14s ease-in-out infinite}"
           "@keyframes dust{0%{transform:translate(0,0);opacity:0}25%{opacity:.8}100%{transform:translate(40px,-70px);opacity:0}}")
    title = ("Ved's room on a summer afternoon: a beige CRT showing VED.EXE, a sleeping cat on the windowsill, "
             "a wind chime, and a countryside train passing outside the window." if not night else
             "The same room near midnight: lamp on, monitor glowing, stars over the mountains and a lit train going by.")
    return title, "".join(defs), "".join(b), css


EGG = "You opened the source. Hi. The train comes every 38 seconds, if you wait for it."


def room_static(mode, late=False):
    title, defs, body, css = room(mode, late)
    if late:
        title = "The same room after midnight: lamp off, the train gone, the monitor saying GOOD NIGHT, the cat still asleep."
    return svg(W, H, title, defs, f'<g clip-path="url(#frame)">{body}</g>', css, comment=EGG)


def prefixed(defs, body, p):
    """Give every id in a second copy of the room its own name."""
    ids = set(re.findall(r'id="([^"]+)"', defs + body))
    for i in sorted(ids, key=len, reverse=True):
        defs = defs.replace(f'id="{i}"', f'id="{p}{i}"').replace(f"url(#{i})", f"url(#{p}{i})")
        body = body.replace(f"url(#{i})", f"url(#{p}{i})")
    return defs, body


def room_cycle():
    """One afternoon becomes night and comes back: about 90 seconds a day.

    The afternoon is the base layer; a golden-hour wash and the whole night room
    fade in over it. With reduced motion it simply stays afternoon."""
    _, ddefs, dbody, css = room("day")
    _, ndefs, nbody, _ = room("night")
    ndefs, nbody = prefixed(ndefs, nbody, "n")
    title = ("Ved's room through one day: a summer afternoon turns to golden hour, then night with the lamp on "
             "and a lit train outside, then afternoon again. A beige CRT shows VED.EXE; a cat sleeps on the windowsill.")
    css += (".gold{opacity:0;animation:gold 90s ease-in-out infinite}"
            "@keyframes gold{0%,18%{opacity:0}30%{opacity:.55}42%,100%{opacity:0}}"
            ".nite{opacity:0;animation:nite 90s ease-in-out infinite}"
            "@keyframes nite{0%,28%{opacity:0}42%,80%{opacity:1}94%,100%{opacity:0}}")
    body = (f'<g clip-path="url(#frame)">{dbody}'
            '<rect class="gold" width="1600" height="800" fill="#F2A477" style="mix-blend-mode:multiply"/>'
            f'<g class="nite">{nbody}</g></g>')
    return svg(W, H, title, ddefs + ndefs, body, css, comment=EGG)


# ---------------------------------------------------------------- time-of-day strips

def strip(tod):
    w, h = 1600, 220
    ldefs, lbody, lcss = landscape("s", w, h, tod, seed=11, train_at={"afternoon": .52, "night": .3}.get(tod, .52),
                                   rail_frac=.80, cycle=44, birds=tod == "morning",
                                   anim=tod in ("afternoon", "night"), cloud_scale=1.3)
    defs = ldefs + '<clipPath id="r"><rect width="1600" height="220" rx="18"/></clipPath>'
    names = {"morning": "Morning", "afternoon": "Afternoon", "golden": "Golden hour", "evening": "Evening", "night": "Night"}
    return svg(w, h, f"{names[tod]} over the same countryside line.", defs, f'<g clip-path="url(#r)">{lbody}</g>', lcss)


# ---------------------------------------------------------------- prints

def shot_uri(name):
    return "data:image/jpeg;base64," + base64.b64encode((SHOTS / f"{name}.jpg").read_bytes()).decode()


def tape(x, y, w, h, a):
    return (f'<g transform="rotate({a} {f(x + w / 2)} {f(y + h / 2)})"><path d="M{x} {y}h{w}l-3 {h / 3}l3 {h / 3}l-3 {h / 3}h{-w}l3 {-h / 3}l-3 {-h / 3}z" '
            f'fill="#F3E6C8" opacity=".82"/></g>')


def datestamp(txt, x, y, px):
    return pixel_text(txt, x, y, px, "#F2803E", ' opacity=".92"')


def photo(name, x, y, w, rot, date, uid):
    hh = w * 0.625
    m, bottom = w * 0.035, w * 0.11
    return (f'<g transform="rotate({rot} {f(x + w / 2)} {f(y + hh / 2)})" filter="url(#sh)">'
            + rect(x - m, y - m, w + 2 * m, hh + m + bottom, "#FBF7EE", 4)
            + f'<image href="{shot_uri(name)}" x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(hh)}" preserveAspectRatio="xMidYMid slice"/>'
            + f'<rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(hh)}" fill="url(#film{uid})"/>'
            + datestamp(date, x + w - pixel_width(date, w / 360) - w * .03, y + hh - w * .05, w / 360)
            + '</g>')


def print_defs(uid):
    return ('<filter id="sh" x="-10%" y="-10%" width="120%" height="130%"><feDropShadow dx="0" dy="10" stdDeviation="12" flood-color="#3A2A1C" flood-opacity=".28"/></filter>'
            f'<linearGradient id="film{uid}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#F5D68B" stop-opacity=".10"/>'
            f'<stop offset="1" stop-color="#BC6250" stop-opacity=".08"/></linearGradient>')


def capsule(x, y, a):
    return (f'<g transform="rotate({a} {x} {y})" filter="url(#sh)">' + rect(x - 46, y - 18, 92, 36, "#F5EBDD", 18)
            + f'<path d="M{x} {y - 18}h28a18 18 0 0 1 0 36h-28z" fill="#BC6250"/>'
            + rect(x - 36, y - 12, 30, 5, "#FFFFFF", 2.5, ' opacity=".6"') + '</g>')


def folded_map(x, y):
    o = [f'<g transform="rotate(8 {x + 90} {y + 60})" filter="url(#sh)">']
    cols = ["#F5EBDD", "#EADBC2", "#F5EBDD", "#EADBC2"]
    for i in range(4):
        o.append(poly([(x + i * 45, y + (8 if i % 2 else 0)), (x + (i + 1) * 45, y + (0 if i % 2 else 8)),
                       (x + (i + 1) * 45, y + 120 + (0 if i % 2 else 8)), (x + i * 45, y + 120 + (8 if i % 2 else 0))], cols[i]))
    o.append(f'<path d="M{x + 14} {y + 96}C{x + 50} {y + 40} {x + 100} {y + 110} {x + 166} {y + 30}" stroke="#BC6250" stroke-width="3" stroke-dasharray="7 6" fill="none"/>')
    o.append(f'<path d="M{x + 20} {y + 30}q30 10 50 -6M{x + 96} {y + 70}q30 -6 60 14" stroke="#496653" stroke-width="2" fill="none" opacity=".6"/>')
    o.append(circ(x + 166, y + 30, 7, "#26384A") + circ(x + 166, y + 30, 3, "#F5EBDD"))
    o.append("</g>")
    return "".join(o)


def print_amr():
    w, h = 1600, 900
    body = (photo("amr", 330, 80, 940, -1.6, "'26 12 16", "a") + tape(720, 40, 150, 44, -3)
            + capsule(1330, 720, -24) + capsule(1430, 650, 14)
            + f'<g transform="translate(150 640)" filter="url(#sh)">' + rect(0, 0, 150, 120, "#F5D68B", 3)
            + f'<path d="M50 40l22 -12l22 12v26l-22 12l-22 -12z M56 44l16 -9M88 44v18M56 62l16 9M94 40l20 -10M72 78v16" stroke="#302B29" stroke-width="2.6" fill="none" stroke-linejoin="round" stroke-linecap="round"/>'
            + '</g>')
    return svg(w, h, "A photo print of the AMR Drug Repurposing website, taped down, with two capsules and a sticky note with a molecule drawn on it.",
               print_defs("a"), body)


def print_atlas():
    w, h = 1600, 900
    body = (photo("atlas", 280, 90, 940, 1.4, "'26 07 14", "t") + tape(1100, 60, 140, 44, 8) + tape(250, 640, 140, 44, -10)
            + folded_map(1250, 560))
    return svg(w, h, "A photo print of a Snowbros Atlas HTML report, next to a folded paper map with a dotted route.",
               print_defs("t"), body)


def guilloche(cx, cy, r, k, col, phase=0.0):
    pts = []
    for i in range(361):
        t = i / 360 * math.tau
        rr = r * (0.80 + 0.20 * math.cos(k * t + math.radians(phase * k)))
        pts.append((cx + rr * math.cos(t), cy + rr * math.sin(t)))
    return f'<path d="M{" L".join(f"{f(x)} {f(y)}" for x, y in pts)}Z" stroke="{col}" stroke-width=".7" fill="none" opacity=".5"/>'


def counterfoil(x, y, rot):
    w, hh = 430, 268
    o = [f'<g transform="rotate({rot} {x + w / 2} {y + hh / 2})" filter="url(#sh)">', rect(x, y, w, hh, "#F7F0E1", 4)]
    for i in range(14):
        o.append(guilloche(x + 150, y + 112, 92 - i * 1.6, 9, "#496653", i * 2.1))
    o.append(f'<path d="M{x + 300} {y + 10}V{y + hh - 10}" stroke="#B5A584" stroke-width="2" stroke-dasharray="2 7"/>')
    for i in range(4):
        o.append(rect(x + 26, y + 220 + i * 0, 0, 0, "none"))
    o.append(f'<path d="M{x + 26} {y + 222}H{x + 270}M{x + 26} {y + 240}H{x + 200}M{x + 322} {y + 60}H{x + 404}M{x + 322} {y + 80}H{x + 390}M{x + 322} {y + 100}H{x + 404}" stroke="#B5A584" stroke-width="3"/>')
    # the rubber stamp, struck a little off-true
    sx, sy = x + 330, y + 178
    o.append(f'<g transform="rotate(-14 {sx + 40} {sy})" opacity=".85">'
             f'<circle cx="{sx + 40}" cy="{sy}" r="52" stroke="#BC6250" stroke-width="5" fill="none"/>'
             f'<circle cx="{sx + 40}" cy="{sy}" r="42" stroke="#BC6250" stroke-width="2" fill="none" stroke-dasharray="1 4"/>'
             + pixel_text("PAID", sx + 40 - pixel_width("PAID", 3.6) / 2, sy - 13, 3.6, "#BC6250") + '</g>')
    o.append("</g>")
    return "".join(o)


def paper_plane(x, y):
    return (f'<g filter="url(#sh)">' + poly([(x, y + 40), (x + 150, y), (x + 54, y + 52)], "#FBF7EE")
            + poly([(x + 54, y + 52), (x + 150, y), (x + 64, y + 76)], "#E2DACB") + '</g>'
            + f'<path d="M{x - 10} {y + 60}C{x - 80} {y + 90} {x - 120} {y + 40} {x - 190} {y + 70}" stroke="#A8C9D8" stroke-width="3" stroke-dasharray="6 8" fill="none"/>')


def cd(x, y):
    return (f'<g filter="url(#sh)"><circle cx="{x}" cy="{y}" r="92" fill="url(#cdp)"/>'
            + circ(x, y, 22, "#FBF7EE") + circ(x, y, 9, "#E9E2D3")
            + f'<path d="M{x - 52} {y - 40}q34 -22 70 -8" stroke="#302B29" stroke-width="3" fill="none" stroke-linecap="round"/></g>')


def print_trio():
    w, h = 1600, 760
    defs = print_defs("n") + ('<linearGradient id="cdp" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#E9EEF2"/><stop offset=".3" stop-color="#F5D68B"/>'
                             '<stop offset=".5" stop-color="#A8C9D8"/><stop offset=".72" stop-color="#F2A477"/><stop offset="1" stop-color="#DCE3EA"/></linearGradient>')
    body = (cd(300, 570) + photo("nova", 80, 80, 600, -3.2, "'26 10 19", "n") + tape(310, 44, 120, 38, -6)
            + photo("swiftdrop", 780, 60, 600, 2.4, "'26 10 06", "n") + tape(1260, 34, 120, 38, 12)
            + paper_plane(1330, 500)
            + counterfoil(740, 470, -3))
    return svg(w, h, "Three prints: the NOVA website with a burned CD, the SwiftDrop website with a paper plane, "
                     "and an Accounic-style counterfoil with an engraved pattern and a PAID stamp.", defs, body)


# ---------------------------------------------------------------- output

def svg(w, h, title, defs, body, css="", comment=""):
    rm = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
    note = f"<!-- {comment} -->" if comment else ""
    style = f"<style>{css}{rm}</style>" if css else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-labelledby="t">'
            f'{note}<title id="t">{title}</title>{style}<defs>{defs}</defs>{body}</svg>\n')


def build():
    ASSETS.mkdir(exist_ok=True)
    out = {"room-day.svg": room_cycle(), "room-night.svg": room_static("night"),
           "room-late.svg": room_static("night", late=True),
           "print-amr.svg": print_amr(), "print-atlas.svg": print_atlas(), "print-trio.svg": print_trio()}
    for tod in ("morning", "afternoon", "golden", "evening", "night"):
        out[f"sky-{tod}.svg"] = strip(tod)
    for name, text in out.items():
        (ASSETS / name).write_text(text, encoding="utf-8")
        print(f"{name:22} {len(text.encode()) / 1024:7.1f} KB")
    return out


if __name__ == "__main__":
    build()
