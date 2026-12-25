#!/usr/bin/env python3
"""Commit City: animated GitHub profile art drawn from your own activity.

    python3 generate.py          real data (needs GITHUB_TOKEN and GH_LOGIN;
                                 the included workflow sets both for you)
    python3 generate.py --demo   sample data, written to preview/ only

Edit config.json to change what it says. Standard library only.
"""
from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import math
import os
import random
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"
FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()

# ------------------------------------------------------------------ lettering
# A 5x7 light-bulb alphabet for the name in the sky. Rows run top to bottom.
GLYPHS = {
    "A": "01110 10001 10001 11111 10001 10001 10001",
    "B": "11110 10001 10001 11110 10001 10001 11110",
    "C": "01110 10001 10000 10000 10000 10001 01110",
    "D": "11110 10001 10001 10001 10001 10001 11110",
    "E": "11111 10000 10000 11110 10000 10000 11111",
    "F": "11111 10000 10000 11110 10000 10000 10000",
    "G": "01110 10001 10000 10111 10001 10001 01111",
    "H": "10001 10001 10001 11111 10001 10001 10001",
    "I": "11111 00100 00100 00100 00100 00100 11111",
    "J": "00111 00010 00010 00010 00010 10010 01100",
    "K": "10001 10010 10100 11000 10100 10010 10001",
    "L": "10000 10000 10000 10000 10000 10000 11111",
    "M": "10001 11011 10101 10101 10001 10001 10001",
    "N": "10001 11001 10101 10011 10001 10001 10001",
    "O": "01110 10001 10001 10001 10001 10001 01110",
    "P": "11110 10001 10001 11110 10000 10000 10000",
    "Q": "01110 10001 10001 10001 10101 10010 01101",
    "R": "11110 10001 10001 11110 10100 10010 10001",
    "S": "01111 10000 10000 01110 00001 00001 11110",
    "T": "11111 00100 00100 00100 00100 00100 00100",
    "U": "10001 10001 10001 10001 10001 10001 01110",
    "V": "10001 10001 10001 10001 10001 01010 00100",
    "W": "10001 10001 10001 10101 10101 10101 01010",
    "X": "10001 10001 01010 00100 01010 10001 10001",
    "Y": "10001 10001 01010 00100 00100 00100 00100",
    "Z": "11111 00001 00010 00100 01000 10000 11111",
    "0": "01110 10001 10011 10101 11001 10001 01110",
    "1": "00100 01100 00100 00100 00100 00100 01110",
    "2": "01110 10001 00001 00010 00100 01000 11111",
    "3": "11110 00001 00001 01110 00001 00001 11110",
    "4": "00010 00110 01010 10010 11111 00010 00010",
    "5": "11111 10000 11110 00001 00001 10001 01110",
    "6": "00110 01000 10000 11110 10001 10001 01110",
    "7": "11111 00001 00010 00100 01000 01000 01000",
    "8": "01110 10001 10001 01110 10001 10001 01110",
    "9": "01110 10001 10001 01111 00001 00010 01100",
    " ": "00000 00000 00000 00000 00000 00000 00000",
    ".": "00000 00000 00000 00000 00000 01100 01100",
    "-": "00000 00000 00000 11111 00000 00000 00000",
    "_": "00000 00000 00000 00000 00000 00000 11111",
    "'": "00100 00100 01000 00000 00000 00000 00000",
}

# --------------------------------------------------------------------- themes
CITY = {
    "night": {
        "sky": [(0, "#060a1e"), (0.42, "#131b45"), (0.66, "#322863"), (0.82, "#a45a72")],
        "far": "#2a2358", "mid": "#181a45", "body": "#0c1028", "edge": "#2b336b",
        "off": "#1d2450", "lit": ["#8c5a2b", "#c9822c", "#ffb743", "#ffe7ae"],
        "ground": "#080b1e", "rail": "#3a4180", "water": ("#1a2253", "#05081a"),
        "ripple": "#6c79c9", "ink": "#ffffff", "ink2": "#c3c6ee",
        "bulb": "#fff3cf", "glow": "#ff9e2c", "train": "#2fd3c5", "trainwin": "#06343a",
    },
    "day": {
        "sky": [(0, "#6cbcf2"), (0.45, "#a9dbfb"), (0.66, "#dcefff"), (0.82, "#ffdcb4")],
        "far": "#a9c2e8", "mid": "#7f9ad0", "body": "#2b3760", "edge": "#55639a",
        "off": "#46558a", "lit": ["#b07a3c", "#e0962c", "#ffc445", "#fff0bd"],
        "ground": "#222c50", "rail": "#4c5a8e", "water": ("#86b6e4", "#d9ebfc"),
        "ripple": "#ffffff", "ink": "#111a3d", "ink2": "#2f3c68",
        "bulb": "#141d45", "glow": "#ffffff", "train": "#e5484d", "trainwin": "#ffe9ea",
    },
}

