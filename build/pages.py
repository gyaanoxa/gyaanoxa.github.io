"""Series pages (/<slug>/) and the history timeline (/timeline/) from data/series/*.json and data/timeline.json.

Called by build.py after the videos are refreshed, so a part shows "Watch" as soon as its Short is public.
The header, footer and icons are copied from index.html, with links made absolute (pages live in sub-folders).
"""
import html
import json
import re
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://gyaanoxa.com"
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()


def e(s):
    return html.escape(str(s or ""), quote=True)


def small(url, width):
    """A smaller WebP copy of a site picture for cards (assets/s/<width>/...), made once. Returns its URL in the
    same style as url ('/assets/...' or 'assets/...'); the original when it cannot be made."""
    rel = url.lstrip("/")
    src = ROOT / rel
    if not rel.startswith("assets/") or not src.exists():
        return url
    out = ROOT / "assets" / "s" / str(width) / Path(rel).relative_to("assets").with_suffix(".webp")
    if not out.exists():
        from PIL import Image
        im = Image.open(src).convert("RGB")
        if im.width <= width:
            return url
        out.parent.mkdir(parents=True, exist_ok=True)
        im.resize((width, round(im.height * width / im.width)), Image.LANCZOS).save(out, "WEBP", quality=72, method=6)
    return ("/" if url.startswith("/") else "") + out.relative_to(ROOT).as_posix()


def ver(url):
    """url?v=<file time>: a changed picture gets a new address, so browsers never show their old copy."""
    f = ROOT / url.lstrip("/").split("?")[0]
    return f"{url}?v={int(f.stat().st_mtime) % 10 ** 6}" if "?" not in url and f.exists() else url


def srcset(url, width, sizes, more=()):
    """src + srcset + sizes for a card picture: the small copy, extra in-between widths (`more`, for phones with
    sharp screens), the original for big screens."""
    s = small(url, width)
    if s == url:
        return f'src="{ver(url)}"'
    full = Image_width(url)
    mid = "".join(f"{ver(m)} {w}w, " for w in more if w < full and (m := small(url, w)) != url)
    return f'src="{ver(s)}" srcset="{ver(s)} {width}w, {mid}{ver(url)} {full}w" sizes="{sizes}"'


def Image_width(url):
    from PIL import Image
    with Image.open(ROOT / url.lstrip("/")) as im:
        return im.width


def absolute(s):
    s = s.replace('href="./#', 'href="/#').replace('href="#', 'href="/#').replace('href="./"', 'href="/"')
    s = re.sub(r'(src|href)="(assets/|privacy\.html|terms\.html|data-deletion\.html|lang\.js|style\.css|favicon\.ico|site\.webmanifest)',
               r'\1="/\2', s)
    return s.replace('<use href="/#', '<use href="#')


def shell(index):
    svg = index[index.index('<svg width="0"'):index.index("</svg>\n\n<header") + 6]
    header = absolute(index[index.index('<header class="top">'):index.index("</header>") + 9])
    footer = absolute(index[index.index("<footer>"):index.index("</footer>") + 9])
    head_links = absolute(index[index.index('  <link rel="icon"'):index.index('  <script type="application/ld+json">')])
    return svg, header, footer, head_links


_PATHS = {}


def art_path(key):
    """The public address of an article: its "path" (descriptive, for search) or, for older data, its key."""
    if key not in _PATHS:
        f = ROOT / "data" / "blog" / f"{key}.json"
        _PATHS[key] = (json.loads(f.read_text(encoding="utf-8")).get("path") or key) if f.exists() else key
    return _PATHS[key]


_SPATHS = {}


def series_path(slug):
    """The public address of a series page: its "path" (e.g. birsa-munda) or its slug."""
    if slug not in _SPATHS:
        f = ROOT / "data" / "series" / f"{slug}.json"
        _SPATHS[slug] = (json.loads(f.read_text(encoding="utf-8")).get("path") or slug) if f.exists() else slug
    return _SPATHS[slug]


def series_url(slug):
    return f"/{series_path(slug)}/"


def art_url(key):
    return f"/blog/{art_path(key)}/"


