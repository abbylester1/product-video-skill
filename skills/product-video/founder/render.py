# Founder demo build, 2560x1440: a screen panel with a moving view and a drawn cursor, two live speaker tiles, captions.
# usage: render.py <edit.json> <out.mp4> [seconds | k/n]   k/n renders one section, picture only; 0/0 makes the audio and stops (see render_all.sh)
#   (run inside the project folder; see references/founder-route.md)
import sys, os, re, json, math, subprocess, numpy as np
from PIL import Image, ImageDraw
E=json.load(open(sys.argv[1])); OUT=sys.argv[2]; A3=sys.argv[3] if len(sys.argv)>3 else ''; PART=[int(x) for x in A3.split('/')] if '/' in A3 else None; LIMIT=float(A3) if A3 and not PART else None
SP=E["speakers"]; WHO=list(SP); SEG=[tuple(x) for x in E["segments"]]; CAP=E["captions"]; LOOP=E["loops"]; SCR=E["screens"]
EV={int(k):[tuple(tuple(y) if isinstance(y,list) and y and y[0] in ("fit","box") else y for y in e) for e in v] for k,v in E["events"].items()}
W,H,FPS=2560,1440,30; PX,PY,PW,PH=52,152,2000,1125; TX,TW,TH=2080,428,550; TY={WHO[0]:152,WHO[1]:727}; BG=np.array([0xF6,0xF9,0xF8],np.float32)
def run(a):
    r=subprocess.run(a,capture_output=True,text=True)
    if r.returncode: print(" ".join(a)[:2000]); print(r.stderr[-1500:]); sys.exit(1)
    return r
# ---- timeline: for speakers with trim_pauses, long pauses are trimmed, each kept stretch is a "run"
def quiet(wav):
  o=subprocess.run(["ffmpeg","-i",wav,"-af","silencedetect=n=-40dB:d=0.5","-f","null","-"],capture_output=True,text=True).stderr
  ss=[float(x) for x in re.findall(r"silence_start: ([0-9.]+)",o)]; se=[float(x) for x in re.findall(r"silence_end: ([0-9.]+)",o)]+[1e9]
  sp=[]; t=0.0
  for x,y in zip(ss,se):
    if x>t+0.05: sp.append((t,x))
    t=y
  return sp
SPEECH={w:quiet(SP[w]["audio"]) for w in WHO if SP[w].get("trim_pauses")}
def pieces(who,a,b):
    ps=[]
    for x,y in SPEECH[who]:
        x,y=max(a,x-0.2),min(b,y+0.25)
        if y-x<0.15: continue
        if ps and x-ps[-1][1]<0.7: ps[-1][1]=y
        else: ps.append([x,y])
    return ps or [[a,b]]
segs=[]; T=0.0; runs={w:[] for w in WHO}
for n,(who,a,b) in enumerate(SEG):
    ps=pieces(who,a,b) if who in SPEECH else [[a,b]]; T0=T
    for x,y in ps: runs[who].append((T,T+(y-x),x)); T+=y-x
    segs.append(dict(n=n,who=who,a=a,b=b,ps=ps,T0=T0,T1=T))
TOTAL=T; NF=int(round((LIMIT or TOTAL)*FPS))
def remap(s,t):   # a time in the speaker's recording -> time in the film
    acc=s["T0"]
    for x,y in s["ps"]:
        if t<=x: return acc
        if t<y: return acc+(t-x)
        acc+=y-x
    return acc
