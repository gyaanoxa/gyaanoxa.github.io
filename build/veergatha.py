"""Veergatha: Gyaanoxa's daily-morning series about India's heroes.

data/veergatha.json holds the series (time of day, heroes, each hero's parts with release times, the story's own timeline).
This file builds the /veergatha/ page and the pieces other pages show: the home section (strip), the small time label
(LABEL) and the list of releases for the schedule. Nothing here is written by hand into the other pages."""
import json
from datetime import datetime

import blog
import inner
from pages import ROOT, SITE, art_url, e, page, when
from portal import icon, icard

DATA = ROOT / "data" / "veergatha.json"
URL = "/veergatha/"
YT = "https://www.youtube.com/@Gyaanoxa"


def load():
    return json.loads(DATA.read_text(encoding="utf-8"))


def label():
    return load().get("time_label", "9 AM IST")


def heroes(d=None):
    return (d or load())["heroes"]


def first_hero(d=None):
    return heroes(d)[0]


def part_url(h, p):
    """A part that is on YouTube goes to its Short; otherwise to the channel."""
    return ("https://www.youtube.com/shorts/" + p["short"]) if p.get("short") else YT + "/shorts"


def releases(d=None):
    """Upcoming-style rows for data/site.json style schedules: every part of every hero, with its time."""
    out = []
    for h in heroes(d):
        for p in h["parts"]:
            out.append({"at": p["at"], "kind": "Short", "label": f"Veergatha · {h['name_en']} · Part {p['n']}",
                        "title": p["title_hi"], "article": h.get("article")})
    return out


VG_JS = """
  (function () {
    var now = Date.now();
    document.querySelectorAll('[data-vg-at]').forEach(function (el) {
      var t = Date.parse(el.getAttribute('data-vg-at'));
      if (!isNaN(t) && t <= now) el.classList.add('is-out');
    });
    var nx = document.querySelector('.vg-part:not(.is-out)'), box = document.getElementById('vg-next'), out = document.getElementById('vg-time');
    if (!nx || !box || !out) { if (box) box.hidden = true; return; }
    function tick() {
      var ms = Date.parse(nx.getAttribute('data-vg-at')) - Date.now();
      if (isNaN(ms) || ms < 0) { out.textContent = 'Now'; return; }
      var m = Math.floor(ms / 60000), d = Math.floor(m / 1440), h = Math.floor((m % 1440) / 60), mm = m % 60;
      out.textContent = d ? d + 'd ' + h + 'h' : h ? h + 'h ' + mm + 'm' : mm + 'm';
    }
    tick(); setInterval(tick, 30000);
  })();
"""


def day(at):
    t = datetime.fromisoformat(at)
    return str(t.day), t.strftime("%b")


def part_card(h, p, art_ok):
    d, m = day(p["at"])
    tm = when(p["at"]).split(", ")[1]
    href = part_url(h, p)
    return ('<a class="vg-part" data-vg-at="' + e(p["at"]) + '" href="' + e(href) + '" target="_blank" rel="noopener">'
            '<span class="vg-date"><b>' + d + "</b><small>" + m + "</small></span>"
            '<span class="vg-pb"><small>Part ' + str(p["n"]) + " of " + str(len(h["parts"])) + " · " + e(p["topic"]) + "</small>"
            "<b>" + e(p["title_hi"]) + "</b>"
            '<em class="vg-st vg-soon">' + icon("clock") + " Comes out " + e(tm) + '</em><em class="vg-st vg-out">' + icon("play") + " Out now, watch</em></span></a>")


def story_row(ev):
    return ('<li><span class="vg-when">' + e(ev["when"]) + "</span><div><b>" + e(ev["title"]) + "</b><p>" + e(ev["text"]) + "</p>"
            '<small>Told in Part ' + str(ev["part"]) + "</small></div></li>")


def strip():
    """The Veergatha block on the home page: a wide card with the first hero, the four parts and two buttons."""
    d = load()
    h = first_hero(d)
    parts = "".join(part_card(h, p, True) for p in h["parts"])
    return ('<section id="veergatha" class="ps ps-vg"><div class="pw"><div class="vg-hero">'
            '<a class="vg-im" href="' + URL + '"><img loading="lazy" decoding="async" src="' + h["wide"] + '" alt="' + e(h["name_en"]) + ' Veergatha" width="960" height="540">'
            '<span class="sc-tag">' + icon("crown") + " " + e(d["time_label"]) + "</span></a>"
            '<div class="vg-body"><span class="k-chip">' + icon("flame") + " " + e(d["title_en"]) + " · " + e(d["title_hi"]) + '</span>'
            "<h2>Every morning at " + e(d["time_label"]) + ": a hero's story</h2>"
            "<p>" + e(d["lead"]) + "</p>"
            '<div class="vg-parts">' + parts + "</div>"
            '<div class="vg-act"><a class="btn" href="' + URL + '">' + icon("scroll") + " Open Veergatha</a>"
            '<a class="btn ghost" href="' + art_url(h["article"]) + '">' + icon("book") + " Read " + e(h["name_en"]) + "'s story</a></div></div></div></div></section>")