def redirect_page(new_url):
    """A tiny page at an article's old address that sends visitors and Google to the new one."""
    full = SITE + new_url
    return (f'<!doctype html>\n<html lang="hi"><head><meta charset="utf-8"><title>Gyaanoxa</title>'
            f'<link rel="canonical" href="{full}"><meta name="robots" content="noindex, follow">'
            f'<meta http-equiv="refresh" content="0; url={new_url}">'
            f'<script>location.replace("{new_url}" + location.hash)</script></head>'
            f'<body><p>This story has moved: <a href="{new_url}">{full}</a></p></body></html>\n')


def no_dashes(s):
    """The site never shows long dashes (they read like machine writing): "a — b" -> "a, b", "300–250" -> "300-250"."""
    s = re.sub(r"(\d)\s*[–—]\s*(\d)", r"\1-\2", s)
    return re.sub(r"\s*[—–]\s*", ", ", s)


def page(title, desc, url, image, body, ld, index, extra_js="", head="", og_type="website"):
    svg, header, footer, head_links = shell(index)
    return no_dashes(f"""<!doctype html>
<html lang="hi">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{e(title)}</title>
  <meta name="description" content="{e(desc)}">
  <meta name="theme-color" content="#13205C">
  <meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1">
  <meta name="author" content="Gyaanoxa">
  <link rel="canonical" href="{SITE}{url}">
  <link rel="alternate" hreflang="hi" href="{SITE}{url}">
  <link rel="alternate" hreflang="x-default" href="{SITE}{url}">
  <meta property="og:site_name" content="Gyaanoxa">
  <meta property="og:locale" content="hi_IN">
  <meta property="og:title" content="{e(title)}">
  <meta property="og:description" content="{e(desc)}">
  <meta property="og:image" content="{e(image)}">
  <meta property="og:image:alt" content="{e(title)}">
  <meta property="og:url" content="{SITE}{url}">
  <meta property="og:type" content="{og_type}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{e(title)}">
  <meta name="twitter:description" content="{e(desc)}">
  <meta name="twitter:image" content="{e(image)}">
{head}{head_links.replace('<link rel="stylesheet" href="/style.css">', '<link rel="stylesheet" href="/site.min.css?v=0">')}
  <script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
</head>
<body>

{svg}

{header}

<main class="sp">
{body}
</main>

{footer}

<script>
  document.querySelectorAll('.reveal').forEach(function (e) {{ e.classList.add('in'); }});
  // Video facade: the YouTube player loads only after a click (faster page, no YouTube cookies before that)
  document.querySelectorAll('.yt-facade').forEach(function (b) {{
    b.addEventListener('click', function () {{
      var f = document.createElement('iframe');
      f.src = 'https://www.youtube-nocookie.com/embed/' + b.dataset.id + '?autoplay=1&rel=0' + (b.dataset.t ? '&start=' + b.dataset.t : '');
      f.allow = 'accelerometer; autoplay; encrypted-media; gyroscope; picture-in-picture; fullscreen';
      f.allowFullscreen = true; f.title = b.getAttribute('aria-label') || 'Video';
      b.replaceWith(f);
    }});
  }});
  document.querySelectorAll('.chap[data-t]').forEach(function (a) {{
    a.addEventListener('click', function (ev) {{
      var b = document.querySelector('.yt-facade'); if (!b) return;
      ev.preventDefault(); b.dataset.t = a.dataset.t; b.click();
      document.querySelector('.player').scrollIntoView({{behavior: 'smooth', block: 'center'}});
    }});
  }});
{extra_js}
</script>
<script src="/lang.js" defer></script>
<script src="/theme.js" defer></script>
<script data-goatcounter="https://gyaanoxa.goatcounter.com/count" async src="https://gc.zgo.at/count.js"></script>
</body>
</html>
""")


QUIZ_JS = """
  // Quiz: pick an answer, see right / wrong and why; score at the end
  document.querySelectorAll('.quiz').forEach(function (q) {
    var done = 0, right = 0, total = q.querySelectorAll('.qq').length;
    q.querySelectorAll('.qq').forEach(function (item) {
      var a = +item.dataset.a;
      item.querySelectorAll('.opt').forEach(function (b, i) {
        b.addEventListener('click', function () {
          if (item.classList.contains('answered')) return;
          item.classList.add('answered'); done++;
          if (i === a) { right++; b.classList.add('ok'); } else { b.classList.add('no'); item.querySelectorAll('.opt')[a].classList.add('ok'); }
          if (done === total) {
            var s = q.querySelector('.score');
            s.textContent = right + ' / ' + total + (right === total ? '. शानदार! 🎉' : right >= total - 1 ? '. बहुत बढ़िया!' : '. वीडियो देखकर एक बार और कोशिश करें');
            s.hidden = false;
          }
        });
      });
    });
  });
"""


