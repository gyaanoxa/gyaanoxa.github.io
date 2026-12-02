"""The channel's pillars (categories). An article's "pillar" field is optional; a missing one means history."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# key, Hindi name, English name (also the article section), one line for the About page
PILLARS = [
    ("history", "इतिहास", "Indian History", "Kings, heroes, wars, the freedom struggle and the true story behind every jayanti."),
    ("science", "विज्ञान", "Science", "The logic behind everyday things."),
    ("space", "अंतरिक्ष", "Space", "Earth, the Sun, planets, astronauts and ISRO."),
    ("tech", "तकनीक", "Technology", "How phones, the internet, UPI and AI really work."),
    ("mystery", "रहस्य", "Mysteries", "Unsolved puzzles. What is proven and what is only theory, both made clear."),
]
JAYANTI = ("jayanti", "जयंती", "Jayanti and Days")     # date-tied stories of any pillar
KEYS = [p[0] for p in PILLARS]


def pillar_of(a):
    k = a.get("pillar", "history")
    return k if k in KEYS else "history"


def section_name(a):
    return next(p[2] for p in PILLARS if p[0] == pillar_of(a))


def articles():
    out = []
    for f in (ROOT / "data" / "blog").glob("*.json"):
        try:
            a = json.loads(f.read_text(encoding="utf-8"))
        except ValueError:
            continue
        if not a.get("redirect_to") and not a.get("hidden"):
            out.append(a)
    return out


def counts(arts=None):
    arts = articles() if arts is None else list(arts)
    n = {k: 0 for k in KEYS + [JAYANTI[0]]}
    for a in arts:
        n[pillar_of(a)] += 1
        if a.get("jayanti"):
            n[JAYANTI[0]] += 1
    return n


def chips(prefix_all=False):
    """(key, Hindi name, href) for every pillar; a pillar with no article yet links to the search instead of an empty page."""
    n = counts()
    rows = [(k, hi, ("/blog/" + k + "/") if n[k] else "/search/?q=" + hi) for k, hi, _en, _t in PILLARS]
    return rows
