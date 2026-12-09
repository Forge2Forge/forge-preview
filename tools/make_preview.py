"""Builds the preview copy of forge2forge.com.

Usage: python3 tools/make_preview.py /path/to/Website/index.html
Writes index.html at the root of this repo: the live site, plus
- a "Preview" bar, a Start a Forge link and section, and a Feedback button
- no app install, no auto-update, no service worker, no notifications
- big files (video, icons) loaded from the live site instead of copied
"""
import sys, re, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
src = pathlib.Path(sys.argv[1]).read_text(encoding="utf-8")
s = src

def rep(old, new, count=1):
    global s
    if old not in s:
        sys.exit(f"Could not find: {old[:80]!r}")
    s = s.replace(old, new, count)

# --- head: no manifest, no search engines, live-site icons
s = re.sub(r'<link rel="manifest"[^>]*>\s*', '', s)
rep('<head>', '<head>\n<meta name="robots" content="noindex, nofollow">', 1)
LIVE = "https://forge2forge.com/"
# icons are copied into this repo's icons/ folder, so relative paths work as-is
rep('poster="forge-bg-poster.jpg"', 'poster="'+LIVE+'forge-bg-poster.jpg"')
rep('data-src="forge-bg.mp4"', 'data-src="'+LIVE+'forge-bg.mp4"')


# --- Share button: share the preview link and its own QR code, not the live site
rep('src="icons/qr.png"', 'src="qr-preview.png?v=1"')
rep('id="shareTitle">Share Forge2Forge', 'id="shareTitle">Share the Preview')
rep('<p class="qr-url">forge2forge.com</p>', '<p class="qr-url">preview.forge2forge.com</p>')
rep("const url='https://forge2forge.com/';", "const url='https://preview.forge2forge.com/';")
rep("const data={title:'Forge2Forge',text:'Just a couple of messed-up guys, livin’ in a messed-up world, talkin’ about how we do it all for the glory of God.',url};",
    "const data={title:'Forge2Forge Preview',text:'Help us test the new Forge from Forge2Forge. Sample data only — tap Feedback to tell us what you think.',url};")


# --- footer: trademark claim and confidential-beta line
s = re.sub(r'<small>&copy; <span id="yr"></span> Forge2Forge\. All glory to God\..*?</small>',
  '<small>&copy; <span id="yr"></span> Forge2Forge&trade;. All glory to God. All rights reserved.<br>Confidential beta preview &mdash; please don&#39;t share without permission. &nbsp;&middot;&nbsp; <a href="#" class="get-app app-link">Get the App</a> &nbsp;&middot;&nbsp; <a href="#" class="share-app app-link">Share the preview</a></small>', s, count=1, flags=re.S)
if 'Confidential beta preview' not in s: sys.exit('footer not replaced')
# --- Forge2Forge(TM) in the page title
s = s.replace('<title>Forge2Forge Podcast</title>', '<title>Forge2Forge&trade; Podcast &middot; Preview</title>', 1)


# --- refresh button (home-screen app): load a fresh copy, bypassing the phone's cache
rep("setTimeout(()=>location.reload(),400);", "setTimeout(()=>location.replace(location.pathname+'?r='+Date.now()),400);")
# --- home-screen name for the preview, so it isn't confused with the real app
s = s.replace('<meta name="apple-mobile-web-app-title" content="Forge2Forge">', '<meta name="apple-mobile-web-app-title" content="F2F Preview">', 1)


# --- home-screen status bar: solid black so the Preview bar and menu are never under the clock/battery
s = s.replace('<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">', '<meta name="apple-mobile-web-app-status-bar-style" content="black">', 1)

# --- installable preview: its own manifest and icons (name "F2F Preview"), Get the App turned back on
rep('<head>\n<meta name="robots"', '<head>\n<link rel="manifest" href="manifest.webmanifest">\n<meta name="robots"')

# --- Get the App box: talk about the preview app
s = s.replace('id="appTitle">Get the Forge2Forge App', 'id="appTitle">Get the Preview App', 1)
s = s.replace('<p>The Forge2Forge shield will show up on your home screen like any other app.</p>', '<p>A shield named <b>F2F Preview</b> will show up on your home screen. Tap the round arrow at the top to get the newest version anytime.</p>', 1)
s = s.replace('<p>The Forge2Forge shield will show up with your other apps.</p>', '<p>A shield named <b>F2F Preview</b> will show up with your other apps. Tap the round arrow at the top to get the newest version anytime.</p>', 1)
s = s.replace('Open <b>forge2forge.com</b> on your iPhone or Android phone', 'Open <b>preview.forge2forge.com</b> on your iPhone or Android phone', 1)