def when(at):
    try:
        t = datetime.fromisoformat(at)
    except Exception:
        return ""
    hh = t.hour % 12 or 12
    return f"{t.day} {MONTHS[t.month - 1]}, {hh} {'PM' if t.hour >= 12 else 'AM'} IST"


def facade(vid, title, img):
    return (f'<div class="player"><button class="yt-facade" type="button" data-id="{e(vid)}" aria-label="{e(title)}">'
            f'<img src="{e(img)}" alt="" width="960" height="540"><span class="big-play"><svg><use href="#i-play"/></svg></span>'
            f'</button></div>')


def series_page(d, public, index, all_series):
    from portal import icon as _icon

    def pi(name):       # icon with its own size and colour, so no page style can hide it
        return _icon(name).replace('class="ic-svg"', 'class="ic-svg" width="18" height="18" style="width:18px;height:18px;display:block;color:#17120A;stroke:#17120A;fill:none;stroke-width:2.4"')
    slug = d["slug"]
    full = d["full"]
    full_live = full.get("id") in public
    ftitle = public[full["id"]]["title"] if full_live else full["title"]
    hi_t = re.sub(r"\s*#\w+", "", ftitle).split(" | ")[0]
    first_cover = next((f"/assets/covers/{p['short']}.webp" for p in d["parts"]
                        if p.get("short") and (ROOT / "assets" / "covers" / f"{p['short']}.webp").exists()), "")
    if not first_cover:            # no own cover yet: the series art, else the first part's own picture
        art = ROOT / "assets" / f"{d['slug']}-art.webp"
        part1 = ROOT / "assets" / "parts" / f"{d['slug']}-part-1.webp"
        first_cover = (f"/assets/{d['slug']}-art.webp" if art.exists() else
                       f"/assets/parts/{d['slug']}-part-1.webp" if part1.exists() else "/assets/stacked.webp")
    image = f"{SITE}/assets/yt/{full['id']}.webp" if full_live and (ROOT / "assets" / "yt" / f"{full['id']}.webp").exists() else f"{SITE}/assets/og.jpg"

    if full_live:
        img = f"/assets/yt/{full['id']}.webp"
        player = facade(full["id"], hi_t, img)
        import links
        watch = links.buttons(full["id"], False)
    else:
        player = (f'<div class="player soon-box"><img src="{e(first_cover)}" alt="" width="540" height="960">'
                  f'<div><b>Full story coming soon</b><span>{e(when(full.get("at"))) or "Coming soon"}</span></div></div>')
        watch = '<a class="btn" href="https://www.youtube.com/@Gyaanoxa?sub_confirmation=1" target="_blank" rel="noopener"><svg><use href="#i-yt"/></svg>Subscribe</a>'

    chaps = ""
    if full_live and full.get("chapters"):
        chaps = '<ol class="chapters">' + "".join(
            f'<li><a class="chap" data-t="{t}" href="https://www.youtube.com/watch?v={e(full["id"])}&t={t}s" target="_blank" rel="noopener">'
            f'<span class="ts">{t // 60}:{t % 60:02d}</span>{e(n)}</a></li>' for t, n in full["chapters"]) + "</ol>"

    bdir = ROOT / "data" / "blog"
    cards = []
    for p in d["parts"]:
        live = p.get("short") in public
        cov = f"/assets/covers/{p['short']}.webp" if p.get("short") and (ROOT / "assets" / "covers" / f"{p['short']}.webp").exists() else ""
        if not cov and (ROOT / "assets" / "parts" / f"{slug}-part-{p['n']}.webp").exists():
            cov = f"/assets/parts/{slug}-part-{p['n']}.webp"
        img = (f'<img loading="lazy" src="{cov}" alt="" width="540" height="960">' if cov else f'<span class="pc-n">{p["n"]}</span>') +             ('<span class="play"><svg><use href="#i-play"/></svg></span>' if live else "")
        short_url = f"https://www.youtube.com/shorts/{e(p['short'])}"
        art = art_url(f"{slug}-part-{p['n']}") if (bdir / f"{slug}-part-{p['n']}.json").exists() else ""
        import links as L
        links = (f'<a class="pc-s live" href="{short_url}" target="_blank" rel="noopener">{pi("play")}Watch</a>' if live
                 else f'<span class="pc-s soon">{pi("clock")}{e(when(p.get("at")) or "Soon")}</span>') + \
            (f'<a class="pc-s read" href="{art}">{pi("book")}Read article</a>' if art else "") + (L.icons(p["short"], True) if live else "")
        pic = f'<a class="pc-img" href="{short_url}" target="_blank" rel="noopener" aria-label="{e(p["topic"])}">{img}</a>' if live             else f'<a class="pc-img" href="{art}" aria-label="{e(p["topic"])}">{img}</a>' if art else f'<div class="pc-img">{img}</div>'
        title = f'<a href="{art}">{e(p["topic"])}</a>' if art else e(p["topic"])
        cards.append(f'<div class="pcard">{pic}<div class="pc-body"><div class="pc-k">Part {p["n"]} of {len(d["parts"])}{" · Live" if live else " · Soon"}</div>'
                     f'<h3>{title}</h3><p>{e(p["hook"])}</p><div class="pc-links">{links}</div></div></div>')

    tl = "".join(f'<li><b>{e(a)}</b><span>{e(b)}</span></li>' for a, b in d.get("timeline", []))
    facts = "".join(f"<li>{e(f)}</li>" for f in d.get("facts", []))
    quiz = "".join(
        f'<div class="qq" data-a="{q["a"]}"><p class="qt">{i}. {e(q["q"])}</p><div class="opts">'
        + "".join(f'<button class="opt" type="button">{e(o)}</button>' for o in q["o"])
        + f'</div><p class="why">{e(q["why"])}</p></div>' for i, q in enumerate(d.get("quiz", []), 1))
    from portal import icard
    rest = [o for o in all_series if o["slug"] != slug]
    others = ('<div class="ixg ixg-keep">' + "".join(icard("layers", o["title_hi"], f'{o["title_en"]}, {len(o["parts"])} parts', series_url(o["slug"])) for o in rest) 
        + icard("clock", "History timeline", "All stories on one timeline.", "/timeline/") + "</div>" if rest else "")
    ot = ''

    reads = ""
    fs = bdir / f"{slug}-full-story.json"
    if fs.exists():
        a = json.loads(fs.read_text(encoding="utf-8"))
        n = len(" ".join([a.get("intro", "")] + [x for sec in a["sections"] for x in sec["paras"]]).split())
        reads = (f'  <section class="read-band">\n    <div class="wrap"><a class="rb" href="{art_url(slug + '-full-story')}">'
                 f'<div><p class="eyebrow">Read · {max(2, round(n / 180))} min</p>'
                 f'<h2>{e(re.sub(r"[ ]*#[A-Za-z0-9_]+", "", a["title"]).split(" | ")[0])}</h2>'
                 f'<p class="sub">Every part in one article, with dates and the people in the story. Each part also has its own article in the cards above.</p></div>'
                 f'<span class="btn">Read the full story →</span></a></div>\n  </section>\n')
    poster = ""   # the release poster band was removed from the series pages
    body = f"""  <section class="sp-hero">
    <div class="wrap sp-grid">
      <div>
        <p class="crumbs"><a href="/">Gyaanoxa</a> › <a href="/series/">Series</a> › {e(d["title_en"])}</p>
        <p class="eyebrow">{e(d.get("era", ""))} · {e(d.get("years", ""))}</p>
        <h1>{e(d["title_hi"])}</h1>
        <p class="sp-en">{e(d["title_en"])} · {len(d["parts"])} parts + full video</p>
        <p class="lead">{e(d.get("intro_hi", ""))}</p>
        <div class="actions">{watch}<a class="btn ghost" href="#quiz">Play the quiz</a></div>
        <div class="cb">
          <span><i class="cb-i">{pi("play")}</i><em><b>{len(d["parts"])}</b><small>Short parts</small></em></span>
          <span><i class="cb-i">{pi("film")}</i><em><b>1</b><small>Full video</small></em></span>
          <span><i class="cb-i">{pi("help")}</i><em><b>{len(d.get("quiz", []))}</b><small>Quiz questions</small></em></span>
          <span><i class="cb-i">{pi("calendar")}</i><em><b class="cb-t">{e(d.get("years", "")) or e(d.get("era", ""))}</b><small>{"Years" if any(ch.isdigit() for ch in d.get("years", "")) else "When"}</small></em></span>
        </div>
        {f'<p class="place"><i>{pi("compass")}</i>{e(d.get("place", ""))}</p>' if d.get("place") else ''}
      </div>
      <div>{player}{chaps}</div>
    </div>
  </section>

  <nav class="jumpbar" aria-label="On this page"><div class="wrap"><a href="#episodes">Episodes</a><a href="#events">Key events</a>{'<a href="#quiz">Quiz</a>' if d.get("quiz") else ''}<a href="#more-series">More series</a></div></nav>

{poster}  <section id="episodes">
    <div class="wrap">
      <div class="head"><div><p class="eyebrow">Episodes</p><h2>The story, part by part</h2>
      <p class="sub">One part each day. After the last part, the whole story as one video.</p></div></div>
      <div class="parts">
{chr(10).join(cards)}
      </div>
    </div>
  </section>

{reads}
  <section id="events">
    <div class="wrap two">
      <div>
        <p class="eyebrow">Key dates</p><h2>Key events</h2>
        <ol class="vt">{tl}</ol>
      </div>
      <div>
        <p class="eyebrow">What the sources say</p><h2>Facts &amp; sources</h2>
        <ul class="sp-facts">{facts}</ul>
        <p class="src">Source: <a href="{e(d["source"]["url"])}" target="_blank" rel="noopener">{e(d["source"]["title"])}</a> (Wikipedia) and the texts it cites.</p>
      </div>
    </div>
  </section>

  <section id="quiz">
    <div class="wrap">
      <div class="quiz">
        <p class="eyebrow">Quiz</p><h2>How much do you remember?</h2>
        <p class="sub">5 questions. Every answer is in this story.</p>
        {quiz}
        <p class="score" hidden></p>
      </div>
    </div>
  </section>

  <section id="more-series">
    <div class="wrap">
      <div class="head"><div><p class="eyebrow">More series</p><h2>Keep exploring</h2></div>{ot}</div>
      <div class="portal">{others}</div>
    </div>
  </section>"""

    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Gyaanoxa", "item": SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": d["title_en"], "item": f"{SITE}/{slug}/"}]},
        {"@type": "CreativeWorkSeries", "name": d["title_hi"], "alternateName": d["title_en"], "inLanguage": "hi",
         "url": f"{SITE}/{slug}/", "publisher": {"@type": "Organization", "name": "Gyaanoxa", "url": SITE}}]}
    if full_live:
        v = public[full["id"]]
        ld["@graph"].append({"@type": "VideoObject", "name": re.sub(r"\s*#\w+", "", v["title"]), "description": d.get("about_en") or d["title_en"],
                             "thumbnailUrl": [f"https://i.ytimg.com/vi/{full['id']}/maxresdefault.jpg"], "uploadDate": v["published"],
                             "embedUrl": f"https://www.youtube-nocookie.com/embed/{full['id']}", "contentUrl": f"https://www.youtube.com/watch?v={full['id']}",
                             "inLanguage": "hi"})
    desc = (d.get("about_en") or d["title_en"])[:300]
    kw = [d["title_hi"], d["title_en"], f"{d['title_en']} in Hindi", f"{slug} history in Hindi", "भारत का इतिहास",
          "Indian history in Hindi", "science in Hindi", "space facts in Hindi", "technology in Hindi", "रहस्य", "ज्ञान", "Gyaanoxa"]
    head = f'  <meta name="keywords" content="{e(", ".join(kw))}">' + chr(10)
    return page(d.get("seo_title") or f"{d['title_hi']} | {d['title_en']} | Gyaanoxa", d.get("seo_desc") or desc,
                series_url(slug), image, body, ld, index, QUIZ_JS, head)


