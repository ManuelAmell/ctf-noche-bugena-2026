import sys
import numpy as np
from PIL import Image, ImageSequence

def load_frames(path):
    im = Image.open(path)
    return np.stack([np.array(f.convert('P')).astype(np.float32) for f in ImageSequence.Iterator(im)])

def xcorr_shift(a,b,maxs=6):
    # find integer (dy,dx) that best aligns a->b (b = a shifted by (dy,dx)); majority dominates
    best=None
    af=a-a.mean(); bf=b-b.mean()
    for dy in range(-maxs,maxs+1):
        for dx in range(-maxs,maxs+1):
            s=np.roll(np.roll(af,dy,0),dx,1)
            v=(s*bf).sum()
            if best is None or v>best[0]:
                best=(v,dy,dx)
    return best[1],best[2]

def main(path,outp):
    F=load_frames(path)
    N,H,W=F.shape
    seg=16
    accum=np.zeros((H,W),np.float32)
    for s0 in range(0,N,seg):
        seg_frames=F[s0:s0+seg]
        if len(seg_frames)<2: continue
        # estimate majority per-frame velocity from first pair
        dy,dx=xcorr_shift(seg_frames[0],seg_frames[1])
        # signal moves opposite; to stack signal, roll frame t by +t*(dy,dx)
        reg=np.zeros((H,W),np.float32)
        for t,fr in enumerate(seg_frames):
            reg+=np.roll(np.roll(fr,t*dy,0),t*dx,1)
        reg/=len(seg_frames)
        accum+=reg
        print(f"seg {s0}: majority v=({dy},{dx})")
    a=accum-accum.min(); a=a/a.max()
    # enhance contrast
    Image.fromarray((a*255).astype('uint8')).save(outp+"_glyph.png")
    # also high-pass: subtract local mean to kill smooth background
    from scipy.ndimage import uniform_filter
    bg=uniform_filter(accum,size=15)
    hp=accum-bg
    hp=hp-hp.min(); hp=hp/hp.max()
    Image.fromarray((hp*255).astype('uint8')).save(outp+"_glyph_hp.png")
    print("saved",outp)

if __name__=="__main__":
    main(sys.argv[1],sys.argv[2])
