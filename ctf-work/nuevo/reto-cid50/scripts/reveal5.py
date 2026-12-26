import sys
from PIL import Image, ImageSequence, ImageFilter
import numpy as np
im=Image.open(sys.argv[1]); out=sys.argv[2]
frames=[np.array(fr.convert("L")) for fr in ImageSequence.Iterator(im)]
A=(np.stack(frames).astype(np.float32)>140).astype(np.float32)
N,H,W=A.shape
def shift(b,dx,dy): return np.roll(np.roll(b,dy,0),dx,1)
# score all shifts
scores=[]
for dy in range(-10,11):
  for dx in range(-10,11):
    if dx==0 and dy==0: continue
    s=sum((A[t]*shift(A[t+1],dx,dy)).sum() for t in range(N-1))
    scores.append((s,dx,dy))
scores.sort(reverse=True)
(_,ax,ay),(_,bx,by)=scores[0][0:3] and scores[0], scores[1]
(s0,ax,ay)=scores[0]; (s1,bx,by)=scores[1]
print("top1",(ax,ay,int(s0)),"top2",(bx,by,int(s1)))
def agree(dx,dy):
    g=np.zeros((H,W),np.float32)
    for t in range(N-1):
        g+=(A[t]==shift(A[t+1],dx,dy)).astype(np.float32)
    return g/(N-1)
Ga=agree(ax,ay); Gb=agree(bx,by)
D=Ga-Gb  # >0 region follows shift A, <0 follows shift B
for name,arr in [("A",Ga),("B",Gb),("D",D)]:
    a=arr-arr.min(); a=(a/(a.max()+1e-6)*255)
    img=Image.fromarray(a.astype(np.uint8)).filter(ImageFilter.GaussianBlur(2))
    aa=np.array(img).astype(np.float32); lo,hi=np.percentile(aa,[3,97])
    aa=np.clip((aa-lo)/(hi-lo+1e-6)*255,0,255).astype(np.uint8)
    Image.fromarray(aa).save(f"{out}_{name}.png")
print("saved",out)
