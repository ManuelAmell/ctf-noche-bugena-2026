import sys
from PIL import Image, ImageSequence, ImageFilter
import numpy as np
im=Image.open(sys.argv[1]); out=sys.argv[2]
A=(np.stack([np.array(fr.convert("L")) for fr in ImageSequence.Iterator(im)]).astype(np.float32)>127).astype(np.float32)
N,H,W=A.shape
def shift(b,dx,dy): return np.roll(np.roll(b,dy,0),dx,1)
sc=[]
for dy in range(-4,5):
  for dx in range(-4,5):
    if dx==0 and dy==0: continue
    s=sum((A[t]*shift(A[t+1],dx,dy)).sum() for t in range(N-1)); sc.append((s,dx,dy))
sc.sort(reverse=True)
_,dx,dy=sc[0]
g=np.zeros((H,W),np.float32)
for t in range(N-1): g+=A[t]*shift(A[t+1],dx,dy)
dens=A.sum(0)+1
ratio=g/dens
img=Image.fromarray((ratio/ratio.max()*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3))
a=np.array(img).astype(np.float32); lo,hi=np.percentile(a,[5,95]); a=np.clip((a-lo)/(hi-lo+1e-6)*255,0,255).astype(np.uint8)
Image.fromarray(a).resize((W,H*2)).save(out+"_noinv.png")
Image.fromarray(255-a).resize((W,H*2)).save(out+"_inv.png")
print("drift",(dx,dy))
