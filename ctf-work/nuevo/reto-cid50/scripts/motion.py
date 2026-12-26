import sys
from PIL import Image, ImageSequence
import numpy as np

im = Image.open(sys.argv[1])
frames=[np.array(fr.convert("L")) for fr in ImageSequence.Iterator(im)]
A=np.stack(frames).astype(np.float32)
A=(A>140).astype(np.float32)  # binarize: 1=light dot
N,H,W=A.shape
# estimate shift frame0->frame1 by searching dx,dy
def best_shift(a,b,R=6):
    best=None
    for dy in range(-R,R+1):
        for dx in range(-R,R+1):
            bb=np.roll(np.roll(b,dy,0),dx,1)
            s=(a*bb).sum()
            if best is None or s>best[0]:
                best=(s,dx,dy)
    return best
for i in range(0,5):
    print("f%d->f%d"%(i,i+1), best_shift(A[i],A[i+1]))
