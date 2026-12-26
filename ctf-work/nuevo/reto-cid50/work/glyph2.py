import sys
import numpy as np
from PIL import Image, ImageSequence

def load_frames(path):
    im = Image.open(path)
    return np.stack([np.array(f.convert('P')).astype(np.float32) for f in ImageSequence.Iterator(im)])

def xcorr_shift(a,b,maxs=6):
    af=a-a.mean(); bf=b-b.mean()
    best=None
    for dy in range(-maxs,maxs+1):
        for dx in range(-maxs,maxs+1):
            s=np.roll(np.roll(af,dy,0),dx,1)
            v=float((s*bf).sum())
            if best is None or v>best[0]: best=(v,dy,dx)
    return best[1],best[2]

def boxmean(a,k=15):
    # separable box filter via cumsum, wrap not needed; use padded
    from numpy import cumsum
    def f1(x):
        c=np.cumsum(np.pad(x,((k,k),(0,0)),mode='edge'),axis=0)
        return (c[2*k:,:]-c[:-2*k,:])/(2*k)
    a=f1(a); a=f1(a.T).T
    return a

def seg_image(seg_frames):
    dy,dx=xcorr_shift(seg_frames[0],seg_frames[1])
    reg=np.zeros_like(seg_frames[0])
    for t,fr in enumerate(seg_frames):
        reg+=np.roll(np.roll(fr,t*dy,0),t*dx,1)
    return reg/len(seg_frames),(dy,dx)

def main(path,outp):
    F=load_frames(path); N,H,W=F.shape; seg=16
    segs=[]
    for s0 in range(0,N,seg):
        sf=F[s0:s0+seg]
        if len(sf)<2: continue
        img,v=seg_image(sf); 
        hp=img-boxmean(img,15)
        segs.append(hp)
        print("seg",s0,"v",v)
    ref=segs[0]
    acc=ref.copy()
    for s in segs[1:]:
        dy,dx=xcorr_shift(s,ref,maxs=40)
        acc+=np.roll(np.roll(s,dy,0),dx,1)
        print("align",dy,dx)
    a=acc.copy()
    # robust contrast stretch
    lo,hi=np.percentile(a,[50,99.7])
    a=np.clip((a-lo)/(hi-lo),0,1)
    a=a**0.7
    Image.fromarray((a*255).astype('uint8')).resize((W,H)).save(outp+"_g2.png")
    # also invert (dark glyph on light)
    Image.fromarray(((1-a)*255).astype('uint8')).save(outp+"_g2inv.png")
    print("saved",outp+"_g2.png")

if __name__=="__main__":
    main(sys.argv[1],sys.argv[2])
