# Static layers for the 2560x1440 layout: page chrome with holes, speaker ring, captions, terminal cards.
# usage: layers.py <edit.json>   (needs Playwright with Chrome; the logo path is relative to ./layers)
import json, pathlib, re
from html import escape as esc   # the edit file is plain text: nothing from it may reach the page as markup
from playwright.sync_api import sync_playwright
import sys
E=json.load(open(sys.argv[1])); CAP=E["captions"]; TERM={k:tuple(v) for k,v in E.get("terminal",{}).items()}; WHO=list(E["speakers"]); BR=E["brand"]
assert all(re.fullmatch(r"[A-Za-z0-9_-]+",k) for k in TERM), "terminal keys: letters, digits, _ and - only"
D=pathlib.Path("layers").resolve(); D.mkdir(exist_ok=True)
caps=[t for k in WHO for (_,_,t) in CAP[k]]
PX,PY,PW,PH=52,152,2000,1125; TX,TW,TH,T1,T2=2080,428,550,152,727
css="""@import url('https://fonts.googleapis.com/css2?family=Geist:wght@400;500;600&family=Geist+Mono:wght@400;500&family=Bricolage+Grotesque:wght@500&display=block');
*{margin:0;box-sizing:border-box}html,body{background:transparent;font-family:Geist,sans-serif;color:#0B1719}
#f{position:relative;width:2560px;height:1440px}svg{position:absolute;inset:0}
.hd{position:absolute;left:52px;top:50px;display:flex;align-items:center;gap:18px;font:500 46px/1 'Bricolage Grotesque';letter-spacing:-.01em}.hd img{width:58px;height:58px}
.nt{position:absolute;right:52px;top:70px;font:400 26px/1 Geist;color:#51656A}
.nm{position:absolute;left:2100px;padding:10px 18px;border-radius:12px;background:rgba(255,255,255,.92);font:500 26px/1 Geist}
.ring{width:428px;height:550px;border-radius:26px;border:6px solid #0B7075}
.cap{width:2560px;height:150px;display:flex;align-items:center;justify-content:center;font:500 46px/1.25 Geist;text-align:center;padding:0 160px;letter-spacing:-.01em}
.tm{width:1180px;border-radius:18px;background:#0B1719;color:#E8EFEE;padding:24px 30px 28px;font:400 29px/1.5 'Geist Mono',monospace;box-shadow:0 16px 40px rgba(11,23,25,.22);margin:50px}
.tm small{display:block;font:500 18px/1 Geist;color:#8FA3A6;margin-bottom:14px;letter-spacing:.02em}.tm b{font-weight:400;color:#8FA3A6}.ok{color:#7BE0C3}.no{color:#FF9D8F}"""
frame=f"""<div id=f><svg width=2560 height=1440><defs><mask id=m><rect width=2560 height=1440 fill=white />
<rect x={PX} y={PY} width={PW} height={PH} rx=26 fill=black /><rect x={TX} y={T1} width={TW} height={TH} rx=26 fill=black /><rect x={TX} y={T2} width={TW} height={TH} rx=26 fill=black /></mask></defs>
<rect width=2560 height=1440 fill="#F6F9F8" mask="url(#m)"/><rect x={PX+.5} y={PY+.5} width={PW-1} height={PH-1} rx=26 fill=none stroke="#D9E2E0" stroke-width=1.5 /></svg>
<div class=hd><img src="{esc(BR["logo"],True)}">{esc(BR["name"])}</div><div class=nt>{esc(BR.get("note",""))}</div>
<div class=nm style="top:{T1+TH-66}px">{esc(E["speakers"][WHO[0]]["label"])}</div><div class=nm style="top:{T2+TH-66}px">{esc(E["speakers"][WHO[1]]["label"])}</div></div>"""
def term(cmd,out):
    o="<div>&nbsp;</div>" if out is None else f'<div class="{"ok" if out.startswith("Paid") else "no"}">{esc(out)}</div>'
    return f'<div class=tm><small>Agent, in the terminal</small><div><b>$</b> {esc(cmd)}</div>{o}</div>'
with sync_playwright() as p:
    b=p.chromium.launch(channel="chrome"); c=b.new_context(viewport={"width":2560,"height":1440},java_script_enabled=False).new_page()
    (D/"f.html").write_text(f"<style>{css}</style>"+frame); c.goto("file://"+str(D/"f.html")); c.wait_for_timeout(1800); c.screenshot(path=str(D/"chrome.png"),omit_background=True)
    (D/"c.html").write_text(f"<style>{css}</style><div class=ring id=ring></div>"+"".join(f"<div class=cap id=c{i}>{esc(t)}</div>" for i,t in enumerate(caps))+"".join(f"<div id=t{k} style='display:inline-block'>{term(*v)}</div><br>" for k,v in TERM.items())); c.goto("file://"+str(D/"c.html")); c.wait_for_timeout(1800)
    c.locator("#ring").screenshot(path=str(D/"ring.png"),omit_background=True)
    for i in range(len(caps)): c.locator(f"#c{i}").screenshot(path=str(D/f"cap{i}.png"),omit_background=True)
    for k in TERM: c.locator(f"#t{k}").screenshot(path=str(D/f"term-{k}.png"),omit_background=True)
    b.close()
json.dump(caps,open(D/"caps.json","w")); print("layers ok",len(caps))