def timeline_page(tl, public, index):
    def target(ev):
        l = ev["link"]
        if l.startswith("article:"):
            return art_url(l[8:]), "Article", ""
        if l.startswith("/"):
            return f'{l}/', "Series", ""
        if l in public:
            k = ev.get("kind", "video")
            return (f"https://www.youtube.com/shorts/{l}" if k == "short" else f"https://www.youtube.com/watch?v={l}"), ("Short" if k == "short" else "Video"), ' target="_blank" rel="noopener"'
        return "", "", ""
    import inner
    from portal import icon as pic
    blocks, jump = [], []
    for n, era in enumerate(tl["eras"], 1):
        evs = sorted((x for x in tl["events"] if era["from"] <= x["year"] < era["to"]), key=lambda v: v["year"])
        if not evs:
            continue
        cards = []
        for x in evs:
            href, kind, tgt = target(x)
            inner_html = ('<span class="tev-y">' + pic("calendar") + e(x["label"]) + "</span><b>" + e(x["title"]) + "</b><small>" + e(x["en"]) + "</small>"
                          + ('<span class="tev-k">' + e(kind) + " " + pic("arrow") + "</span>" if href else ""))
            cards.append(f'<a class="tev" href="{e(href)}"{tgt}>{inner_html}</a>' if href else f'<div class="tev">{inner_html}</div>')
        rng = evs[0]["label"] + (" to " + evs[-1]["label"] if len(evs) > 1 else "")
        sec = inner.section(f"Era {n} · {len(evs)} moments", era["name"] + " · " + era["en"], rng,
                            '<div class="tlg">' + "".join(cards) + "</div>", alt=n % 2 == 0)
        blocks.append(sec.replace('<section class="ps', f'<section id="era-{n}" data-era="{n}" class="ps', 1))
        jump.append(f'<a href="#era-{n}">{e(era["en"])}</a>')
    fest = []
    for x in tl.get("festivals", []):
        href, kind, tgt = target(x)
        if href:
            fest.append(inner.icard("flame", x["title"], x["en"], href).replace('<a class="ix" href=', '<a class="ix"' + tgt + " href=", 1))
    _ys = [x["year"] for x in tl["events"]]
    _span = (f"{abs(min(_ys))} BCE" if min(_ys) < 0 else str(min(_ys))) + " to " + str(max(_ys))
    body = inner.banner("Timeline", "Indian history timeline", "Indian History Timeline",
                        "Every Gyaanoxa story in its own time, from the kings of Magadha to independent India. The timeline grows with every new video.",
                        [("calendar", str(len(tl["events"])), "Moments from our stories"), ("layers", str(len(tl["eras"])), "Eras of Indian history"),
                         ("clock", _span, "First story to the latest")])
    bar = '<nav class="jumpbar" aria-label="Eras"><div class="wrap">' + "".join(jump) + ('<a href="#festivals">Festivals</a>' if fest else "") + "</nav>".replace("</nav>", "</div></nav>")
    festsec = (inner.section("Festivals", "Festival stories", "", '<div class="ixg ixg-3 ixg-keep">' + "".join(fest) + "</div>").replace('<section class="ps', '<section id="festivals" class="ps', 1)
               if fest else "")
    body = inner.wrap(body + bar + "".join(blocks) + festsec + inner.follow())
    ld = {"@context": "https://schema.org", "@type": "ItemList", "name": "Indian history timeline | Gyaanoxa",
          "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": x["en"]} for i, x in enumerate(sorted(tl["events"], key=lambda v: v["year"]))]}
    return page("भारतीय इतिहास की टाइमलाइन | Indian History Timeline",
                "Gyaanoxa's stories of Indian history on one timeline: Magadha, the Mauryas, Ashoka, the Koh-i-Noor, Sardar Patel and more.",
                "/timeline/", f"{SITE}/assets/og.jpg", body, ld, index)


