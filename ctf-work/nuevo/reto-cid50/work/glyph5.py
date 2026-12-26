import sys
import numpy as np
from PIL import Image, ImageSequence
def load(path):
    im=Image.open(path)
    return np.stack([np.array(f.convert('P')).astype(np.float32) for f in ImageSequence.Iterator(im)])
def xshift(a,b,m):
    af=a-a.mean();bf=b-b.mean();best=None
    for dy in range(-m,m+1):
        for dx in range(-m,m+1):
            v=float((np.roll(np.roll(af,dy,0),dx,1)*bf).sum())
            if best is None or v>best[0]:best=(v,dy,dx)
    return best[1],best[2]
def boxmean(a,k):
    def f1(x):
        c=np.cumsum(np.pad(x,((k,k),(0,0)),mode='edge'),0);return (c[2*k:]-c[:-2*k])/(2*k)
    return f1(f1(a.T).T)
path,outp=sys.argv[1],sys.argv[2]
F=load(path);N,H,W=F.shape;seg=16
regs=[]
for s0 in range(0,N,seg):
    sf=F[s0:s0+seg]
    if len(sf)<2:continue
    dy,dx=xshift(sf[0],sf[1],6)
    reg=np.zeros_like(sf[0])
    for t,fr in enumerate(sf):
        reg+=np.roll(np.roll(fr,t*dy,0),t*dx,1)
    regs.append(reg/len(sf))
# glyph-based alignment using heavy blur of highpass
hps=[r-boxmean(r,25) for r in regs]
def strong_blur(a): return boxmean(a,17)
ref=hps[0]; aligned=[hps[0]]
for h in hps[1:]:
    dy,dx=xshift(strong_blur(h),strong_blur(ref),30)
    aligned.append(np.roll(np.roll(h,dy,0),dx,1))
acc=np.mean(aligned,0)
# denoise: light box smoothing to merge dots into strokes
sm=boxmean(acc,3)
lo,hi=np.percentile(sm,[55,99.5])
a=np.clip((sm-lo)/(hi-lo),0,1)**1.0
img=Image.fromarray((a*255).astype('uint8'))
img.resize((W*2,H*2)).save(outp+"_final.png")
print("saved",outp+"_final.png")
