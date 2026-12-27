# Full-screen opening, 2560x1440, five seconds: logo, headline and one line, then up to three figures fade in.
# usage: opening.py <edit.json> <opening.mp4>   (needs Playwright with Chrome; text comes from "brand" and "opening")
import json, pathlib, subprocess, sys
from html import escape as esc
from playwright.sync_api import sync_playwright
E=json.load(open(sys.argv[1])); B,O=E["brand"],E["opening"]; D=pathlib.Path("layers").resolve(); D.mkdir(exist_ok=True)
assert len(O["figures"])<=3, "three figures at most: the opening is read in five seconds"
figs="".join(f"<div><b>{esc(v)}</b><p>{esc(t)}</p></div>" for v,t in O["figures"])
html=f"""<style>@import url('https://fonts.googleapis.com/css2?family=Geist:wght@400;500&family=Bricolage+Grotesque:wght@500&display=block');
*{{margin:0;box-sizing:border-box}}body{{width:1280px;height:720px;background:#F6F9F8;font-family:Geist,sans-serif;color:#0B1719;position:relative;overflow:hidden}}
.lg{{position:absolute;left:72px;top:56px;display:flex;align-items:center;gap:10px;font:500 26px/1 'Bricolage Grotesque'}}.lg img{{width:32px;height:32px}}
h1{{position:absolute;left:72px;top:150px;font:500 92px/1.02 'Bricolage Grotesque';letter-spacing:-.025em}}h1 span{{display:block;color:#5C7075}}
.ld{{position:absolute;left:72px;top:366px;width:760px;font:400 24px/1.45 Geist;color:#51656A}}
.st{{position:absolute;left:72px;top:528px;width:1136px}}.st small{{display:block;font:500 15px/1 Geist;color:#51656A;margin-bottom:16px}}
.r{{display:grid;grid-template-columns:repeat(3,1fr);border-top:1px solid #D9E2E0}}.r div{{padding:16px 22px 0 0}}.r div+div{{padding-left:22px;border-left:1px solid #D9E2E0}}
.r b{{display:block;font:500 40px/1 'Bricolage Grotesque';letter-spacing:-.02em;font-variant-numeric:tabular-nums}}.r p{{font:400 18px/1.4 Geist;color:#51656A;margin-top:10px}}

</style><div class=lg><img src="{esc(B['logo'],True)}">{esc(B['name'])}</div>
<h1>{esc(O['headline'][0])}<span>{esc(O['headline'][1])}</span></h1><p class=ld>{esc(O['line'])}</p>
<div class=st><small>{esc(O['figures_label'])}</small><div class=r>{figs}</div></div>"""
with sync_playwright() as p:
    b=p.chromium.launch(channel="chrome"); c=b.new_context(viewport={"width":1280,"height":720},device_scale_factor=2,java_script_enabled=False).new_page()
    for n,extra in (("open-a","<style>.st{visibility:hidden}</style>"),("open-b","")):
        (D/f"{n}.html").write_text(html+extra); c.goto((D/f"{n}.html").as_uri()); c.wait_for_timeout(700); c.screenshot(path=str(D/f"{n}.png"))
    b.close()
bg="color=0xF6F9F8"
subprocess.run(["ffmpeg","-v","error","-y",*sum((["-loop","1","-framerate","30","-t","5","-i",str(D/f"{n}.png")] for n in ("open-a","open-b")),[]),"-filter_complex",
  f"[1]format=rgba,fade=t=in:st=1.3:d=0.6:alpha=1[b];[0][b]overlay=format=auto,format=yuv420p,fade=t=in:st=0:d=0.5:{bg},fade=t=out:st=4.55:d=0.45:{bg}[v]","-map","[v]","-r","30","-c:v","libx264","-crf","17","-pix_fmt","yuv420p",sys.argv[2]],check=True)
