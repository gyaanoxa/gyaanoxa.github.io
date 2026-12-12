"""Google Analytics 4 for every page, with Consent Mode: nothing is stored and nothing is measured with cookies
until the visitor presses "Allow" in the small notice at the bottom. The choice is kept in localStorage.
build.py calls apply() as the last step, after every page is written; running it twice changes nothing."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GA_ID = "G-QHSZL6Y5QY"
MARK = "<!-- ga4 -->"
SKIP = ("preview", "node_modules", ".git", "build")

HEAD = MARK + """
<script>
window.dataLayer = window.dataLayer || [];
function gtag(){dataLayer.push(arguments);}
gtag('consent', 'default', {analytics_storage: 'denied', ad_storage: 'denied', ad_user_data: 'denied', ad_personalization: 'denied'});
try { if (localStorage.getItem('gx_consent') === 'yes') gtag('consent', 'update', {analytics_storage: 'granted'}); } catch (e) {}
gtag('js', new Date());
gtag('config', '%s', {anonymize_ip: true});
</script>
<script async src="https://www.googletagmanager.com/gtag/js?id=%s"></script>
""" % (GA_ID, GA_ID)

BODY = """<div id="gx-consent" hidden style="position:fixed;left:12px;right:12px;bottom:12px;z-index:9999;max-width:560px;margin:0 auto;padding:12px 14px;background:#13205C;color:#fff;border-radius:10px;font:14px/1.4 system-ui,sans-serif;box-shadow:0 4px 18px rgba(0,0,0,.35)">
<span>We count visits with Google Analytics to see which stories are read. It sets cookies only if you allow it. <a href="/privacy.html" style="color:#F5B820">Privacy</a></span>
<span style="display:block;margin-top:8px"><button id="gx-yes" style="margin-right:8px;padding:6px 14px;border:0;border-radius:6px;background:#F5B820;color:#13205C;font-weight:700;cursor:pointer">Allow</button><button id="gx-no" style="padding:6px 14px;border:1px solid #fff;border-radius:6px;background:none;color:#fff;cursor:pointer">No thanks</button></span>
</div>
<script>
(function(){var box=document.getElementById('gx-consent');if(!box)return;var c=null;try{c=localStorage.getItem('gx_consent');}catch(e){}
if(!c)box.hidden=false;
function set(v){try{localStorage.setItem('gx_consent',v);}catch(e){}box.hidden=true;if(v==='yes')gtag('consent','update',{analytics_storage:'granted'});}
document.getElementById('gx-yes').onclick=function(){set('yes');};document.getElementById('gx-no').onclick=function(){set('no');};})();
</script>
"""


def apply():
    """Put the tag in every real page (not the redirect stubs, not the unlinked preview). Returns the number of pages."""
    n = 0
    for f in ROOT.rglob("*.html"):
        rel = f.relative_to(ROOT).parts
        if rel[0] in SKIP:
            continue
        t = f.read_text(encoding="utf-8")
        if MARK in t or "This story has moved" in t or 'content="noindex' in t and "/search/" not in f.as_posix():
            continue
        if '<meta charset="utf-8">' not in t or "</body>" not in t:
            continue
        t = t.replace('<meta charset="utf-8">', '<meta charset="utf-8">\n' + HEAD, 1).replace("</body>", BODY + "</body>", 1)
        f.write_text(t, encoding="utf-8", newline="\n")
        n += 1
    return n
