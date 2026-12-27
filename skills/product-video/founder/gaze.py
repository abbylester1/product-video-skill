# Lift a reader's head and gaze toward the camera with LivePortrait, only as far as they are looking down.
# Frames where they already look at the camera keep their own eyes. Blinks are left alone.
# usage (from the folder that holds a LivePortrait checkout): gaze.py <video> <x> <y> <out.raw> [a:b ...]
#   <x> <y>: top-left of a 640x640 square around the face. a:b are frame ranges at 30 fps; leave out for the whole video.
# Output: 640x640 rgb24 at 30 fps, same length as the video; frames outside the ranges are copied as recorded.
# Licence: LivePortrait's code is MIT, but the InsightFace detection models it downloads are for non-commercial research only.
import sys, os, shutil, subprocess, time, numpy as np, torch, cv2
SRC,X0,Y0,outp=os.path.abspath(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),os.path.abspath(sys.argv[4]); CROP=outp+".crop"; S=640
PITCH,EY,TARGET=-10.0,4.0,0.27
subprocess.run(["ffmpeg","-v","error","-y","-i",SRC,"-an","-vf",f"fps=30,crop={S}:{S}:{X0}:{Y0}","-f","rawvideo","-pix_fmt","rgb24",CROP],check=True)
shutil.copyfile(CROP,outp); ARGS=sys.argv[5:] or [f"0:{os.path.getsize(CROP)//(S*S*3)}"]
os.chdir("LivePortrait"); sys.path.insert(0,os.getcwd())
from src.config.inference_config import InferenceConfig
from src.config.crop_config import CropConfig
from src.live_portrait_pipeline import LivePortraitPipeline
from src.utils.crop import prepare_paste_back, paste_back
from src.utils.camera import get_rotation_matrix
from src.utils.retargeting_utils import calc_eye_close_ratio

# 3D grid sampling on the GPU: torch 2.3 has no MPS kernel for it and falls back to the CPU
import torch.nn.functional as TF
_gs=TF.grid_sample
def grid_sample(x,g,mode="bilinear",padding_mode="zeros",align_corners=None):
    if x.dim()!=5 or x.device.type!="mps" or mode!="bilinear" or padding_mode!="zeros": return _gs(x,g,mode=mode,padding_mode=padding_mode,align_corners=align_corners)
    B,Cc,D,Hh,Ww=x.shape; out=0; fl=x.reshape(B,Cc,-1); sh=g.shape[1:4]
    p=[((g[...,a]+1)*(n-1)/2 if align_corners else ((g[...,a]+1)*n-1)/2).reshape(B,-1) for a,n in ((0,Ww),(1,Hh),(2,D))]
    lo=[torch.floor(v) for v in p]
    for dz in (0,1):
        for dy in (0,1):
            for dx in (0,1):
                c=[lo[0]+dx,lo[1]+dy,lo[2]+dz]; w=1
                for v,q in zip(p,c): w=w*(1-(v-q).abs())
                ok=(c[0]>=0)&(c[0]<Ww)&(c[1]>=0)&(c[1]<Hh)&(c[2]>=0)&(c[2]<D)
                ix=(c[2].clamp(0,D-1)*Hh+c[1].clamp(0,Hh-1))*Ww+c[0].clamp(0,Ww-1)
                out=out+torch.gather(fl,2,ix.long()[:,None].expand(-1,Cc,-1))*(w*ok)[:,None]
    return out.reshape(B,Cc,*sh)
TF.grid_sample=grid_sample; torch.nn.functional.grid_sample=grid_sample
P=LivePortraitPipeline(inference_cfg=InferenceConfig(), crop_cfg=CropConfig()); W=P.live_portrait_wrapper; C=P.cropper
for ARG in ARGS:
  LIST=[int(x) for x in ARG.split(',')] if ',' in ARG else range(*[int(x) for x in ARG.split(':')])
  A=np.memmap(CROP,np.uint8,"r").reshape(-1,S,S,3); N=len(A); seq=isinstance(LIST,range); t0=time.time(); ema=gw=None; bad=0
  O=np.memmap(outp,np.uint8,"r+",shape=(N,S,S,3)); WARM=8 if seq else 0
  todo=list(range(max(0,LIST[0]-WARM),LIST[0]))+list(LIST)
  with torch.no_grad():
      for q,i in enumerate(todo):
          if seq and q>WARM and i>LIST[0] and np.abs(A[i,100:400:4,150:500:4].astype(int)-A[i-1,100:400:4,150:500:4]).mean()<0.4: O[i]=O[i-1]; continue   # a repeated webcam frame
          img=A[i].copy()
          try:
              ci=C.crop_source_image(img, C.crop_cfg); I=W.prepare_source(ci['img_crop_256x256']); xi=W.get_kp_info(I)
              r=float(np.mean(calc_eye_close_ratio(ci['lmk_crop'][None]))); g=float((xi['exp'][0,11,1]+xi['exp'][0,15,1])/2)
              u=float(np.clip((g+0.002)/0.010,0,1)); u=u*u*(3-2*u)      # 0 = already looking up, 1 = reading
              if seq: gw=u if gw is None else gw+0.2*(u-gw); ema=r if ema is None else ema+0.35*(r-ema)
              else: gw,ema=u,r
              if q<(LIST[0]-todo[0]): continue
              m=prepare_paste_back(W.inference_cfg.mask_crop, ci['M_c2o'], dsize=(S,S))
              if gw>0.02:
                  Rs=get_rotation_matrix(xi['pitch'],xi['yaw'],xi['roll']); Rd=get_rotation_matrix(xi['pitch']+PITCH*gw,xi['yaw'],xi['roll'])
                  f=W.extract_feature_3d(I); xs=W.transform_keypoint(xi); d=xi['exp'].clone()
                  k=float(np.clip((r-0.07)/0.07,0,1))*gw                # blinks are left alone
                  d[0,11,1]+=EY*k*-0.0015; d[0,15,1]+=EY*k*-0.0015; d[0,13,1]+=EY*k*-0.00015; d[0,16,1]+=EY*k*-0.00015
                  xd=xi['scale']*(xi['kp']@Rd+d)+xi['t']; base=min(ema,TARGET)
                  tgt=max(r,base+(TARGET-base)*k) if r<TARGET else r
                  tgt=r+(tgt-r)*gw
                  xd=xd+W.retarget_eye(xs, W.calc_combined_eye_ratio([[tgt]], ci['lmk_crop']))
                  xd=W.stitching(xs,xd); img=paste_back(W.parse_output(W.warp_decode(f,xs,xd)['out'])[0], ci['M_c2o'], img, m)
              sm=cv2.bilateralFilter(img,9,26,9); mk=np.clip(m.astype(np.float32),0,1)*0.55    # gentle skin smoothing inside the face only
              img=(img*(1-mk)+sm*mk).astype(np.uint8)
          except Exception as e: bad+=1; print("frame",i,"kept as is:",repr(e)[:120],flush=True)
          O[i]=img
          if q%50<2: print('at',i,round(time.time()-t0),'s',flush=True)
          if not seq: print(i,"lift",round(gw,2),flush=True)
  O.flush(); print("done",len(LIST),"frames, kept as is:",bad,"; s",round(time.time()-t0),flush=True)
