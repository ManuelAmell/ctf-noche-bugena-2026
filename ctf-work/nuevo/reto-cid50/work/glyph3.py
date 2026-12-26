import sys
import numpy as np
from PIL import Image, ImageSequence
def load(path):
    im=Image.open(path)
    return np.stack([np.array(f.convert('P')).astype(np.float32) for f in ImageSequence.Iterator(im)])
def xshift(a,b,m=6):
    af=a-a.mean();bf=b-b.mean();best=None
    for dy in range(-m,m+1):
        for dx in range(-m,m+1):
            v=float((np.roll(np.roll(af,dy,0),dx,1)*bf).sum())
            if best is None or v>best[0]:best=(v,dy,dx)
    return best[1],best[2]
def boxmean(a,k=21):
    def f1(x):
        c=np.cumsum(np.pad(x,((k,k),(0,0)),mode='edge'),0);return (c[2*k:]-c[:-2*k])/(2*k)
    return f1(f1(a.T).T)
path,outp=sys.argv[1],sys.argv[2]
F=load(path);N,H,W=F.shape;seg=16
for si,s0 in enumerate(range(0,N,seg)):
    sf=F[s0:s0+seg]
    if len(sf)<2:continue
    # refine velocity by averaging pair shifts
    dy,dx=xshift(sf[0],sf[1])
    reg=np.zeros_like(sf[0])
    for t,fr in enumerate(sf):
        reg+=np.roll(np.roll(fr,t*dy,0),t*dx,1)
    reg/=len(sf)
    hp=reg-boxmean(reg,21)
    lo,hi=np.percentile(hp,[40,99.5])
    a=np.clip((hp-lo)/(hi-lo),0,1)**0.8
    Image.fromarray((a*255).astype('uint8')).save(f"{outp}_s{si}.png")
    print("seg",si,"v",(dy,dx))