METRO = {
    "dark": {"bg": "#0c1230", "border": "#2b336b", "ink": "#ffffff", "ink2": "#b9bfe8",
             "river": "#152056", "future": "#8e93b8",
             "lines": ["#338ced", "#e76624", "#00a888", "#d28e05"]},
    "light": {"bg": "#ffffff", "border": "#d0d7de", "ink": "#1f2328", "ink2": "#59636e",
              "river": "#dceefb", "future": "#8b949e",
              "lines": ["#257de0", "#f47230", "#00b894", "#f2a600"]},
}

LANG_COLORS = ["#338ced", "#e76624", "#00a888", "#d28e05", "#e24d8b", "#0aac23"]
STATUS_COLORS = {"BOARDING": "#5fe08b", "ON TIME": "#ffc457", "DELAYED": "#ff6b6b",
                 "NOW": "#5be7ff", "SOON": "#c9b6ff"}


# -------------------------------------------------------------------- helpers
def esc(value) -> str:
    clean = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", str(value))
    return html.escape(clean, quote=True)


def n(value: float) -> str:
    return f"{value:.1f}".rstrip("0").rstrip(".")


def rect(x, y, w, h, fill, extra=""):
    return f'<rect x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}" fill="{fill}"{extra}/>'


def text(x, y, value, size, fill, weight=400, extra=""):
    return (f'<text x="{n(x)}" y="{n(y)}" font-family="{FONT}" font-size="{size}" '
            f'font-weight="{weight}" fill="{fill}"{extra}>{esc(value)}</text>')


def svg(width, height, label, css, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
            f'viewBox="0 0 {width} {height}" role="img" aria-label="{esc(label)}">\n'
            f"<title>{esc(label)}</title>\n<style>{css}\n"
            "@media (prefers-reduced-motion:reduce){*{animation:none!important}}</style>\n"
            f"{body}\n</svg>\n")


# ----------------------------------------------------------------------- data
CALENDAR_QUERY = """
query($login: String!) {
  user(login: $login) {
    name
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount contributionLevel weekday } }
      }
    }
  }
}"""

LANGUAGE_QUERY = """
query($login: String!) {
  user(login: $login) {
    repositories(first: 100, ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC,
                 orderBy: {field: PUSHED_AT, direction: DESC}) {
      nodes {
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
          edges { size node { name } }
        }
      }
    }
  }
}"""

LEVELS = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2,
          "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}


def graphql(query, variables, token):
    request = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": variables}).encode(),
        headers={"Authorization": f"bearer {token}", "User-Agent": "commit-city"},
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        payload = json.load(response)
    if payload.get("errors"):
        raise RuntimeError("; ".join(e.get("message", "?") for e in payload["errors"]))
    return payload["data"]


def top_languages(sizes):
    everything = sum(sizes.values())
    if not everything:
        return []
    ranked = sorted(sizes.items(), key=lambda item: (-item[1], item[0]))
    shown = [(name, size * 100 / everything) for name, size in ranked[:5]]
    rest = 100 - sum(share for _, share in shown)
    if rest >= 0.5:
        shown.append(("Other", rest))
    return shown


def fetch(login, token, hidden):
    user = graphql(CALENDAR_QUERY, {"login": login}, token)["user"]
    if user is None:
        raise RuntimeError(f"GitHub user '{login}' not found (organisations are not supported)")
    calendar = user["contributionsCollection"]["contributionCalendar"]
    weeks = [[{"date": d["date"], "count": d["contributionCount"],
               "level": LEVELS[d["contributionLevel"]], "weekday": d["weekday"]}
              for d in week["contributionDays"]] for week in calendar["weeks"]]
    languages = []
    try:  # a nice extra: never let it stop the city from being drawn
        repos = graphql(LANGUAGE_QUERY, {"login": login}, token)["user"]["repositories"]["nodes"]
        sizes = {}
        for repo in repos:
            for edge in repo["languages"]["edges"]:
                lang = edge["node"]["name"]
                if lang.lower() not in hidden:
                    sizes[lang] = sizes.get(lang, 0) + edge["size"]
        languages = top_languages(sizes)
    except Exception as error:
        print(f"warning: skipping the language bar ({error})", file=sys.stderr)
    return {"name": user["name"] or login, "total": calendar["totalContributions"],
            "weeks": weeks, "languages": languages}


def demo_data(today):
    rng = random.Random(11)
    day = today - dt.timedelta(days=(today.weekday() + 1) % 7 + 52 * 7)  # a Sunday
    weeks, heat = [], 0.2
    while day <= today:
        weekday = (day.weekday() + 1) % 7  # GitHub counts from Sunday
        if weekday == 0:
            weeks.append([])
            heat = rng.choice([0.05, 0.12, 0.25, 0.4, 0.55, 0.8])
        count = rng.randint(1, 4) if rng.random() < heat else 0
        if count and rng.random() < 0.14:
            count += rng.randint(4, 11)
        if (today - day).days < 9:  # a live streak, so the preview shows fireworks
            count = max(count, rng.randint(1, 5))
        level = 0 if not count else 1 if count <= 2 else 2 if count <= 4 else 3 if count <= 8 else 4
        weeks[-1].append({"date": day.isoformat(), "count": count, "level": level, "weekday": weekday})
        day += dt.timedelta(days=1)
    total = sum(d["count"] for week in weeks for d in week)
    languages = [("Python", 41), ("JavaScript", 27), ("TypeScript", 14), ("Java", 11), ("Other", 7)]
    return {"name": "Your Name", "total": total, "weeks": weeks, "languages": languages}