if not PART or PART==[0,0]:
    # ---- audio
    parts=[]
    for s in segs:
        src=SP[s["who"]]["audio"]; inp=[]; f=[]
        for i,(x,y) in enumerate(s["ps"]):
            inp+=["-ss",f"{x:.3f}","-t",f"{y-x:.3f}","-i",src]; f.append(f"[{i}:a]afade=t=in:d=0.03,afade=t=out:st={max(0,y-x-0.04):.3f}:d=0.04[a{i}]")
        f.append("".join(f"[a{i}]" for i in range(len(s["ps"])))+f"concat=n={len(s['ps'])}:v=0:a=1[a]"); p=f"au{s['n']:02d}.wav"; parts.append(p)
        run(["ffmpeg","-v","error","-y",*inp,"-filter_complex",";".join(f),"-map","[a]","-ar","48000","-ac","2",p])
    open("aulist.txt","w").write("".join(f"file '{p}'\n" for p in parts)); run(["ffmpeg","-v","error","-y","-f","concat","-safe","0","-i","aulist.txt","-af",f"afade=t=in:d=0.2,afade=t=out:st={TOTAL-0.5:.3f}:d=0.5","audio.wav"])
if PART==[0,0]: print('audio ok',round(TOTAL,2)); sys.exit()
N0,N1=(0,NF) if not PART else (NF*PART[0]//PART[1],NF*(PART[0]+1)//PART[1])
# ---- tiles
RAW={w:np.memmap(SP[w]["tile"],np.uint8,"r").reshape(-1,TH,TW,3) for w in WHO}
def fr(who,t):
    A=RAW[who]; x=min(max(t*FPS,0),len(A)-1.001); i=int(x); w=x-i
    return A[i].astype(np.float32) if w<0.02 else A[i]*(1-w)+A[i+1]*w
def loop(who,T):
    a,b=LOOP[who]; per=(b-a)*2.6; return fr(who,a+(b-a)*(1-math.cos(2*math.pi*T/per))/2)
XF,XC=0.22,0.12
def tile(who,T):
    R=runs[who]; cur=None
    for i,(s,e,src) in enumerate(R):
        if s<=T<e: cur=i; break
    if cur is not None:
        s,e,src=R[cur]; f=fr(who,src+(T-s))
        if cur>0 and abs(R[cur-1][1]-s)<1e-6 and T-s<XC:      # soft cut between two takes of the same person
            ps,pe,psrc=R[cur-1]; w=(T-s)/XC; f=f*w+fr(who,psrc+(T-ps))*(1-w)
        return f,1.0
    for i,(s,e,src) in enumerate(R):                       # hand-over: fade between listening loop and live
        if 0<s-T<=XF and not (i>0 and abs(R[i-1][1]-s)<1e-6): w=1-(s-T)/XF; return fr(who,src+(T-s))*w+loop(who,T)*(1-w),w
        if 0<=T-e<XF and not (i+1<len(R) and abs(R[i+1][0]-e)<1e-6): w=1-(T-e)/XF; return fr(who,src+(T-s))*w+loop(who,T)*(1-w),w
    return loop(who,T),0.0
# ---- screens
BOX=json.load(open(SCR["dir"]+"/boxes.json")); IM={}; PW_={}
for k in set(e[2] for v in EV.values() for e in v if e[0]=="scr"):
    IM[k]=Image.open(f"{SCR['dir']}/{k}.png").convert("RGB"); PW_[k]=SCR["css_width"].get(k,SCR["css_width"]["default"])
TABS=BOX.get("_shared",{})   # boxes that sit in the same place on every screen, such as side navigation
def box(key,name): return (BOX[key].get(name) or TABS[name])
def cam(key,spec):
    pw=PW_[key]; ph=IM[key].height*pw/IM[key].width
    if spec=="full": return (0.0,0.0,float(pw),pw*9/16)
    if spec[0]=="box": x,y,w,h=spec[1]; cx,cy=x+w/2,y+h/2; w=max(w,h*16/9)
    else:
        bs=[box(key,n) for n in spec[1]]; x0=min(b[0] for b in bs); y0=min(b[1] for b in bs); x1=max(b[0]+b[2] for b in bs); y1=max(b[1]+b[3] for b in bs)
        w=max(spec[3],x1-x0+2*spec[2],(y1-y0+2*spec[2])*16/9); cx,cy=(x0+x1)/2,(y0+y1)/2
    w=min(w,pw); h=w*9/16; x=min(max(cx-w/2,0),pw-w); y=min(max(cy-h/2,0),max(ph-h,0)); return (x,y,w,h)
ev=[]
for n,L in EV.items():
    for e in L: ev.append((remap(segs[n],e[1]),)+e[:1]+e[2:])
ev.sort(key=lambda e:e[0])
ease=lambda u: 0.5-0.5*math.cos(math.pi*min(max(u,0),1))
def view(key,c):
    s=IM[key].width/PW_[key]; return np.asarray(IM[key].resize((PW,PH),Image.LANCZOS,box=(c[0]*s,c[1]*s,(c[0]+c[2])*s,(c[1]+c[3])*s)),np.float32)
TERMIM={k:np.asarray(Image.open(f"layers/term-{k}.png").convert("RGBA"),np.float32) for k in E.get("terminal",{})}
def arrow(sz=76):
    im=Image.new("RGBA",(sz*2,sz*2),(0,0,0,0)); d=ImageDraw.Draw(im); P=[(0,0),(0,1.0),(0.26,0.76),(0.44,1.16),(0.60,1.09),(0.42,0.70),(0.74,0.70)]
    d.polygon([(8+x*sz*1.1,8+y*sz*1.1) for x,y in P],fill=(11,23,25,255),outline=(255,255,255,255),width=5); return im.resize((sz,sz),Image.LANCZOS)
ARROW=arrow()
clicks=[(e[0],e[2]) for e in ev if e[1]=="click"]
# ---- static layers
CH=np.asarray(Image.open("layers/chrome.png").convert("RGBA"),np.float32); CHA=CH[...,3:]/255; CHRGB=CH[...,:3]
RING=np.asarray(Image.open("layers/ring.png").convert("RGBA"),np.float32); caps=json.load(open("layers/caps.json")); CAPIM={}
capev=[]
for s in segs:
    for ca,cb,t in CAP[s["who"]]:
        if min(cb,s["b"])-max(ca,s["a"])>0.45: capev.append((remap(s,max(ca,s["a"])),remap(s,min(cb,s["b"]))+(0.2 if s["who"] in SPEECH else 0),caps.index(t)))
for i in range(len(capev)-1):
    if capev[i][1]>capev[i+1][0]: capev[i]=(capev[i][0],capev[i+1][0],capev[i][2])
def capim(i):
    if i not in CAPIM: CAPIM[i]=np.asarray(Image.open(f"layers/cap{i}.png").convert("RGBA"),np.float32)
    return CAPIM[i]
def over(dst,src,op=1.0):   # dst float rgb region, src float rgba
    a=src[...,3:]/255*op; dst*= (1-a); dst+=src[...,:3]*a
enc=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-",*([] if PART else ["-i","audio.wav"]),"-c:v","libx264","-crf","17","-preset","medium","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-shortest","-movflags","+faststart",OUT],stdin=subprocess.PIPE)
key=None; c0=c1=None; cT=0; cD=1; prev=None; xfT=-9; term=None; termT=-9; oldterm=None; ei=0; cache=(None,None); curpos=(700.0,420.0); log=[]
for n in range(N1):
    T=n/FPS
    def camnow(): 
        u=ease((T-cT)/cD) if cD>0 else 1; return tuple(a+(b-a)*u for a,b in zip(c0,c1))
    while ei<len(ev) and ev[ei][0]<=T:
        e=ev[ei]; ei+=1
        if e[1]=="scr":
            if key is not None and e[2]!=key: prev=(key,camnow()); xfT=e[0]
            key=e[2]; c0=c1=cam(key,e[3]); cT=e[0]; cD=0
        elif e[1]=="cam": c0=camnow(); c1=cam(key,e[2]); cT=e[0]; cD=e[3]
        elif e[1]=="term": oldterm=term; term=e[2]; termT=e[0]
    if n<N0: continue
    c=camnow(); sig=(key,tuple(round(v,2) for v in c))
    if cache[0]==sig: P=cache[1].copy()
    else: P=view(key,c); cache=(sig,P.copy())
    if T-xfT<0.3 and prev: w=ease((T-xfT)/0.3); P=P*w+view(*prev)*(1-w)
    # cursor: glides to each click, pulses, then leaves
    for ct,name in clicks:
        if ct-1.0<=T<ct+0.45:
            b=box(key if T<ct else (prev[0] if prev and T-xfT<0.5 else key),name) if True else None; tx,ty=b[0]+b[2]*0.5,b[1]+b[3]*0.55
            u=ease((T-(ct-1.0))/0.8); sx,sy=tx+230,ty+190; px,py=sx+(tx-sx)*u,sy+(ty-sy)*u
            X=(px-c[0])/c[2]*PW; Y=(py-c[1])/c[3]*PH; op=min(1,(T-(ct-1.0))/0.15,(ct+0.45-T)/0.15)
            if 0<=X<PW-60 and 0<=Y<PH-60:
                if T>=ct:
                    r=int(14+70*(T-ct)/0.45); L=Image.new("RGBA",(2*r+8,2*r+8),(0,0,0,0)); ImageDraw.Draw(L).ellipse((4,4,2*r+4,2*r+4),outline=(11,112,117,int(220*(1-(T-ct)/0.45))),width=6)
                    x0,y0=int(X)-r-4,int(Y)-r-4; x1,y1=max(x0,0),max(y0,0); x2,y2=min(x0+L.width,PW),min(y0+L.height,PH)
                    if x2>x1 and y2>y1: over(P[y1:y2,x1:x2],np.asarray(L,np.float32)[y1-y0:y2-y0,x1-x0:x2-x0])
                A=np.asarray(ARROW,np.float32)[:PH-int(Y),:PW-int(X)]; over(P[int(Y):int(Y)+A.shape[0],int(X):int(X)+A.shape[1]],A,op)
    for k_,t_,fade in ((term,termT,True),(oldterm,termT,False)):
        if k_ is None: continue
        u=min(1,(T-t_)/0.2); op=u if fade else (1-u if term is None else 0)
        if op>0: I=TERMIM[k_]; over(P[PH-I.shape[0]:PH,0:I.shape[1]],I,op)
    F=np.empty((H,W,3),np.float32); F[:]=BG; F[PY:PY+PH,PX:PX+PW]=P
    for who in WHO:
        tl,act=tile(who,T); y=TY[who]; F[y:y+TH,TX:TX+TW]=tl
    F*=(1-CHA); F+=CHRGB*CHA
    for who in WHO:
        act=0.0
        for s,e,_ in runs[who]:
            if s-XF<=T<e+XF: act=max(act,min(1,(T-(s-XF))/XF,(e+XF-T)/XF))
        if act>0: y=TY[who]; over(F[y:y+TH,TX:TX+TW],RING,act)
    for a,b,i in capev:
        if a<=T<b: over(F[1283:1433],capim(i),min(1,(T-a)/0.1,(b-T)/0.1,1)); break
    g=min(1,T/0.5,(NF/FPS-T)/0.7) if not LIMIT else min(1,T/0.5)
    if g<1: F=F*g+BG*(1-g)
    enc.stdin.write(np.clip(F,0,255).astype(np.uint8).tobytes())
    if n%300==0: print("frame",n,"/",NF,flush=True)
enc.stdin.close(); enc.wait(); json.dump({"total":TOTAL,"segs":[(s["n"],s["who"],round(s["T0"],2),round(s["T1"],2)) for s in segs],"events":[(round(e[0],2),e[1],str(e[2])) for e in ev],"caps":[(round(a,2),round(b,2),caps[i]) for a,b,i in capev]},open("timeline.json" if not PART or PART[0]==0 else os.devnull,"w"),indent=0); print("done",OUT,round(TOTAL,1))
