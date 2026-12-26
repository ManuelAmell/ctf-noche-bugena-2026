import sys
from PIL import Image, ImageSequence, ImageFilter
import numpy as np
im=Image.open(sys.argv[1]); out=sys.argv[2]
A=(np.stack([np.array(fr.convert("L")) for fr in ImageSequence.Iterator(im)]).astype(np.float32)>140).astype(np.float32)
N,H,W=A.shape
def shift(b,dx,dy): return np.roll(np.roll(b,dy,0),dx,1)
# find two dominant opposite shifts
sc=[]
for dy in range(-5,6):
  for dx in range(-5,6):
    if dx==0 and dy==0: continue
    s=sum((A[t]*shift(A[t+1],dx,dy)).sum() for t in range(N-1))
    sc.append((s,dx,dy))
sc.sort(reverse=True)
(s1,ax,ay)=sc[0]
# find best OPPOSITE-ish (dot product negative) among top
s2=None
for s,dx,dy in sc[1:]:
    if dx*ax+dy*ay<0: s2=(s,dx,dy);break
print("s1",(ax,ay),int(s1),"s2",s2[0:3] if s2 else None)
def agreemap(dx,dy):
    g=np.zeros((H,W),np.float32)
    for t in range(N-1):
        # agreement weighted where a dot exists in either
        g+=(A[t]==shift(A[t+1],dx,dy)).astype(np.float32)
    return g/(N-1)
G1=agreemap(ax,ay)
_,bx,by=s2
G2=agreemap(bx,by)
D=G1-G2
# heavy smooth
Dimg=Image.fromarray(((D-D.min())/(D.max()-D.min())*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(5))
arr=np.array(Dimg).astype(np.float32)
lo,hi=np.percentile(arr,[10,90]); arr=np.clip((arr-lo)/(hi-lo+1e-6)*255,0,255).astype(np.uint8)
# save both polarities
Image.fromarray(arr).save(out+"_pos.png")
Image.fromarray(255-arr).save(out+"_neg.png")
print("saved",out)
