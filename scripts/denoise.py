"""Isola a voz: highpass, afftdn x2, anlmdn e gate adaptativo (limiar = piso medido + 9 dB).
Uso: python denoise.py <saida_dir> <take>=<arquivo> ..."""
import subprocess, sys, os, numpy as np
def rd(p, af=None):
    c=["ffmpeg","-v","error","-i",p,"-vn","-ac","1","-ar","48000"]+(["-af",af] if af else [])+["-f","s16le","-"]
    return np.frombuffer(subprocess.run(c,capture_output=True).stdout,dtype=np.int16).astype(float)/32768
def floor_db(x):
    h=2400; r=np.array([np.sqrt(np.mean(x[i:i+h]**2)) for i in range(0,len(x)-h,h)])
    return float(np.percentile(20*np.log10(r+1e-9),10))
def chain(fl):
    thr=min(0.05,max(0.006,10**((max(fl,-60)+9)/20)))
    return ("highpass=f=90,afftdn=nr=24:nf=-48:tn=1:tr=1,anlmdn=s=7:p=0.002:m=15,afftdn=nr=14:nf=-55,"
            f"lowpass=f=11000,agate=threshold={thr:.4f}:ratio=3:attack=4:release=220:range=0.08")
def run(out, items):
    os.makedirs(out, exist_ok=True)
    for c,p in items:
        fl=floor_db(rd(p)); o=f"{out}/{c}.wav"
        subprocess.run(["ffmpeg","-y","-v","error","-i",p,"-vn","-ac","1","-ar","48000","-af",chain(fl),o],check=True)
        print(c,"piso",round(fl,1),"->",round(floor_db(rd(o)),1))
if __name__=="__main__":
    run(sys.argv[1],[a.split("=",1) for a in sys.argv[2:]])