def stats(weeks):
    days = [d for week in weeks for d in week]
    longest = run = 0
    for d in days:
        run = run + 1 if d["count"] else 0
        longest = max(longest, run)
    finished = days if days and days[-1]["count"] else days[:-1]  # today isn't over yet
    current = 0
    for d in reversed(finished):
        if not d["count"]:
            break
        current += 1
    shown = [d for week in weeks[-52:] for d in week]
    busiest = max(shown, key=lambda d: d["count"], default=None)
    return {"current": current, "longest": longest,
            "busiest": busiest if busiest and busiest["count"] else None,
            "today": days[-1]["date"] if days else dt.date.today().isoformat()}


def long_date(iso):
    day = dt.date.fromisoformat(iso)
    return f"{day.day} {MONTHS[day.month - 1]} {day.year}"


def summary(total, st):
    if not total:
        return "The first lights are about to come on."
    line = f"{total:,} contribution{'s' if total != 1 else ''} in the past year."
    if st["current"] > 1:
        line += f" On a {st['current']}-day streak right now."
    elif st["longest"] > 1:
        line += f" Longest streak: {st['longest']} days."
    return line


# ----------------------------------------------------------------------- city
W, H, GROUND, WATER = 1000, 460, 376, 396


def bulb_title(name, p):
    letters = name.upper()
    if not all(ch in GLYPHS for ch in letters):  # other scripts: use a normal font
        return text(40, 88, name, 50, p["bulb"], 800, ' filter="url(#glow)"'), 96
    cell = min(8.6, 600 / max(1, len(letters) * 6 - 1))
    dots = []
    for i, ch in enumerate(letters):
        for row, bits in enumerate(GLYPHS[ch].split()):
            for col, bit in enumerate(bits):
                if bit == "1":
                    dots.append(f'<circle cx="{n(40 + (i * 6 + col + 0.5) * cell)}" '
                                f'cy="{n(36 + (row + 0.5) * cell)}" r="{n(cell * 0.43)}"/>')
    return f'<g fill="{p["bulb"]}" filter="url(#glow)">{"".join(dots)}</g>', 36 + 7 * cell


