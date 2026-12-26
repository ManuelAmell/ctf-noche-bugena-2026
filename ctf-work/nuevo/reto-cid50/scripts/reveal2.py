import sys
from PIL import Image, ImageSequence
import numpy as np
im=Image.open(sys.argv[1]); out=sys.argv[2]
frames=[np.array(fr.convert("L")) for fr in ImageSequence.Iterator(im)]
A=(np.stack(frames).astype(np.float32)>140).astype(np.float32)
N,H,W=A.shape
def shift(b,dx,dy): return np.roll(np.roll(b,dy,0),dx,1)
def bgshift():
    best=None
    for dy in range(-8,9):
        for dx in range(-8,9):
            s=sum((A[t]*shift(A[t+1],dx,dy)).sum() for t in range(N-1))
            if best is None or s>best[0]: best=(s,dx,dy)
    return best[1],best[2]
bdx,bdy=bgshift()
# symbol moves opposite to background. register each frame to cancel symbol motion:
# symbol velocity per frame = (sdx,sdy). try opposite of bg and neighbors, pick max peak contrast
cands=[(-bdx,-bdy),(-bdx,-bdy-1),(-bdx,-bdy+1),(-bdx-1,-bdy),(-bdx+1,-bdy)]
best=None
for sdx,sdy in cands:
    acc=np.zeros((H,W),np.float32)
    for t in range(N):
        acc+=shift(A[t],-sdx*t,-sdy*t)
    acc/=N
    contrast=acc.std()
    if best is None or contrast>best[0]: best=(contrast,sdx,sdy,acc.copy())
_,sdx,sdy,acc=best
print("bg",(bdx,bdy),"symbol v",(sdx,sdy),"contrast",round(float(best[0]),4))
a=acc-acc.min(); a=(a/a.max()*255).astype(np.uint8)
Image.fromarray(a).resize((W,H)).save(out)
print("saved",out)
