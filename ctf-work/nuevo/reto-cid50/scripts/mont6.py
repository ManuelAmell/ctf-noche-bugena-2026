import sys
from PIL import Image, ImageSequence, ImageFilter, ImageDraw
import numpy as np
im=Image.open(sys.argv[1]); out=sys.argv[2]
A=(np.stack([np.array(fr.convert("L")) for fr in ImageSequence.Iterator(im)]).astype(np.float32)>127).astype(np.float32)
N,H,W=A.shape
def shift(b,dx,dy): return np.roll(np.roll(b,dy,0),dx,1)
dens=A.sum(0)
# rank overlap shifts
sc=[]
for dy in range(-4,5):
  for dx in range(-4,5):
    if dx==0 and dy==0: continue
    s=sum((A[t]*shift(A[t+1],dx,dy)).sum() for t in range(N-1)); sc.append((s,dx,dy))
sc.sort(reverse=True)
cands=[(dx,dy) for _,dx,dy in sc[:9]]
def tile(dx,dy):
    bwd=np.zeros((H,W),np.float32)
    for t in range(N-1): bwd+=A[t]*shift(A[t+1],dx,dy)
    ratio=bwd/(dens+3.0)
    img=Image.fromarray((ratio/ratio.max()*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3))
    a=np.array(img).astype(np.float32); lo,hi=np.percentile(a,[5,95]); a=np.clip((a-lo)/(hi-lo+1e-6)*255,0,255)
    return Image.fromarray((255-a).astype(np.uint8)).resize((W//2,H//2))
cols=3; tw,th=W//2,H//2; rows=3
canvas=Image.new("L",(cols*tw,rows*(th+16)),0); d=ImageDraw.Draw(canvas)
for i,(dx,dy) in enumerate(cands):
    r,c=divmod(i,cols); canvas.paste(tile(dx,dy),(c*tw,r*(th+16)+16)); d.text((c*tw+2,r*(th+16)+2),f"({dx},{dy})",fill=255)
canvas.save(out); print("saved",out,"top",cands[:3])
