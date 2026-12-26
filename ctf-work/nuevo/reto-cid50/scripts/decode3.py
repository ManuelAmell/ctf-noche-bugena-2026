import sys
from PIL import Image, ImageSequence, ImageFilter
import numpy as np
im=Image.open(sys.argv[1]); out=sys.argv[2]
A=(np.stack([np.array(fr.convert("L")) for fr in ImageSequence.Iterator(im)]).astype(np.float32)>140).astype(np.float32)
N,H,W=A.shape
def shift(b,dx,dy): return np.roll(np.roll(b,dy,0),dx,1)
def resid(dx,dy):
    res=np.zeros((H,W),np.float32)
    for t in range(N-1):
        res+=(A[t]!=shift(A[t+1],dx,dy))
    return res/(N-1)
def glyphness(r):
    b=np.array(Image.fromarray((r*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(8))).astype(np.float32)
    return b.std()
best=[]
for dy in range(-6,7):
  for dx in range(-6,7):
    if dx==0 and dy==0: continue
    r=resid(dx,dy); best.append((glyphness(r),dx,dy))
best.sort(reverse=True)
for g,dx,dy in best[:5]: print(f"  ({dx:+d},{dy:+d}) glyph{g:.2f}")
g,dx,dy=best[0]
r=resid(dx,dy)
img=Image.fromarray(((1-r)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3))
arr=np.array(img).astype(np.float32); lo,hi=np.percentile(arr,[4,96]); arr=np.clip((arr-lo)/(hi-lo+1e-6)*255,0,255)
Image.fromarray(arr.astype(np.uint8)).save(out)
print("CHOSEN",(dx,dy),"->",out)