def city(theme, name, tagline, data, st, demo):
    p, night = CITY[theme], theme == "night"
    rng = random.Random(f"city:{name}")
    stops = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in p["sky"])
    css = (".wake{animation:wake .5s ease-out both}@keyframes wake{from{opacity:0}}"
           ".twinkle{animation:twinkle 4s ease-in-out infinite}@keyframes twinkle{50%{opacity:.2}}"
           ".beacon{animation:blink 1.8s step-end infinite}@keyframes blink{50%{opacity:.15}}"
           ".today{animation:today 1.6s ease-in-out infinite}@keyframes today{50%{opacity:.15}}"
           ".fw{animation:fw 3.6s ease-out infinite both}"
           "@keyframes fw{0%{transform:scale(.1);opacity:0}8%{opacity:1}"
           "55%{transform:scale(1);opacity:.9}100%{transform:scale(1.15);opacity:0}}")
    out = [
        "<defs>"
        f'<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">{stops}</linearGradient>'
        '<linearGradient id="water" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="{p["water"][0]}"/><stop offset="1" stop-color="{p["water"][1]}"/></linearGradient>'
        '<linearGradient id="fade" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="{p["water"][1]}" stop-opacity="0"/>'
        f'<stop offset="0.7" stop-color="{p["water"][1]}" stop-opacity="0.97"/></linearGradient>'
        '<linearGradient id="beam" x1="0" y1="1" x2="0" y2="0">'
        '<stop offset="0" stop-color="#fff3cf" stop-opacity="0.55"/>'
        '<stop offset="1" stop-color="#fff3cf" stop-opacity="0"/></linearGradient>'
        '<filter id="glow" x="-20%" y="-60%" width="140%" height="220%">'
        f'<feDropShadow dx="0" dy="0" stdDeviation="4.5" flood-color="{p["glow"]}" flood-opacity="0.95"/></filter>'
        f'<clipPath id="frame"><rect width="{W}" height="{H}" rx="14"/></clipPath>'
        f'<clipPath id="river"><rect y="{WATER}" width="{W}" height="{H - WATER}"/></clipPath>'
        "</defs>",
        '<g clip-path="url(#frame)">',
        rect(0, 0, W, H, "url(#sky)"),
    ]

    # sky
    if night:
        for _ in range(95):
            out.append(f'<circle class="twinkle" style="animation-delay:-{rng.uniform(0, 4):.1f}s" '
                       f'cx="{n(rng.uniform(4, W - 4))}" cy="{n(rng.uniform(6, 250))}" '
                       f'r="{n(rng.uniform(0.5, 1.4))}" fill="#fff"/>')
        out.append('<circle cx="880" cy="84" r="48" fill="#fff3cf" opacity="0.08"/>'
                   '<circle cx="880" cy="84" r="29" fill="#fdf3d3"/>'
                   '<circle cx="870" cy="76" r="6" fill="#eadcb2"/><circle cx="890" cy="92" r="8" fill="#eadcb2"/>'
                   '<circle cx="889" cy="72" r="3" fill="#eadcb2"/>')
        if st["current"] >= 7:  # fireworks are earned: a week-long streak
            for i, (cx, cy, color) in enumerate([(668, 70, "#ff8fb8"), (770, 146, "#5be7ff"), (948, 164, "#ffd166")]):
                rays = []
                for k in range(14):
                    ca, sa = math.cos(k * math.tau / 14), math.sin(k * math.tau / 14)
                    rays.append(f'<path d="M{n(ca * 9)} {n(sa * 9)}L{n(ca * 25)} {n(sa * 25)}"/>'
                                f'<circle cx="{n(ca * 31)}" cy="{n(sa * 31)}" r="1.5" fill="{color}" stroke="none"/>')
                out.append(f'<g transform="translate({cx} {cy})"><g class="fw" style="animation-delay:{i * 1.2}s" '
                           f'stroke="{color}" stroke-width="1.8" stroke-linecap="round">{"".join(rays)}</g></g>')
    else:
        out.append('<circle cx="880" cy="84" r="46" fill="#fff5c2" opacity="0.45"/>'
                   '<circle cx="880" cy="84" r="28" fill="#ffd447"/>')
        for x, y, scale, dur, begin in [(0, 172, 0.75, 100, -20), (0, 178, 0.55, 130, -85), (0, 10, 0.45, 110, -70)]:
            out.append(f'<g opacity="0.85"><animateTransform attributeName="transform" type="translate" '
                       f'from="-160 0" to="1160 0" dur="{dur}s" begin="{begin}s" repeatCount="indefinite"/>'
                       f'<g transform="translate({x} {y}) scale({scale})" fill="#fff">'
                       '<circle cx="24" cy="12" r="16"/><circle cx="48" cy="4" r="22"/>'
                       '<circle cx="74" cy="13" r="15"/><rect x="10" y="12" width="78" height="16" rx="8"/></g></g>')

    # distant skyline, for depth only
    for color, lo, hi, wmin, wmax in [(p["far"], 70, 150, 28, 62), (p["mid"], 40, 108, 22, 48)]:
        x = -10.0
        while x < W:
            width, height = rng.uniform(wmin, wmax), rng.uniform(lo, hi)
            out.append(rect(x, GROUND - height, width, height, color))
            x += width - rng.uniform(0, 7)

    # the city proper: one tower per fortnight, one window per day
    weeks = data["weeks"][-52:]
    weeks = [[] for _ in range(52 - len(weeks))] + weeks
    pairs = [weeks[i:i + 2] for i in range(0, 52, 2)]
    totals = [sum(d["count"] for week in pair for d in week) for pair in pairs]
    peak = max(totals) or 1
    top3 = sorted((i for i in range(26) if totals[i]), key=lambda i: -totals[i])[:3]
    slot = (W - 32) / 26
    bw, gap = slot - 4, 4
    ww = (bw - 10 - gap) / 2
    front, busiest_roof = [], None
    for i, pair in enumerate(pairs):
        x = 16 + i * slot + 2
        height = 102 + rng.random() * 36 + 40 * math.sqrt(totals[i] / peak)
        top, cx = GROUND - height, x + bw / 2
        roof = rng.choice(["flat", "flat", "step", "tank", "mast"])
        front.append(rect(x, top, bw, height, p["body"]) + rect(x, top, 1.2, height, p["edge"])
                     + rect(x, top, bw, 1.2, p["edge"]))
        if i in top3:
            front.append(f'<path d="M{n(cx)} {n(top)}v-20" stroke="{p["edge"]}" stroke-width="2"/>'
                         f'<circle class="beacon" cx="{n(cx)}" cy="{n(top - 21)}" r="2.6" fill="#ff5a5f"/>')
        elif roof == "step":
            front.append(rect(x + bw * 0.2, top - 8, bw * 0.6, 8, p["body"])
                         + rect(x + bw * 0.2, top - 8, bw * 0.6, 1.2, p["edge"]))
        elif roof == "tank":
            front.append(f'<path d="M{n(cx - 5)} {n(top)}v-5M{n(cx + 5)} {n(top)}v-5" stroke="{p["edge"]}" stroke-width="1.5"/>'
                         + rect(cx - 8, top - 15, 16, 10, p["body"], f' rx="2" stroke="{p["edge"]}"'))
        elif roof == "mast":
            front.append(f'<path d="M{n(cx + 6)} {n(top)}v-13" stroke="{p["edge"]}" stroke-width="1.5"/>')
        pitch = (height - 14) / 7
        wh = pitch - 5
        for c, week in enumerate(pair):
            for d in week:
                wx, wy = x + 5 + c * (ww + gap), top + 9 + d["weekday"] * pitch
                front.append(rect(wx, wy, ww, wh, p["off"]))
                if d["count"]:
                    delay = 0.2 + (i * 14 + c * 7 + d["weekday"]) * 0.007
                    front.append(rect(wx, wy, ww, wh, p["lit"][max(1, d["level"]) - 1],
                                      f' class="wake" style="animation-delay:{delay:.2f}s"'))
                if d["date"] == st["today"]:
                    front.append(rect(wx - 2, wy - 2, ww + 4, wh + 4, "none",
                                      f' class="today" stroke="{"#fff" if night else "#ffd447"}" stroke-width="1.4"'))
                if st["busiest"] and d["date"] == st["busiest"]["date"]:
                    busiest_roof = (x, cx, top)

    if night and busiest_roof:  # searchlight over the best day
        _, cx, top = busiest_roof
        out.append(f'<g><path d="M{n(cx - 2)} {n(top)}L{n(cx - 34)} -10L{n(cx + 34)} -10L{n(cx + 2)} {n(top)}Z" fill="url(#beam)"/>'
                   f'<animateTransform attributeName="transform" type="rotate" dur="12s" repeatCount="indefinite" '
                   f'values="-14 {n(cx)} {n(top)};14 {n(cx)} {n(top)};-14 {n(cx)} {n(top)}"/></g>')
    out.append(f'<g id="front">{"".join(front)}</g>')
    if not night and busiest_roof:  # by day, a flag marks it instead
        x, _, top = busiest_roof
        out.append(f'<path d="M{n(x + 6)} {n(top)}v-30" stroke="{p["body"]}" stroke-width="2"/>'
                   f'<path d="M{n(x + 7)} {n(top - 30)}l20 6l-20 6z" fill="#e5484d"/>')

    # name, tagline and a plain-language summary
    title, bottom = bulb_title(name, p)
    out.append(title)
    out.append(text(40, bottom + 30, tagline, 19, p["ink"], 600))
    out.append(text(40, bottom + 55, summary(data["total"], st), 15, p["ink2"]))

    # embankment, rail and train
    out.append(rect(0, GROUND, W, WATER - GROUND, p["ground"]))
    out.append(rect(0, WATER - 6, W, 3, p["rail"]))
    for x in range(20, W, 74):
        out.append(rect(x, WATER - 3, 5, 3, p["rail"]))
    cars = []
    for k in range(4):
        cars.append(rect(k * 54, WATER - 18, 52, 12, p["train"], ' rx="3"'))
        cars.extend(rect(k * 54 + 6 + j * 11, WATER - 15, 7, 4, p["trainwin"]) for j in range(4))
    out.append('<g><animateTransform attributeName="transform" type="translate" from="1020 0" to="-240 0" '
               f'dur="15s" repeatCount="indefinite"/>{"".join(cars)}'
               f'<circle cx="2" cy="{WATER - 9}" r="2" fill="#fff"/></g>')

    # river and reflection
    out.append(rect(0, WATER, W, H - WATER, "url(#water)"))
    out.append(f'<g clip-path="url(#river)" opacity="0.34"><use href="#front" '
               f'transform="translate(0 {GROUND + WATER}) scale(1 -1)"/></g>')
    for _ in range(46):
        x, y = rng.uniform(0, W), rng.uniform(WATER + 3, H - 24)
        out.append(rect(x, y, rng.uniform(8, 34), 1.2, p["ripple"], ' opacity="0.35"'))
    out.append(rect(0, WATER + 20, W, H - WATER - 20, "url(#fade)"))

    previous, last_x = None, -100.0
    for wi, week in enumerate(weeks):
        if not week:
            continue
        month = week[-1]["date"][5:7]
        x = 16 + (wi // 2) * slot + 7 + (wi % 2) * (ww + gap)
        if previous and month != previous and x - last_x >= 34:
            out.append(text(x, WATER + 17, MONTHS[int(month) - 1], 11, p["ink2"]))
            last_x = x
        previous = month

    for i, color in enumerate([p["off"], *p["lit"]]):
        out.append(rect(40 + i * 14, H - 23, 10, 11, color))
    out.append(text(118, H - 13.5, "Each window is a day. Brighter means more contributions.", 12, p["ink2"]))
    out.append(text(W - 40, H - 13.5, f"Updated {long_date(st['today'])}", 12, p["ink2"], extra=' text-anchor="end"'))
    if demo:
        out.append(rect(W - 262, 12, 244, 24, "#000" if night else "#fff", ' rx="12" opacity="0.6"'))
        out.append(text(W - 140, 28.5, "Sample data, not your real activity", 12, p["ink"], 600, ' text-anchor="middle"'))
    out.append("</g>")
    label = f"{name}: {tagline}. {summary(data['total'], st)}"
    return svg(W, H, label, css, "".join(out))


# ----------------------------------------------------------------- departures
def departures(rows, languages, st, demo):
    step, tile_w, tile_h, left = 21, 19, 30, 56
    columns = [(left, 6), (left + 6 * step + 24, 24), (left + 30 * step + 48, 10)]
    first = 100
    height = first + len(rows) * 40 + (88 if languages else 18)
    css = (".a,.b{opacity:0}.a{animation:a 12s step-end infinite}.b{animation:b 12s step-end infinite}"
           ".f{animation:f 12s step-end infinite}"
           "@keyframes a{0%{opacity:1}1%{opacity:0}}@keyframes b{0%{opacity:0}1%{opacity:1}2%{opacity:0}}"
           "@keyframes f{0%{opacity:0}2%{opacity:1}}")
    out = [f'<defs><g id="tile"><rect width="{tile_w}" height="{tile_h}" rx="2.5" fill="#1a1f2b"/></g>'
           f'<g id="seam"><rect y="{tile_h / 2 - 0.5}" width="{tile_w}" height="1" fill="#05070b" opacity="0.75"/></g></defs>',
           rect(0.5, 0.5, W - 1, height - 1, "#0d1017", ' rx="14" stroke="#2a3040"'),
           f'<path d="M{left} 40L{left + 30} 25L{left + 21} 53L{left + 14} 44Z" fill="#ffc457"/>',
           text(left + 44, 50, "Departures", 30, "#ffffff", 700),
           text(W - left, 48, "Sample data" if demo else f"Updated {long_date(st['today'])}", 13, "#9aa3b5",
                extra=' text-anchor="end"')]
    for (x, _), label in zip(columns, ["Flight", "Destination", "Status"]):
        out.append(text(x, 88, label, 13, "#9aa3b5", 600))

    rng = random.Random("flaps")
    alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
    for r, row in enumerate(rows):
        y = first + r * 40
        status = row["status"].upper()
        cells = [(f"CC {101 + r * 7}", "#9aa3b5"), (row["destination"], "#f4f5f7"),
                 (status, STATUS_COLORS.get(status, "#f4f5f7"))]
        for (x0, width), (value, color) in zip(columns, cells):
            for k, ch in enumerate(value.upper()[:width].ljust(width)):
                x = x0 + k * step
                out.append(f'<use href="#tile" x="{x}" y="{y}"/>')
                if ch != " ":
                    delay = f"{0.3 + r * 0.22 + (x - left) * 0.0011:.2f}"
                    for cls, glyph, fill in (("a", rng.choice(alphabet), "#c7ccd8"),
                                             ("b", rng.choice(alphabet), "#c7ccd8"), ("f", ch, color)):
                        out.append(f'<text class="{cls}" style="animation-delay:{delay}s" x="{n(x + tile_w / 2)}" '
                                   f'y="{y + 21.5}" font-family="{FONT}" font-size="18" font-weight="700" '
                                   f'text-anchor="middle" fill="{fill}">{esc(glyph)}</text>')
                out.append(f'<use href="#seam" x="{x}" y="{y}"/>')

    if languages:
        y = first + len(rows) * 40 + 20
        out.append(text(left, y, "Languages across my public repos", 13, "#9aa3b5", 600))
        full, x = W - 2 * left, float(left)
        shares = sum(share for _, share in languages)
        colors = [("#6b7280" if name == "Other" else LANG_COLORS[i]) for i, (name, _) in enumerate(languages)]
        for (name, share), color in zip(languages, colors):
            width = full * share / shares
            out.append(rect(x, y + 11, max(1, width - 2), 11, color, ' rx="2"'))
            x += width
        x = float(left)
        for (name, share), color in zip(languages, colors):
            label = f"{name} {share:.0f}%"
            needed = 16 + len(label) * 7.6
            if x + needed > W - left:
                break
            out.append(rect(x, y + 35, 10, 10, color, ' rx="2"'))
            out.append(text(x + 16, y + 44.5, label, 13, "#e3e6ec"))
            x += needed + 22
    label = "Departures. " + " ".join(f"{r['destination']}: {r['status']}." for r in rows)
    return svg(W, int(height), label, css, "".join(out))


# ---------------------------------------------------------------------- metro
def initials(name):
    words = name.split()
    if not words:
        return "?"
    return (words[0][0] + words[1][0] if len(words) > 1 else words[0][:2]).upper()


def metro(theme, name, lines, next_stops, year):
    p = METRO[theme]
    height = 516 if next_stops else 446
    hub = (500, 245)
    left, right = [345, 275, 205, 135, 65], [655, 725, 795, 865, 935]
    layout = [(125, 380, left, 40, 78, "start"), (125, 620, right, 960, 78, "end"),
              (365, 380, left, 40, 425, "start"), (365, 620, right, 960, 425, "end")]
    out = [rect(0.5, 0.5, W - 1, height - 1, p["bg"], f' rx="14" stroke="{p["border"]}"'),
           f'<path d="M1 300C180 268 300 292 430 262S640 188 760 214S920 262 999 232" fill="none" '
           f'stroke="{p["river"]}" stroke-width="30"/>',
           text(500, 42, "The stack metro", 24, p["ink"], 700, ' text-anchor="middle"')]
    tracks, trains, stops, labels = [], [], [], []

    def station(x, y, color, label, label_y, dashed=False):
        dash = ' stroke-dasharray="3.5 3"' if dashed else ""
        stops.append(f'<circle cx="{x}" cy="{y}" r="8" fill="{p["bg"]}" stroke="{color}" stroke-width="4"{dash}/>')
        labels.append(text(x, label_y, label, 14, p["ink"], 600,
                           f' text-anchor="middle" stroke="{p["bg"]}" stroke-width="4" paint-order="stroke"'))

    for i, (line, (y, bend, xs, lx, ly, anchor)) in enumerate(zip(lines, layout)):
        color, stations = p["lines"][i], line["stations"]
        end = xs[max(0, len(stations) - 1)]
        path = f"M{end} {y}L{bend} {y}L{hub[0]} {hub[1]}"
        tracks.append(f'<path d="{path}" fill="none" stroke="{color}" stroke-width="9" '
                      'stroke-linecap="round" stroke-linejoin="round"/>')
        trains.append(f'<circle r="5.5" fill="#fff" stroke="{color}" stroke-width="3">'
                      f'<animateMotion path="{path}" dur="{8 + i * 1.4:.1f}s" repeatCount="indefinite" '
                      'calcMode="linear" keyPoints="0;1;0" keyTimes="0;0.5;1"/></circle>')
        for k, station_name in enumerate(stations):
            station(xs[k], y, color, station_name, y - 18 if k % 2 == 0 else y + 30)
        swatch_x = lx if anchor == "start" else lx - 26
        labels.append(rect(swatch_x, ly - 9, 26, 8, color, ' rx="4"'))
        name_x = lx + 36 if anchor == "start" else lx - 36
        labels.append(text(name_x, ly, line["name"], 16, p["ink"], 700, f' text-anchor="{anchor}"'))

    if next_stops:
        xs = {1: [500], 2: [390, 610], 3: [360, 500, 640]}[len(next_stops)]
        d = f"M{hub[0]} {hub[1]}V448" + (f"M{xs[0]} 448H{xs[-1]}" if len(xs) > 1 else "")
        tracks.append(f'<path d="{d}" fill="none" stroke="{p["future"]}" stroke-width="6" '
                      'stroke-linecap="round" stroke-dasharray="1 12"/>')
        for x, station_name in zip(xs, next_stops):
            station(x, 448, p["future"], station_name, 477, dashed=True)
        labels.append(text(500, 502, f"Under construction, opening {year}", 13, p["ink2"],
                           extra=' text-anchor="middle"'))

    out += tracks + stops + trains
    out.append(f'<circle cx="{hub[0]}" cy="{hub[1]}" r="36" fill="{p["bg"]}" stroke="{p["ink"]}" stroke-width="5"/>')
    out.append(text(hub[0], hub[1] + 8, initials(name), 23, p["ink"], 800, ' text-anchor="middle"'))
    out += labels
    label = "Tech stack as a metro map. " + " ".join(
        f"{line['name']}: {', '.join(line['stations'])}." for line in lines)
    if next_stops:
        label += f" Learning next: {', '.join(next_stops)}."
    return svg(W, height, label, "", "".join(out))


# ------------------------------------------------------------- links & README
def button(label, color):
    width = round(46 + len(label) * 8.8)
    body = (rect(1, 1, width - 2, 34, "#0c1230", f' rx="9" stroke="{color}" stroke-width="1.5"')
            + f'<circle cx="18" cy="18" r="4.5" fill="{color}"/>'
            + text(31, 23, label, 14, "#ffffff", 700))
    return svg(width, 36, label, "", body)


def picture(dark, light, alt):
    return ("<picture>\n"
            f'  <source media="(prefers-color-scheme: light)" srcset="assets/{light}">\n'
            f'  <img src="assets/{dark}" alt="{esc(alt)}" width="100%">\n'
            "</picture>")


from fx import fx


def clean_config(cfg):
    def words(value, limit, what):
        value = str(value).strip()
        if len(value) > limit:
            print(f"warning: {what} '{value}' is longer than {limit} characters, trimming", file=sys.stderr)
        return value[:limit].strip()

    def first(items, limit, what):
        if len(items) > limit:
            print(f"warning: only the first {limit} {what} fit, ignoring the rest", file=sys.stderr)
        return items[:limit]

    return {
        "name": words(cfg.get("name", ""), 28, "name"),
        "tagline": words(cfg.get("tagline", ""), 62, "tagline"),
        "rows": [{"destination": words(r.get("destination", ""), 24, "destination"),
                  "status": words(r.get("status", ""), 10, "status")}
                 for r in first(cfg.get("departures", []), 6, "departure rows")],
        "lines": [{"name": words(line.get("name", ""), 16, "line name"),
                   "stations": [words(s, 13, "station") for s in first(line.get("stations", []), 5, "stations per line")]}
                  for line in first(cfg.get("lines", []), 4, "metro lines")],
        "next": [words(s, 13, "station") for s in first(cfg.get("next_stops", []), 3, "next stops")],
        "links": first(cfg.get("links", []), 4, "links"),
        "hidden": {str(s).lower() for s in cfg.get("hide_languages", [])},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--demo", action="store_true", help="draw with sample data")
    args = parser.parse_args()
    try:
        cfg = clean_config(json.loads((ROOT / "config.json").read_text(encoding="utf-8")))
    except json.JSONDecodeError as error:
        sys.exit(f"config.json has a typo on line {error.lineno}, column {error.colno}: {error.msg}")

    if args.demo:
        data = demo_data(dt.date.today())
    else:
        token, login = os.environ.get("GITHUB_TOKEN"), os.environ.get("GH_LOGIN")
        if not token or not login:
            sys.exit("Set GITHUB_TOKEN and GH_LOGIN, or run with --demo to preview with sample data.")
        data = fetch(login, token, cfg["hidden"])  # any failure stops here, old art stays put

    name = cfg["name"] or data["name"][:28]
    st = stats(data["weeks"])
    files = {
        "city-night.svg": city("night", name, cfg["tagline"], data, st, args.demo),
        "city-day.svg": city("day", name, cfg["tagline"], data, st, args.demo),
        "departures.svg": departures(cfg["rows"], data["languages"], st, args.demo),
    }
    year = dt.date.fromisoformat(st["today"]).year + 1
    for theme in ("dark", "light"):
        files[f"metro-{theme}.svg"] = metro(theme, name, cfg["lines"], cfg["next"], year)

    buttons = []
    colors = ["#5be7ff", "#ffc457", "#ff8fb8", "#7ee6a8"]
    for i, link in enumerate(cfg["links"]):
        label, url = str(link.get("label", "Link"))[:20], str(link.get("url", "")).strip()
        placeholder = re.search(r"your-handle|example\.com", url)
        if not url.startswith(("https://", "http://", "mailto:")) or (placeholder and not args.demo):
            continue  # never publish a dead placeholder link
        filename = f"link-{i + 1}.svg"
        files[filename] = button(label, colors[i % len(colors)])
        buttons.append(f'  <a href="{esc(url)}"><img src="assets/{filename}" alt="{esc(label)}" height="36"></a>')

    # sample art never touches your real profile files
    out_dir = ROOT / "preview" if args.demo else ASSETS
    out_dir.mkdir(exist_ok=True)
    for old in out_dir.glob("link-*.svg"):
        old.unlink()
    for filename, content in files.items():
        (out_dir / filename).write_text(fx(content), encoding="utf-8")
    if args.demo:
        print(f"Wrote {len(files)} sample images to {out_dir.name}/. Open them in a browser.")
        return

    board_alt = "Departures. " + " ".join(f"{r['destination']}: {r['status']}." for r in cfg["rows"])
    metro_alt = "Tech stack as a metro map. " + " ".join(
        f"{line['name']}: {', '.join(line['stations'])}." for line in cfg["lines"])
    parts = [picture("city-night.svg", "city-day.svg",
                     f"{name}: a city skyline where every window is a day on GitHub. {summary(data['total'], st)}")]
    if (ASSETS / "about-orbit.svg").exists():
        parts.append('<img src="assets/about-orbit.svg" alt="About me. I&#x27;m a junior full-stack developer studying ICT at the American University of Phnom Penh. I build backend services, REST APIs, web apps and cross-platform mobile apps, and I care about shipping features from end to end." width="100%">')
    if buttons:
        parts.append('<p align="center">\n' + "\n".join(buttons) + "\n</p>")
    parts.append(f'<img src="assets/departures.svg" alt="{esc(board_alt)}" width="100%">')
    parts.append(picture("metro-dark.svg", "metro-light.svg", metro_alt))
    block = "<!-- city:start -->\n" + "\n\n".join(parts) + "\n<!-- city:end -->"

    readme = ROOT / "README.md"
    if not readme.exists():
        readme.write_text(block + "\n", encoding="utf-8")
    else:
        old = readme.read_text(encoding="utf-8")
        new, found = re.subn(r"<!-- city:start -->.*?<!-- city:end -->", lambda _: block, old, count=1, flags=re.S)
        if found:
            readme.write_text(new, encoding="utf-8")
        else:
            print("warning: README.md has no city:start/city:end markers, so I left it alone", file=sys.stderr)
    print(f"Built {len(files)} images for {name}: {summary(data['total'], st)}")


if __name__ == "__main__":
    main()
