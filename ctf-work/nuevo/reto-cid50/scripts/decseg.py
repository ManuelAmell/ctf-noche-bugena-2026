import sys
from PIL import Image, ImageSequence, ImageFilter
import numpy as np
im=Image.open(sys.argv[1]); out=sys.argv[2]
A=(np.stack([np.array(fr.convert("L")) for fr in ImageSequence.Iterator(im)]).astype(np.float32)>127).astype(np.float32)
N,H,W=A.shape
def shift(b,dx,dy): return np.roll(np.roll(b,dy,0),dx,1)
SEG=16
acc=np.zeros((H,W),np.float32)
segs=[]
for s0 in range(0,N,SEG):
    s1=min(s0+SEG,N); fr=A[s0:s1]; M=len(fr)
    if M<2: continue
    # background drift = max overlap within segment
    best=None
    for dy in range(-4,5):
      for dx in range(-4,5):
        if dx==0 and dy==0: continue
        sc=sum((fr[t]*shift(fr[t+1],dx,dy)).sum() for t in range(M-1))
        if best is None or sc>best[0]: best=(sc,dx,dy)
    _,bx,by=best
    def cooc(dx,dy):
        g=np.zeros((H,W),np.float32)
        for t in range(M-1): g+=fr[t]*shift(fr[t+1],dx,dy)
        return g
    D=cooc(-bx,-by)-cooc(bx,by)  # symbol(opposite) minus background
    acc+=D; segs.append((bx,by))
print("segment bg drifts:",segs)
img=Image.fromarray(((acc-acc.min())/(np.ptp(acc)+1e-6)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2))
a=np.array(img).astype(np.float32); lo,hi=np.percentile(a,[5,95]); a=np.clip((a-lo)/(hi-lo+1e-6)*255,0,255)
Image.fromarray((255-a).astype(np.uint8)).resize((W,H*2)).save(out)
print("saved",out)
