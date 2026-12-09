#!/usr/bin/env python3
"""Stamp the preview pages with a new build number before publishing.

Each page checks the live copy when it opens (and when you come back to it).
If the live build number is newer, the page reloads itself, so testers always
see the latest version without tapping refresh.

Run from the repo folder:  python3 tools/stamp.py
"""
import pathlib, re, time

ROOT = pathlib.Path(__file__).resolve().parent.parent
PAGES = [ROOT / "index.html", ROOT / "forge" / "index.html"]
BUILD = time.strftime("%Y%m%d%H%M%S")

CHECK = """<script>/* auto-update: reload when a newer build is live */(function(){var M=document.querySelector('meta[name="forge-build"]');if(!M)return;var cur=M.content,busy=0;function chk(){if(busy)return;busy=1;fetch(location.pathname+'?vchk='+Date.now(),{cache:'no-store'}).then(function(r){return r.ok?r.text():''}).then(function(t){var m=t.match(/name="forge-build" content="([^"]+)"/);if(!m||m[1]===cur)return;var k='forge-build-tried';try{if(sessionStorage.getItem(k)===m[1])return;sessionStorage.setItem(k,m[1])}catch(e){}var q=new URLSearchParams(location.search);q.delete('vchk');q.set('r',m[1]);location.replace(location.pathname+'?'+q.toString()+location.hash)}).catch(function(){}).then(function(){busy=0})}chk();document.addEventListener('visibilitychange',function(){if(!document.hidden)chk()});addEventListener('pageshow',function(e){if(e.persisted)chk()});})();</script>"""

for p in PAGES:
    s = p.read_text(encoding="utf-8")
    meta = f'<meta name="forge-build" content="{BUILD}">'
    if 'name="forge-build"' in s:
        s = re.sub(r'<meta name="forge-build" content="[^"]*">', meta, s, count=1)
    else:
        s = s.replace("</head>", meta + "\n" + CHECK + "\n</head>", 1)
    if "auto-update: reload when a newer build is live" not in s:
        s = s.replace(meta, meta + "\n" + CHECK, 1)
    p.write_text(s, encoding="utf-8")
    print("stamped", p.relative_to(ROOT), BUILD)