def build_page(index, public):
    d = load()
    h = first_hero(d)
    art = blog.load_all().get(h["article"])
    n_parts = len(h["parts"])
    first, last = h["parts"][0]["at"], h["parts"][-1]["at"]
    span = when(first).split(",")[0] + " to " + when(last).split(",")[0]
    live = ('<span class="ph-live"><i></i>New part every morning, ' + e(d["time_label"]) + "</span>")
    cta = ('<div class="ph-cta"><a class="btn" href="' + YT + '?sub_confirmation=1" target="_blank" rel="noopener">' + icon("play") + " Subscribe on YouTube</a>"
           '<a class="btn ghost" href="' + art_url(h["article"]) + '">Read the story</a></div>')
    body = inner.banner("Veergatha", "Veergatha · " + d["title_hi"], "Veergatha: India's heroes, every morning",
                        d["lead"], [("clock", "9 AM", "Every morning, IST"), ("zap", str(n_parts), "Parts of " + h["name_en"]),
                                    ("users", str(len(heroes(d))), "Hero so far")],
                        art='<img class="pb-logo vg-art" src="' + h["image"] + '" alt="' + e(h["name_en"]) + ' Veergatha" width="540" height="960">',
                        extra=live + cta)

    parts = "".join(part_card(h, p, True) for p in h["parts"])
    side = ('<aside class="cn-side"><div class="cn-next" id="vg-next"><span class="ph-live"><i></i>Next part in</span><b id="vg-time">...</b>'
            "<small>Every part comes out at " + e(d["time_label"]) + "</small></div>"
            '<div class="cn-plan"><p class="vside-h">' + icon("clock") + " The morning rhythm</p>"
            '<div class="cn-row"><i class="vs-i">' + icon("flame") + '</i><span><b>Veergatha</b><small>Every morning</small></span><em>' + e(d["time_label"]) + "</em></div>"
            '<div class="cn-row"><i class="vs-i">' + icon("zap") + '</i><span><b>Shorts</b><small>Every evening</small></span><em>7 PM IST</em></div>'
            '<a class="cn-yt" href="' + YT + '?sub_confirmation=1" target="_blank" rel="noopener">' + icon("play") + " Subscribe so you do not miss a part</a></div></aside>")
    body += inner.section("Now on Veergatha", h["name_en"] + ": " + h["name_hi"], span + ", one part each morning at " + d["time_label"] + ".",
                          '<div class="cn-grid"><div><p class="vg-sum">' + e(h["summary"]) + '</p><div class="vg-parts vg-parts-page">' + parts + "</div>"
                          '<div class="vg-act"><a class="btn" href="' + art_url(h["article"]) + '">' + icon("book") + " Read the full story</a>"
                          '<a class="btn ghost" href="' + YT + '/shorts" target="_blank" rel="noopener">' + icon("play") + " Watch on YouTube</a></div></div>" + side + "</div>", sid="now")

    steps = "".join('<li class="vg-tl' + (" vg-tl-first" if i == 0 else "") + '" data-vg-at="' + e(p["at"]) + '"><span class="vg-dot"></span><div><small>' + e(when(p["at"])) + "</small><b>Part "
                    + str(p["n"]) + ": " + e(p["topic"]) + "</b><p>" + e(p["title_hi"]) + "</p></div></li>" for i, p in enumerate(h["parts"]))
    body += inner.section("Release timeline", "When each part comes out", "Four mornings, four parts, 9 AM IST every day.",
                          '<ol class="vg-tls">' + steps + "</ol>", alt=True, sid="releases")

    story = "".join(story_row(ev) for ev in h["story"])
    body += inner.section("Story timeline", h["name_en"] + "'s story in order", "From the coronation to the victory at Diver, the way the four parts tell it.",
                          '<ol class="vg-story">' + story + "</ol>", sid="timeline")

    if art:
        body += inner.section("Read", "The full story to read", "Dates, people and the questions readers ask, all in one article.",
                              '<div class="ixg ixg-3">' + icard("book", h["name_en"] + ": the full Veergatha", "Rajtilak, Haldighati, Chetak, Bhamashah and Diver in one article.", art_url(h["article"]))
                              + icard("search", "Search Maharana Pratap", "Every story, Short and video about him.", "/search/?q=Maharana+Pratap")
                              + icard("clock", "Indian history timeline", "See where 1572 to 1582 fits.", "/timeline/") + "</div>", alt=True, sid="read")
    body += inner.section("What is next", "More heroes are coming", d.get("next_hero", ""),
                          '<div class="ixg ixg-3">' + icard("flame", "Veergatha every morning", "A hero's story each morning at " + d["time_label"] + ".", URL)
                          + icard("calendar", "Coming next", "The full release schedule.", "/coming-next/#schedule")
                          + icard("layers", "Series", "Evening stories told part by part.", "/series/") + "</div>", sid="more")
    body += inner.follow()

    ld = {"@context": "https://schema.org", "@graph": [
        inner.crumbs_ld("Veergatha", URL),
        {"@type": "CollectionPage", "name": "Veergatha: India's heroes every morning", "url": SITE + URL, "inLanguage": "hi",
         "description": d["lead"], "isPartOf": {"@type": "WebSite", "name": "Gyaanoxa", "url": SITE + "/"}},
        {"@type": "ItemList", "name": h["name_en"] + " Veergatha", "itemListElement": [
            {"@type": "ListItem", "position": p["n"], "name": "Part %d: %s" % (p["n"], p["topic"]), "url": SITE + URL + "#releases"} for p in h["parts"]]}]}
    return page("वीरगाथा: महाराणा प्रताप की कहानी, रोज़ सुबह 9 बजे | Veergatha",
                "Veergatha is Gyaanoxa's morning series on India's heroes, a new part every day at 9 AM IST. First hero: Maharana Pratap, in four parts: the oath, Haldighati, Bhamashah and Diver.",
                URL, SITE + h["image"], inner.wrap(body), ld, index, VG_JS)


