# A quiet synthesised pad, so there is no third-party track to license. 19.2 s, loops cleanly. usage: music.py <music.wav>
import sys, wave, numpy as np
R=48000; BAR=4.8; X=1.2; n=int(R*BAR); m=n+int(R*X)
CHORDS=[(73.42,146.83,220.0,293.66,369.99),(55.0,110.0,220.0,277.18,329.63),(61.74,123.47,246.94,293.66,369.99),(49.0,98.0,196.0,246.94,293.66)]
out=np.zeros(n*4+int(R*X)); tt=np.arange(m)/R; env=np.minimum(1,np.minimum(tt/X,(m/R-tt)/X))   # bars overlap by 1.2 s
for i,c in enumerate(CHORDS):
    pad=0.9*np.sin(2*np.pi*c[0]*tt)+sum(np.sin(2*np.pi*f*tt)+np.sin(2*np.pi*f*1.003*tt)+0.18*np.sin(4*np.pi*f*tt) for f in c[1:])/3
    note=np.zeros(m)
    for k,j in enumerate((2,3,4,3)):                     # one soft high note every 1.2 s
        s=int(R*(0.6+k*1.2)); u=np.arange(m-s)/R; note[s:]+=np.sin(4*np.pi*c[j]*u)*np.exp(-u*3.2)*np.minimum(1,u/0.01)
    out[i*n:i*n+m]+=env*(pad*0.5+note*0.16)
out[:int(R*X)]+=out[n*4:]; out=out[:n*4]; out*=0.5/np.abs(out).max()
with wave.open(sys.argv[1],"wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(R); w.writeframes((out*32767).astype(np.int16).tobytes())
