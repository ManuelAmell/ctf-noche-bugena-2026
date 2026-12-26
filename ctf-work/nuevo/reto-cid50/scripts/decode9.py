import sys
from PIL import Image, ImageSequence, ImageFilter
import numpy as np
im=Image.open(sys.argv[1]); out=sys.argv[2]
A=(np.stack([np.array(fr.convert("L")) for fr in ImageSequence.Iterator(im)]).astype(np.float32)>127).astype(np.float32)
N,H,W=A.shape
def shift(b,dx,dy): return np.roll(np.roll(b,dy,0),dx,1)
def cooc(dx,dy):
    g=np.zeros((H,W),np.float32)
    for t in range(N-1): g+=A[t]*shift(A[t+1],dx,dy)
    return g
# background = max overlap
sc=[]
for dy in range(-4,5):
  for dx in range(-4,5):
    if dx==0 and dy==0: continue
    sc.append((cooc(dx,dy).sum(),dx,dy))
sc.sort(reverse=True); _,bx,by=sc[0]
Sbg=cooc(bx,by)
def glyph(D):
    b=np.array(Image.fromarray(((D-D.min())/(np.ptp(D)+1e-6)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(9))).astype(np.float32)
    return b.std()
best=None
for dy in range(-4,5):
  for dx in range(-4,5):
    if (dx,dy)==(bx,by) or (dx==0 and dy==0): continue
    D=cooc(dx,dy)-Sbg
    g=glyph(D)
    if best is None or g>best[0]: best=(g,dx,dy,D)
g,dx,dy,D=best
print("bg",(bx,by),"best sym",(dx,dy),"glyph",round(g,2))
img=Image.fromarray(((D-D.min())/(np.ptp(D)+1e-6)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3))
a=np.array(img).astype(np.float32); lo,hi=np.percentile(a,[5,95]); a=np.clip((a-lo)/(hi-lo+1e-6)*255,0,255).astype(np.uint8)
Image.fromarray(a).resize((W,H*2)).save(out+"_a.png"); Image.fromarray(255-a).resize((W,H*2)).save(out+"_b.png")
