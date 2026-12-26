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
_,bx,by=sc[0]; sx,sy=-bx,-by
def cooc(dx,dy):
    g=np.zeros((H,W),np.float32)
    for t in range(N-1): g+=A[t]*shift(A[t+1],dx,dy)
    return g
Sbg=cooc(bx,by); Ssym=cooc(sx,sy)
D=Ssym-Sbg
img=Image.fromarray(((D-D.min())/(D.max()-D.min())*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3))
a=np.array(img).astype(np.float32); lo,hi=np.percentile(a,[5,95]); a=np.clip((a-lo)/(hi-lo+1e-6)*255,0,255)
Image.fromarray(a.astype(np.uint8)).resize((W,H*2)).save(out)
print("bg",(bx,by),"sym",(sx,sy),"->",out)
