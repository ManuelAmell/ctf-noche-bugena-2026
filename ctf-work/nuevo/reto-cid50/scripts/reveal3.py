import sys
from PIL import Image, ImageSequence, ImageFilter
import numpy as np
im=Image.open(sys.argv[1]); out=sys.argv[2]
frames=[np.array(fr.convert("L")) for fr in ImageSequence.Iterator(im)]
A=(np.stack(frames).astype(np.float32)>140).astype(np.float32)
N,H,W=A.shape
def shift(b,dx,dy): return np.roll(np.roll(b,dy,0),dx,1)
best=None
for dy in range(-8,9):
  for dx in range(-8,9):
    s=sum((A[t]*shift(A[t+1],dx,dy)).sum() for t in range(N-1))
    if best is None or s>best[0]: best=(s,dx,dy)
_,bdx,bdy=best
res=np.zeros((H,W),np.float32)
for t in range(N-1):
    res+=(A[t]!=shift(A[t+1],bdx,bdy)).astype(np.float32)
# normalize, invert, smooth
r=res/res.max()
img=Image.fromarray(((1-r)*255).astype(np.uint8))
img=img.filter(ImageFilter.GaussianBlur(3))
# autocontrast
arr=np.array(img).astype(np.float32); lo,hi=np.percentile(arr,[5,95])
arr=np.clip((arr-lo)/(hi-lo)*255,0,255).astype(np.uint8)
Image.fromarray(arr).save(out)
print("bg",(bdx,bdy),"saved",out)
