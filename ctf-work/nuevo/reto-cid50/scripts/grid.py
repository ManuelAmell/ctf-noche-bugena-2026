import sys
from PIL import Image, ImageSequence
import numpy as np
im=Image.open(sys.argv[1])
A=(np.stack([np.array(fr.convert("L")) for fr in ImageSequence.Iterator(im)]).astype(np.float32)>140).astype(np.float32)
N,H,W=A.shape
def shift(b,dx,dy): return np.roll(np.roll(b,dy,0),dx,1)
sc=[]
for dy in range(-6,7):
  for dx in range(-6,7):
    s=sum((A[t]*shift(A[t+1],dx,dy)).sum() for t in range(N-1))
    sc.append((s,dx,dy))
sc.sort(reverse=True)
print(sys.argv[1])
for s,dx,dy in sc[:8]: print(f"  ({dx:+d},{dy:+d}) {int(s)}")
