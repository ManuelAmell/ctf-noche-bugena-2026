import sys
from PIL import Image, ImageSequence, ImageFilter, ImageDraw
import numpy as np
im=Image.open(sys.argv[1]); out=sys.argv[2]
A=(np.stack([np.array(fr.convert("L")) for fr in ImageSequence.Iterator(im)]).astype(np.float32)>140).astype(np.float32)
N,H,W=A.shape
def shift(b,dx,dy): return np.roll(np.roll(b,dy,0),dx,1)
def resid(dx,dy):
    res=np.zeros((H,W),np.float32)
    for t in range(N-1): res+=(A[t]!=shift(A[t+1],dx,dy))
    r=res/(N-1)
    img=Image.fromarray(((1-r)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3))
    a=np.array(img).astype(np.float32); lo,hi=np.percentile(a,[5,95]); a=np.clip((a-lo)/(hi-lo+1e-6)*255,0,255)
    return Image.fromarray(a.astype(np.uint8)).resize((W//2,H//2))
shifts=[(3,3),(-3,3),(3,-3),(3,0),(0,3),(3,1),(1,3),(2,3),(3,2),(4,3),(3,4),(2,2)]
cols=3; thumbW,thumbH=W//2,H//2
rows=(len(shifts)+cols-1)//cols
canvas=Image.new("L",(cols*thumbW, rows*(thumbH+16)),0)
d=ImageDraw.Draw(canvas)
for i,(dx,dy) in enumerate(shifts):
    th=resid(dx,dy); r,c=divmod(i,cols)
    canvas.paste(th,(c*thumbW, r*(thumbH+16)+16))
    d.text((c*thumbW+2, r*(thumbH+16)+2), f"({dx},{dy})", fill=255)
canvas.save(out); print("saved",out)