# --- Newest Episodes: latest episode + the next two (3 across), then the More button; no old "Detours" placeholder
i = s.find('id="latestGrid"'); j = s.find('</div>\n    <div class="ep-more">', i)
if i < 0 or j < 0: sys.exit('latestGrid not found')
s = s[:i] + 'id="latestGrid">\n      <a class="ep plate" href="https://www.youtube.com/@forge2forge/videos" target="_blank" rel="noopener"><div class="thumb pv-thumb"><img src="icons/icon-512.png" alt=""></div><div class="meta"><h4>Newest episodes</h4><small>Loading from YouTube…</small></div></a>\n    ' + s[j:]
rep('<div class="ep-grid two" id="latestGrid">', '<div class="ep-grid" id="latestGrid">')
rep("if(f){ $('latestGrid').innerHTML=full.slice(0,2).map(card).join(''); }", "if(f){ $('latestGrid').innerHTML=full.slice(0,3).map(card).join(''); }")
rep("new Set(full.slice(0,2).map(v=>v.id))", "new Set(full.slice(0,3).map(v=>v.id))")

# If YouTube can't be reached from the preview address, fall back to a built-in copy of the episode list
import json as _json, base64 as _b64
_eps = _json.load(open(pathlib.Path(__file__).parent/'episodes_fallback.json', encoding='utf-8'))
rep("load().then(vids=>{", "const PV_EPS=" + _json.dumps(_eps, ensure_ascii=False) + ";\n  load().catch(()=>null).then(v=>(v&&v.length)?v:PV_EPS.map(x=>({...x,thumb:x.thumb||`https://i.ytimg.com/vi/${x.id}/maxresdefault.jpg`}))).then(vids=>{")

# About photo: use the copy with the word "Detours!!" removed
_k = '<div class="studio reveal"><img src="data:image/webp;base64,'
_i = s.find(_k); _j = s.find('"', _i + len(_k))
if _i < 0: sys.exit('about photo not found')
s = s[:_i] + _k + _b64.b64encode(open(pathlib.Path(__file__).parent/'about-photo.webp', 'rb').read()).decode() + s[_j:]
# --- switch off auto-update, install, service worker and notifications
rep("async function check(){", "async function check(){return;")
rep("try{ if('serviceWorker' in navigator && location.protocol==='https:'){", "try{ if(false){")
rep("if(live&&supported){", "if(false){")

# --- hero button next to Watch Episodes
rep('Watch Episodes</a>', 'Watch Episodes</a>\n      <div class="pv-two">'
    '<a class="btn btn-steel pv-men" href="forge/?side=b"><span class="pv-l1">&#128293; Start or Join a Forge</span> <small>(For Men)</small></a>'
    '<a class="btn btn-steel pv-women" href="forge/?side=s"><span class="pv-l1">&#128293; Start or Join a Forge</span> <small>(For Women)</small></a></div>')

# --- menu link
rep('<a href="#contact">Contact</a>\n    </div>', '<a href="forge/" class="pv-forge-link">Start a Forge</a>\n      <a href="#contact">Contact</a>\n    </div>')

# --- Start a Forge section, before Contact
SECTION = '''
<section id="start-a-forge">
  <div class="wrap">
    <div class="sec-head reveal">
      <div class="eyebrow">New &middot; Preview</div>
      <a href="forge/" class="pv-h-link"><h2>Start or Join a Forge</h2></a>
      <p>A private place for 4&ndash;6 brothers (or sisters) to build a plan, check in every day and keep each other honest &mdash; before, during and after Re:generation.</p>
    </div>
    <div class="pv-grid reveal">
      <a href="forge/" class="plate pv-card"><b>Build your plan</b><span>Name what's in the fire, pick your daily commitments and boundaries, and anchor it in Scripture.</span></a>
      <a href="forge/" class="plate pv-card"><b>Check in every day</b><span>Thirty seconds: how'd you do, and how hot is the fire? Your Forge sees it.</span></a>
      <a href="forge/" class="plate pv-card"><b>Answer together</b><span>One honest question a day. Nobody sees the answers until they post their own.</span></a>
      <a href="forge/" class="plate pv-card"><b>Never alone</b><span>"I'm in the fire" alerts your brothers, your pastor, or crisis help in one tap.</span></a>
    </div>
    <div class="pv-beta reveal"><b>&#9888; Beta test &middot; feedback only</b>This is a test version for feedback. Please don't enter real or sensitive information &mdash; use made-up names and answers. Nothing you type is sent to us or stored on any server; it stays only on your own phone.</div>
    <p class="pv-conf reveal"><b>Confidential beta.</b> Forge2Forge&trade; and The Forge are works in progress by Forge2Forge. &copy; 2026 Forge2Forge. All rights reserved. This preview is shared privately for testing &mdash; please don't share the link, screenshots, or ideas from it without permission.</p>
    <div class="pv-ctas reveal">
      <div class="pv-two pv-two-big">
        <a class="btn btn-fire pv-big" href="forge/?side=b"><span class="pv-l1">&#128293; Start or Join a Forge</span> <small>(For Men)</small></a>
        <a class="btn pv-big pv-women-solid" href="forge/?side=s"><span class="pv-l1">&#128293; Start or Join a Forge</span> <small>(For Women)</small></a>
      </div>
    </div>
    <p class="pv-small reveal">Free &middot; private &middot; brothers with brothers, sisters with sisters. &nbsp;<a href="#" data-pvfb>Send feedback</a></p>
  </div>
</section>

<div class="hot-bar"></div>

'''
rep('<section id="contact">', SECTION + '<section id="contact">')