def build(public):
    index = (ROOT / "build" / "shell.html").read_text(encoding="utf-8")
    series = [json.loads(f.read_text(encoding="utf-8")) for f in sorted((ROOT / "data" / "series").glob("*.json"))]
    order = {"ajatashatru": 0, "ashoka": 1, "diwali": 2}
    series.sort(key=lambda s: order.get(s["slug"], 9))
    urls = []
    for d in series:
        out = ROOT / series_path(d["slug"]) / "index.html"
        out.parent.mkdir(exist_ok=True)
        out.write_text(series_page(d, public, index, series), encoding="utf-8", newline="\n")
        urls.append(series_url(d["slug"]))
        for old in [d["slug"]] + list(d.get("aliases", [])):      # earlier addresses redirect to the new one
            if old != series_path(d["slug"]):
                (ROOT / old).mkdir(exist_ok=True)
                (ROOT / old / "index.html").write_text(redirect_page(series_url(d["slug"])), encoding="utf-8", newline="\n")
    tl = json.loads((ROOT / "data" / "timeline.json").read_text(encoding="utf-8"))
    (ROOT / "timeline").mkdir(exist_ok=True)
    (ROOT / "timeline" / "index.html").write_text(timeline_page(tl, public, index), encoding="utf-8", newline="\n")
    urls.append("/timeline/")
    return urls
