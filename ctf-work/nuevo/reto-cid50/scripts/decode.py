import sys
from PIL import Image, ImageSequence, ImageFilter
import numpy as np
im=Image.open(sys.argv[1]); out=sys.argv[2]
A=(np.stack([np.array(fr.convert("L")) for fr in ImageSequence.Iterator(im)]).astype(np.float32)>140).astype(np.float32)
N,H,W=A.shape
def shift(b,dx,dy): return np.roll(np.roll(b,dy,0),dx,1)
# candidate background shifts: top by adjacent-frame overlap
cand=[]
for dy in range(-5,6):
  for dx in range(-5,6):
    if dx==0 and dy==0: continue
    s=sum((A[t]*shift(A[t+1],dx,dy)).sum() for t in range(0,N-1,2))
    cand.append((s,dx,dy))
cand.sort(reverse=True)
cand=cand[:6]
KM=10
def resid(bx,by):
    res=np.zeros((H,W),np.float32); cnt=0
    for k in range(1,KM+1):
        for t in range(0,N-k,1):
            res+=(A[t]!=shift(A[t+k],bx*k,by*k)); cnt+=1
    r=res/cnt
    img=np.array(Image.fromarray(((1-r)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3))).astype(np.float32)
    # structure metric: variance of column means in central band
    band=img[40:248,:]
    colvar=band.mean(0).var()
    return r,colvar
best=None
for s,dx,dy in cand:
    r,cv=resid(dx,dy)
    print(f"  cand ({dx:+d},{dy:+d}) score{int(s)} colvar{cv:.1f}")
    if best is None or cv>best[0]: best=(cv,dx,dy,r)
cv,dx,dy,r=best
print("CHOSEN",(dx,dy),"colvar",round(cv,1))
img=Image.fromarray(((1-r)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3))
aa=np.array(img).astype(np.float32); lo,hi=np.percentile(aa,[4,96]); aa=np.clip((aa-lo)/(hi-lo+1e-6)*255,0,255)
Image.fromarray(aa.astype(np.uint8)).resize((W,H)).save(out)
print("saved",out)
