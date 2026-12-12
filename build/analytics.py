"""Google Analytics 4 on every page. It counts every visit (it sets its own cookies, the privacy page says so).
build.py calls apply() as the last step, after every page is written; running it twice changes nothing.
Pages that still carry the earlier consent-notice version of the tag are cleaned and tagged again."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GA_ID = "G-QHSZL6Y5QY"
MARK = "<!-- ga4 -->"
SKIP = ("preview", "node_modules", ".git", "build")

HEAD = MARK + """
<script async src="https://www.googletagmanager.com/gtag/js?id=%s"></script>
<script>
window.dataLayer = window.dataLayer || [];
function gtag(){dataLayer.push(arguments);}
gtag('js', new Date());
gtag('config', '%s', {anonymize_ip: true});
</script>
<!-- /ga4 -->
""" % (GA_ID, GA_ID)

OLD_HEAD = re.compile(re.escape(MARK) + r"(?:(?!<!-- ga4 -->).)*?<!-- /ga4 -->\n"
                      r"|" + re.escape(MARK) + r"(?:(?!<!-- ga4 -->).)*?</script>\s*<script async src=\"https://www\.googletagmanager\.com/gtag/js\?id=[^\"]+\"></script>\n", re.S)
OLD_BODY = re.compile(r'<div id="gx-consent".*?document\.getElementById\(\'gx-no\'\)\.onclick=function\(\)\{set\(\'no\'\);\};\}\)\(\);\n</script>\n', re.S)


def apply():
    """Put the tag in every real page (not the redirect stubs, not the unlinked preview). Returns the number of pages."""
    n = 0
    for f in ROOT.rglob("*.html"):
        rel = f.relative_to(ROOT).parts
        if rel[0] in SKIP:
            continue
        t = f.read_text(encoding="utf-8")
        if "This story has moved" in t or ('content="noindex' in t and "/search/" not in f.as_posix()):
            continue
        if '<meta charset="utf-8">' not in t:
            continue
        old = t
        t = OLD_BODY.sub("", OLD_HEAD.sub("", t))
        t = t.replace('<meta charset="utf-8">', '<meta charset="utf-8">\n' + HEAD, 1)
        if t != old:
            f.write_text(t, encoding="utf-8", newline="\n")
            n += 1
    return n