# --- preview bar, feedback button and feedback form
EXTRA_CSS = '''
<style>
.notify-btn{display:none!important}
.pv-bar{position:fixed;top:0;left:0;right:0;z-index:1000;height:26px;display:flex;align-items:center;justify-content:center;gap:8px;
  font-family:'Barlow Condensed',sans-serif;font-weight:600;letter-spacing:.1em;text-transform:uppercase;font-size:.74rem;
  color:#dfe9ff;background:rgba(32,44,70,.96);border-bottom:1px solid rgba(150,180,255,.35)}
body{padding-top:26px}
#nav{top:26px!important}
.pv-forge-link{color:var(--flame)!important}
@media (min-width:861px){#links{gap:1.25rem}#links a{white-space:nowrap;letter-spacing:.1em}}
@media (min-width:861px) and (max-width:1100px){#links{gap:.7rem}#links a{font-size:.8rem;letter-spacing:.05em}}
@media (max-width:860px){#links{top:98px}}
.pv-grid{display:grid;grid-template-columns:repeat(4,1fr);gap:1rem;margin-top:2rem}
.pv-card{padding:1.2rem 1.2rem 1.3rem;display:flex;flex-direction:column;gap:.45rem}
.pv-card b{font-family:Cinzel,serif;font-size:1.05rem;color:#ffd27a}
.pv-card span{color:var(--muted);font-size:.95rem;line-height:1.45}
.pv-ctas{display:flex;gap:1rem;flex-wrap:wrap;margin-top:2rem;justify-content:center}
.pv-big{font-size:1.15rem;padding:1.05rem 2rem}
.pv-small{text-align:center;color:var(--muted);font-size:.9rem;margin-top:1rem}
.pv-small a{color:var(--flame)}
.pv-beta{max-width:640px;margin:1.4rem auto 0;padding:.9rem 1.1rem;border-radius:10px;font-size:.92rem;line-height:1.5;color:#e7eeff;background:rgba(40,52,80,.6);border:1px solid rgba(150,180,255,.45);text-align:left}
.pv-conf{max-width:640px;margin:.9rem auto 0;font-size:.8rem;line-height:1.5;color:var(--muted);text-align:center}
.pv-beta b{display:block;font-family:'Barlow Condensed',sans-serif;letter-spacing:.12em;text-transform:uppercase;font-size:.82rem;color:#bcd0ff;margin-bottom:.25rem}
.pv-h-link{text-decoration:none;color:inherit;display:inline-block}
.pv-h-link:hover h2{filter:brightness(1.15)}
a.pv-card{text-decoration:none;color:inherit;transition:transform .2s,box-shadow .2s}
a.pv-card:hover{transform:translateY(-3px)}
.pv-two{display:flex;flex-direction:column;gap:.7rem;align-items:center;width:100%;flex-basis:100%;margin-top:.2rem}
.pv-two .btn small{font-size:.8em;opacity:.85;margin-left:.25rem;letter-spacing:.08em}
.pv-men,.pv-women{-webkit-backdrop-filter:blur(10px) saturate(1.4);backdrop-filter:blur(10px) saturate(1.4);border-radius:10px!important;border-width:1px!important}
.pv-men{background:linear-gradient(180deg,rgba(255,190,90,.34),rgba(255,106,26,.20))!important;border-color:rgba(255,200,120,.75)!important;color:#fff1d6!important;
  box-shadow:inset 0 1px 0 rgba(255,255,255,.35),inset 0 -10px 22px rgba(255,106,26,.18),0 8px 26px rgba(255,106,26,.30)!important;text-shadow:0 1px 6px rgba(120,40,0,.6)}
.pv-women{background:linear-gradient(180deg,rgba(255,170,215,.34),rgba(255,61,142,.20))!important;border-color:rgba(255,170,215,.8)!important;color:#ffe9f3!important;
  box-shadow:inset 0 1px 0 rgba(255,255,255,.35),inset 0 -10px 22px rgba(255,61,142,.18),0 8px 26px rgba(255,61,142,.30)!important;text-shadow:0 1px 6px rgba(110,0,50,.6)}
.pv-men:hover,.pv-women:hover{filter:brightness(1.12)}
.pv-two-big{gap:1rem}
#latestGrid a.ep{text-decoration:none;color:inherit}\n.pv-thumb{display:grid;place-items:center;background:#0c0b0a}
.pv-thumb img{width:45%!important;height:auto!important;object-fit:contain!important;filter:drop-shadow(0 0 18px rgba(190,220,255,.35))}
.pv-l1{display:inline-flex;align-items:center;gap:.45rem;white-space:nowrap}
.pv-flame{display:inline-block;filter:hue-rotate(-42deg) saturate(1.35) brightness(1.08)}
.pv-women-solid{background:linear-gradient(135deg,#ff5fa2,#ffb3d4);color:#2a0614;box-shadow:0 6px 24px rgba(255,95,162,.35)}
@media (min-width:700px){.pv-two{width:auto}.pv-two .btn{width:520px;justify-content:center}}
@media (max-width:699px){.pv-two .btn{flex-direction:column;gap:.15rem;width:100%;max-width:360px;justify-content:center;text-align:center;font-size:.95rem;letter-spacing:.08em;white-space:nowrap;padding:.8rem 1rem}
  .pv-two .btn small{display:block;margin:0;font-size:.78rem;letter-spacing:.14em}}
#start-a-forge{padding-top:80px}
@media (max-width:900px){.pv-grid{grid-template-columns:1fr 1fr}}
@media (max-width:560px){.pv-grid{grid-template-columns:1fr}}
.pv-fbk{position:fixed;z-index:80;left:16px;bottom:calc(18px + env(safe-area-inset-bottom));height:42px;padding:0 15px;border-radius:21px;
  display:flex;align-items:center;gap:6px;font-family:'Barlow Condensed',sans-serif;font-weight:700;letter-spacing:.08em;text-transform:uppercase;font-size:.85rem;
  color:#dfe9ff;background:rgba(32,44,70,.94);border:1px solid rgba(150,180,255,.45);box-shadow:0 6px 16px rgba(0,0,0,.5);cursor:pointer}
.pv-modal{position:fixed;inset:0;z-index:1100;background:rgba(0,0,0,.7);display:flex;align-items:flex-end;justify-content:center}
.pv-modal[hidden]{display:none}
.pv-sheet{width:100%;max-width:480px;max-height:92vh;overflow:auto;background:linear-gradient(180deg,#24201c,#151311);border-top:1px solid rgba(255,166,43,.45);
  border-radius:18px 18px 0 0;padding:20px 18px calc(22px + env(safe-area-inset-bottom));color:#ece8e3;font-family:Barlow,system-ui,sans-serif}
@media (min-width:700px){.pv-modal{align-items:center}.pv-sheet{border-radius:16px;border:1px solid rgba(255,166,43,.35)}}
.pv-sheet h3{font-family:Cinzel,serif;font-size:1.3rem;margin:0;background:linear-gradient(180deg,#fff1c4,#ffb444 55%,#ff7a1a);-webkit-background-clip:text;background-clip:text;color:transparent}
.pv-sheet .pv-top{display:flex;justify-content:space-between;align-items:center}
.pv-sheet .pv-x{background:none;border:0;color:#a8a29b;font-size:1.4rem;cursor:pointer}
.pv-sheet p{color:#a8a29b;font-size:.92rem;margin:.4rem 0 .9rem}
.pv-sheet label{display:block;font-family:'Barlow Condensed',sans-serif;text-transform:uppercase;letter-spacing:.12em;font-size:.78rem;color:#c9a878;font-weight:600;margin:.9rem 0 .4rem}
.pv-opts{display:flex;flex-wrap:wrap;gap:8px}
.pv-opts button{padding:8px 13px;border-radius:20px;border:1px solid rgba(201,168,120,.3);background:rgba(255,255,255,.02);color:#ece8e3;font:inherit;font-size:.92rem;cursor:pointer}
.pv-opts button.on{border-color:#ffa62b;background:rgba(255,166,43,.14);color:#ffe2a6}
.pv-sheet select,.pv-sheet textarea,.pv-sheet input{width:100%;box-sizing:border-box;background:#0e0d0c;border:1px solid rgba(201,168,120,.25);border-radius:10px;padding:10px 12px;color:#ece8e3;font:inherit}
.pv-send{width:100%;justify-content:center;margin-top:1rem}
.pv-note{text-align:center;font-size:.78rem;color:#6f6a64;margin-top:.6rem}
</style>
'''
FEEDBACK_HTML = '''
<div class="pv-bar">Preview &middot; for testers only &middot; <a href="#" data-pvfb style="color:#fff">send feedback</a></div>
<button class="pv-fbk" type="button" data-pvfb>&#128161; Feedback</button>
<div class="pv-modal" id="pvModal" hidden>
  <div class="pv-sheet" role="dialog" aria-modal="true" aria-labelledby="pvTitle">
    <div class="pv-top"><h3 id="pvTitle">Send feedback</h3><button class="pv-x" type="button" aria-label="Close" data-pvclose>&times;</button></div>
    <p>Thanks for testing. Every idea helps &mdash; this goes straight to Jeff and Tyler.</p>
    <label>What kind?</label>
    <div class="pv-opts" id="pvTypes"><button type="button" class="on">Idea</button><button type="button">Confusing</button><button type="button">Something broke</button><button type="button">Love this</button></div>
    <label for="pvSection">About which part?</label>
    <select id="pvSection"></select>
    <label for="pvText">Tell us</label>
    <textarea id="pvText" rows="5" placeholder="What would make this better? What was confusing? What do you love?"></textarea>
    <input id="pvName" type="text" placeholder="Your name (optional)" style="margin-top:.6rem">
    <button class="btn btn-fire pv-send" type="button" id="pvSend">Send feedback</button>
    <div class="pv-note">Opens your email app with your feedback filled in. Just tap Send.</div>
  </div>
</div>
<script>
(()=>{
  const SECTIONS=[["top","Home / top of page"],["about","About"],["latest","Newest episodes"],["hosts","Hosts"],["resources","Resources / Find a Church"],
    ["watch","All episodes"],["process","The Forge (process)"],["start-a-forge","Start a Forge"],["contact","Contact"],["","Whole site"]];
  const m=document.getElementById('pvModal'), sel=document.getElementById('pvSection'), txt=document.getElementById('pvText'), nm=document.getElementById('pvName');
  sel.innerHTML=SECTIONS.map(([id,t])=>`<option value="${t}">${t}</option>`).join('');
  let type='Idea';
  document.getElementById('pvTypes').addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;
    type=b.textContent;[...b.parentNode.children].forEach(x=>x.classList.toggle('on',x===b));});
  function current(){let best='Home / top of page';const mid=innerHeight*0.4;
    for(const [id,t] of SECTIONS){if(!id)continue;const el=document.getElementById(id);if(!el)continue;
      if(el.getBoundingClientRect().top<=mid)best=t;}return best;}
  document.addEventListener('click',e=>{
    if(e.target.closest('[data-pvfb]')){e.preventDefault();if(!txt.value)sel.value=current();m.hidden=false;setTimeout(()=>txt.focus(),50);}
    if(e.target.closest('[data-pvclose]')||e.target===m){m.hidden=true;}
  });
  addEventListener('keydown',e=>{if(e.key==='Escape')m.hidden=true});
  document.getElementById('pvSend').addEventListener('click',()=>{
    const t=txt.value.trim(); if(!t){txt.focus();return;}
    const body=`${t}\\n\\n—\\nType: ${type}\\nPart: ${sel.value}\\nFrom: ${nm.value.trim()||'(no name)'}\\nPage: Forge2Forge site preview\\nDevice: ${navigator.userAgent}`;
    location.href=`mailto:coupleofmessedupguys@forge2forge.com?subject=${encodeURIComponent('[Forge Preview] '+type+' — Site: '+sel.value)}&body=${encodeURIComponent(body)}`;
    txt.value=''; m.hidden=true;
  });
})();
</script>
'''
rep('</head>', EXTRA_CSS + '</head>')
idx = s.rfind('</body>')
s = s[:idx] + FEEDBACK_HTML + s[idx:]

# --- pink fire icon on the women's buttons
PINK_FLAME = '<span class="pv-flame">&#128293;</span>'
s = s.replace('href="forge/?side=s"><span class="pv-l1">&#128293; ', 'href="forge/?side=s"><span class="pv-l1">'+PINK_FLAME+' ')

(ROOT / "index.html").write_text(s, encoding="utf-8")
print("wrote", ROOT / "index.html", len(s), "bytes")
