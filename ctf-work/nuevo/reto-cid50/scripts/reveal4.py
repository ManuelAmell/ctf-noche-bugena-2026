import sys
from PIL import Image, ImageSequence, ImageFilter
import numpy as np
im=Image.open(sys.argv[1]); outbase=sys.argv[2]
frames=[np.array(fr.convert("L")) for fr in ImageSequence.Iterator(im)]
A=(np.stack(frames).astype(np.float32)>140).astype(np.float32)
N,H,W=A.shape
def shift(b,dx,dy): return np.roll(np.roll(b,dy,0),dx,1)
scores=[]
for dy in range(-10,11):
  for dx in range(-10,11):
    s=sum((A[t]*shift(A[t+1],dx,dy)).sum() for t in range(N-1))
    scores.append((s,dx,dy))
scores.sort(reverse=True)
def residual(bdx,bdy):
    res=np.zeros((H,W),np.float32)
    for t in range(N-1):
        res+=(A[t]!=shift(A[t+1],bdx,bdy)).astype(np.float32)
    r=res/res.max()
    img=Image.fromarray(((1-r)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3))
    arr=np.array(img).astype(np.float32); lo,hi=np.percentile(arr,[5,95])
    arr=np.clip((arr-lo)/(hi-lo+1e-6)*255,0,255).astype(np.uint8)
    # clarity: variance of column means (symbols create vertical structure) * overall std
    return arr
for i,(s,dx,dy) in enumerate(scores[:4]):
    arr=residual(dx,dy)
    Image.fromarray(arr).save(f"{outbase}_{i}_dx{dx}_dy{dy}.png")
    print(i,"shift",(dx,dy),"score",int(s),"std",round(float(arr.std()),1))
