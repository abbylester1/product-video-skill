# A person cut out of their video and placed over a new backdrop, as a 428x550 portrait tile (raw rgb24, 30 fps).
# usage: person_tile.py <frames dir> <masks dir> <backdrop image> <out.raw>
# frames: ffmpeg -i in.mp4 -vf fps=30 frames/%05d.jpg ; masks: person_mask <frames> <masks> (macOS Vision, see person_mask.swift)
import sys, numpy as np, os
from PIL import Image, ImageFilter
FR,MK,BGP,OUTP=sys.argv[1:5]
CW,CH=428,550; W,H=Image.open(os.path.join(FR,sorted(os.listdir(FR))[0])).size   # the source must be at least 428x550
bg=np.asarray(Image.open(BGP).convert("RGB").resize((CW,CH),Image.LANCZOS)).astype(np.float32)
WARM=np.array([1.035,1.0,0.955],np.float32)   # colour match to the other speaker; set to 1,1,1 for none
n=len([f for f in os.listdir(MK) if f.endswith(".png")]); out=open(OUTP,"wb"); prev=None; yy=None; xx=None
for i in range(1,n+1):
    f=np.asarray(Image.open(f"{FR}/{i:05d}.jpg").convert("RGB")).astype(np.float32)
    m=np.asarray(Image.open(f"{MK}/{i:05d}.png").convert("L").resize((W,H)).filter(ImageFilter.GaussianBlur(1.2))).astype(np.float32)/255
    rows=np.where(m.mean(1)>0.04)[0]; top=int(rows[0]) if len(rows) else 300
    hx=np.where(m[top:top+150].mean(0)>0.2)[0]; cx=float(hx.mean()) if len(hx) else W/2
    yy=top if yy is None else yy+0.04*(top-yy); xx=cx if xx is None else xx+0.04*(cx-xx)   # follow the head, slowly
    Y0=int(min(max(yy-78,0),H-CH)); X0=int(min(max(xx-0.5*CW,0),W-CW)); f=np.clip(f[Y0:Y0+CH,X0:X0+CW]*WARM,0,255); m=m[Y0:Y0+CH,X0:X0+CW]
    if prev is not None: m=0.65*m+0.35*prev
    prev=m; k=m[...,None]; out.write((f*k+bg*(1-k)).astype(np.uint8).tobytes())
out.close(); print("tile frames",n)
