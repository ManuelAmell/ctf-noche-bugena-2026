import sys
from PIL import Image, ImageSequence
import numpy as np

im = Image.open(sys.argv[1]); out=sys.argv[2]
frames=[np.array(fr.convert("L")) for fr in ImageSequence.Iterator(im)]
A=(np.stack(frames).astype(np.float32)>140).astype(np.float32)
N,H,W=A.shape

def shift(b,dx,dy): return np.roll(np.roll(b,dy,0),dx,1)
def score(dx,dy):
    s=0.0
    for t in range(N-1):
        s+=(A[t]*shift(A[t+1],dx,dy)).sum()
    return s
# find global background shift (per frame) over wider range
best=None
for dy in range(-8,9):
    for dx in range(-8,9):
        s=score(dx,dy)
        if best is None or s>best[0]: best=(s,dx,dy)
print("best bg shift (align t+1 to t):",best)
_,bdx,bdy=best
# residual: where background does NOT align -> symbol
res=np.zeros((H,W),np.float32)
for t in range(N-1):
    aligned=shift(A[t+1],bdx,bdy)
    res+= (A[t]!=aligned).astype(np.float32)
res=(res/res.max()*255).astype(np.uint8)
Image.fromarray(255-res).save(out)  # invert so low-residual(bg) white
print("saved",out)