def build(public):
    index = (ROOT / "build" / "shell.html").read_text(encoding="utf-8")
    out = ROOT / "veergatha" / "index.html"
    out.parent.mkdir(exist_ok=True)
    out.write_text(build_page(index, public), encoding="utf-8", newline="\n")
    return [URL]


def series_row():
    """The Veergatha card for the Series page: the same wide card as a story series, with its four parts as numbers."""
    d = load()
    h = first_hero(d)
    steps = "".join('<a href="' + URL + '#releases" title="Part ' + str(p["n"]) + '">' + str(p["n"]) + "</a>" for p in h["parts"])
    steps += '<a class="sc-full" href="' + art_url(h["article"]) + '" title="Full story">' + icon("book") + " Article</a>"
    return ('<article class="sx"><a class="sx-im" href="' + URL + '"><img loading="lazy" decoding="async" src="' + h["wide"] + '" alt="" width="720" height="450">'
            '<span class="sc-tag">' + icon("flame") + " " + str(len(h["parts"])) + " parts · " + e(d["time_label"]) + "</span></a>"
            '<div class="sx-b"><small class="sx-m">Every morning · ' + e(d["time_label"]) + "</small>"
            '<h3><a href="' + URL + '">' + e(d["title_hi"]) + ": " + e(h["name_hi"]) + "</a></h3>"
            '<p class="sx-en">' + e(d["title_en"]) + ": " + e(h["name_en"]) + '</p><p class="sx-p">' + e(h["summary"]) + "</p>"
            '<span class="sc-steps">' + steps + "</span>"
            '<div class="sx-a"><a class="pc-b pri" href="' + URL + '">' + icon("flame") + " Open Veergatha</a>"
            '<a class="pc-b" href="' + art_url(h["article"]) + '">' + icon("book") + " Read the story</a></div></div></article>")


def blog_section(arts, public):
    """The Veergatha block at the top of the Blog page: every hero's article, and a button to the Veergatha page."""
    from portal import article_card
    d = load()
    cards = [arts[h["article"]] for h in heroes(d) if h["article"] in arts]
    if not cards:
        return "", ""
    sec = inner.section("Veergatha · every morning " + d["time_label"], d["title_hi"] + ": India's heroes", "A hero's story in four short parts, one every morning. Read the whole story here, or open the Veergatha page for the timeline.",
                        '<div class="g4">' + "".join(article_card(a, public) for a in cards) + "</div>", ("Veergatha page and timeline", URL))
    sec = sec.replace('<section class="ps', '<section id="veergatha" class="ps', 1)
    return sec, '<a href="#veergatha">' + e(d["title_hi"]) + "</a>"


def side_box(a):
    """The box beside a hero's article: the hero's four parts and a link to the Veergatha page."""
    d = load()
    h = next((x for x in heroes(d) if x["article"] == a["slug"]), None)
    if not h:
        return ""
    items = "".join('<li><a href="' + URL + '#releases">Part ' + str(p["n"]) + ": " + e(p["topic"]) + " <small>(" + e(when(p["at"])) + ")</small></a></li>" for p in h["parts"])
    return ('<details class="side-box series-nav" open><summary><span>Veergatha: ' + e(h["name_en"]) + "</span><em>" + str(len(h["parts"])) + "</em></summary><ol>" + items
            + '</ol><a class="more" href="' + URL + '">Veergatha page and timeline</a></details>')
