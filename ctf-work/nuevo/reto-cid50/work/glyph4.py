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
def fshift(a,dy,dx):
    H,W=a.shape
    fy=np.fft.fftfreq(H)[:,None]; fx=np.fft.fftfreq(W)[None,:]
    ph=np.exp(-2j*np.pi*(fy*dy+fx*dx))
    return np.real(np.fft.ifft2(np.fft.fft2(a)*ph))
def boxmean(a,k):
    def f1(x):
        c=np.cumsum(np.pad(x,((k,k),(0,0)),mode='edge'),0);return (c[2*k:]-c[:-2*k])/(2*k)
    return f1(f1(a.T).T)
path,outp=sys.argv[1],sys.argv[2]
F=load(path);N,H,W=F.shape;seg=16
imgs=[]
for s0 in range(0,N,seg):
    sf=F[s0:s0+seg]
    if len(sf)<4:continue
    span=len(sf)-1
    dy,dx=xshift(sf[0],sf[-1],12)   # total majority shift over segment
    vy,vx=dy/span,dx/span
    reg=np.zeros_like(sf[0])
    for t,fr in enumerate(sf):
        reg+=fshift(fr,t*vy,t*vx)   # cancel signal motion (-v) -> roll by +t*v
    reg/=len(sf)
    imgs.append(reg-boxmean(reg,25))
# align segments to first via glyph signal (small range, blur first)
def blur(a,k=9): return boxmean(a,k)
ref=imgs[0];acc=ref.copy()
for im in imgs[1:]:
    dy,dx=xshift(blur(im),blur(ref),35)
    acc+=np.roll(np.roll(im,dy,0),dx,1)
lo,hi=np.percentile(acc,[50,99.6])
a=np.clip((acc-lo)/(hi-lo),0,1)**0.9
Image.fromarray((a*255).astype('uint8')).save(outp+"_g4.png")
Image.fromarray((np.clip((imgs[0]-np.percentile(imgs[0],50))/(np.percentile(imgs[0],99.6)-np.percentile(imgs[0],50)),0,1)*255).astype('uint8')).save(outp+"_g4s0.png")
print("saved",outp)
