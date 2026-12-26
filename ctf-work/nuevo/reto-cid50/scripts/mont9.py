import sys
from PIL import Image, ImageSequence, ImageFilter, ImageDraw
import numpy as np
im=Image.open(sys.argv[1]); out=sys.argv[2]
A=(np.stack([np.array(fr.convert("L")) for fr in ImageSequence.Iterator(im)]).astype(np.float32)>127).astype(np.float32)
N,H,W=A.shape
def shift(b,dx,dy): return np.roll(np.roll(b,dy,0),dx,1)
def cooc(dx,dy):
    g=np.zeros((H,W),np.float32)
    for t in range(N-1): g+=A[t]*shift(A[t+1],dx,dy)
    return g
sc=[]
for dy in range(-4,5):
  for dx in range(-4,5):
    if dx==0 and dy==0: continue
    sc.append((cooc(dx,dy).sum(),dx,dy))
sc.sort(reverse=True); _,bx,by=sc[0]; Sbg=cooc(bx,by)
cand=[]
for dy in range(-4,5):
  for dx in range(-4,5):
    if (dx,dy)==(bx,by) or (dx==0 and dy==0): continue
    D=cooc(dx,dy)-Sbg
    b=np.array(Image.fromarray(((D-D.min())/(np.ptp(D)+1e-6)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(9))).astype(np.float32)
    cand.append((b.std(),dx,dy,D))
cand.sort(reverse=True,key=lambda x:x[0])
cols=2; tw,th=W//2,H//2
canvas=Image.new("L",(cols*tw,3*(th+16)),0); d=ImageDraw.Draw(canvas)
for i,(g,dx,dy,D) in enumerate(cand[:6]):
    img=Image.fromarray(((D-D.min())/(np.ptp(D)+1e-6)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3))
    a=np.array(img).astype(np.float32); lo,hi=np.percentile(a,[5,95]); a=np.clip((a-lo)/(hi-lo+1e-6)*255,0,255)
    th_img=Image.fromarray((255-a).astype(np.uint8)).resize((tw,th))
    r,c=divmod(i,cols); canvas.paste(th_img,(c*tw,r*(th+16)+16)); d.text((c*tw+2,r*(th+16)+2),f"({dx},{dy}) g{g:.1f}",fill=255)
canvas.save(out); print("bg",(bx,by))
