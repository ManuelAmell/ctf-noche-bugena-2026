import sys
from PIL import Image, ImageSequence, ImageFilter
import numpy as np
im=Image.open(sys.argv[1]); out=sys.argv[2]
A=(np.stack([np.array(fr.convert("L")) for fr in ImageSequence.Iterator(im)]).astype(np.float32)>140).astype(np.float32)
N,H,W=A.shape
def shift(b,dx,dy): return np.roll(np.roll(b,dy,0),dx,1)
def resid(dx,dy,K=3):
    res=np.zeros((H,W),np.float32); cnt=0
    for k in range(1,K+1):
        for t in range(N-k):
            res+=(A[t]!=shift(A[t+k],dx*k,dy*k)); cnt+=1
    return res/cnt
def glyph(r,s=10):
    b=np.array(Image.fromarray((r*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(s))).astype(np.float32)
    return b.std()
best=[]
for dy in range(-5,6):
  for dx in range(-5,6):
    if dx==0 and dy==0: continue
    r=resid(dx,dy); best.append((glyph(r),dx,dy))
best.sort(reverse=True)
for g,dx,dy in best[:5]: print(f"  ({dx:+d},{dy:+d}) {g:.2f}")
g,dx,dy=best[0]; r=resid(dx,dy)
for pol,tag in [(1,"pos"),(-1,"neg")]:
    v=(1-r) if pol==1 else r
    img=Image.fromarray((v*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3))
    arr=np.array(img).astype(np.float32); lo,hi=np.percentile(arr,[5,95]); arr=np.clip((arr-lo)/(hi-lo+1e-6)*255,0,255)
    Image.fromarray(arr.astype(np.uint8)).resize((W,H*2)).save(f"{out}_{tag}.png")
print("CHOSEN",(dx,dy))
