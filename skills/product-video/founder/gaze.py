# Lift a reader's head and gaze toward the camera, frame by frame, with LivePortrait. Blinks are left alone.
# usage (from the folder that holds a LivePortrait checkout): gaze.py <video> <x> <y> <start s> <dur s> <out.raw> [pitch eye_lift eye_open]
# <x> <y>: top-left of a 640x640 square around the face. Output: 640x640 rgb24 at 30 fps.
# Licence: LivePortrait's code is MIT, but the InsightFace detection models it downloads are for non-commercial research only.
import sys, os, subprocess, time, numpy as np, torch, cv2
SRC=os.path.abspath(sys.argv[1]); X0,Y0=int(sys.argv[2]),int(sys.argv[3]); ss,dur,outp=float(sys.argv[4]),float(sys.argv[5]),os.path.abspath(sys.argv[6])
PITCH=float(sys.argv[7]) if len(sys.argv)>7 else -10; EY=float(sys.argv[8]) if len(sys.argv)>8 else 6; ADD=float(sys.argv[9]) if len(sys.argv)>9 else 0.27
TARGET=ADD
os.chdir("LivePortrait"); sys.path.insert(0,os.getcwd())
from src.config.inference_config import InferenceConfig
from src.config.crop_config import CropConfig
from src.live_portrait_pipeline import LivePortraitPipeline
from src.utils.crop import prepare_paste_back, paste_back
from src.utils.camera import get_rotation_matrix
from src.utils.retargeting_utils import calc_eye_close_ratio
P=LivePortraitPipeline(inference_cfg=InferenceConfig(), crop_cfg=CropConfig()); W=P.live_portrait_wrapper; C=P.cropper
S=640; n=int(round(dur*30))
dec=subprocess.Popen(["ffmpeg","-v","error","-ss",str(ss),"-t",str(dur),"-i",SRC,"-vf",f"fps=30,crop={S}:{S}:{X0}:{Y0}","-f","rawvideo","-pix_fmt","rgb24","-"],stdout=subprocess.PIPE)
out=open(outp,"wb"); t0=time.time(); ema=None; ratios=[]
with torch.no_grad():
    for i in range(n):
        b=dec.stdout.read(S*S*3)
        if len(b)<S*S*3: break
        img=np.frombuffer(b,np.uint8).reshape(S,S,3).copy()
        try:
            ci=C.crop_source_image(img, C.crop_cfg); I=W.prepare_source(ci['img_crop_256x256']); xi=W.get_kp_info(I)
            r=float(np.mean(calc_eye_close_ratio(ci['lmk_crop'][None]))); ratios.append(r)
            Rs=get_rotation_matrix(xi['pitch'],xi['yaw'],xi['roll']); Rd=get_rotation_matrix(xi['pitch']+PITCH,xi['yaw'],xi['roll'])
            f=W.extract_feature_3d(I); xs=W.transform_keypoint(xi); d=xi['exp'].clone()
            k=float(np.clip((r-0.07)/0.07,0,1))      # leave blinks alone: no lift when the eyes are closing
            d[0,11,1]+=EY*k*-0.0015; d[0,15,1]+=EY*k*-0.0015; d[0,13,1]+=EY*k*-0.00015; d[0,16,1]+=EY*k*-0.00015
            xd=xi['scale']*(xi['kp']@Rd+d)+xi['t']
            ema=r if ema is None else ema+0.35*(r-ema)                 # steady the opening so the eyes do not pop
            tgt=max(r, min(ema,TARGET)+ (TARGET-min(ema,TARGET))*k) if r<TARGET else r
            xd=xd+W.retarget_eye(xs, W.calc_combined_eye_ratio([[tgt]], ci['lmk_crop']))
            xd=W.stitching(xs,xd); o=W.parse_output(W.warp_decode(f,xs,xd)['out'])[0]
            m=prepare_paste_back(W.inference_cfg.mask_crop, ci['M_c2o'], dsize=(S,S)); img=paste_back(o, ci['M_c2o'], img, m)
            sm=cv2.bilateralFilter(img,9,26,9); mk=np.clip(m.astype(np.float32),0,1)*0.55    # gentle skin smoothing inside the face area only
            img=(img*(1-mk)+sm*mk).astype(np.uint8)
        except Exception as e:
            print("frame",i,"kept as is:",repr(e)[:120],flush=True)
        out.write(np.ascontiguousarray(img).tobytes())
        if i%150==149: print(i+1,"frames",round((i+1)/(time.time()-t0),1),"fps",flush=True)
out.close(); print("done",i+1,"frames; eye ratio min/median/max",round(min(ratios),3),round(float(np.median(ratios)),3),round(max(ratios),3),"; s",round(time.time()-t0))
