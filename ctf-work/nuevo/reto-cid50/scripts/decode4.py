import sys
from PIL import Image, ImageSequence, ImageFilter
import numpy as np
im=Image.open(sys.argv[1]); out=sys.argv[2]; SX=int(sys.argv[3]); SY=int(sys.argv[4])
A=(np.stack([np.array(fr.convert("L")) for fr in ImageSequence.Iterator(im)]).astype(np.float32)>140).astype(np.float32)
N,H,W=A.shape
def shift(b,dx,dy): return np.roll(np.roll(b,dy,0),dx,1)
res=np.zeros((H,W),np.float32)
for t in range(N-1): res+=(A[t]!=shift(A[t+1],SX,SY))
r=res/(N-1)
for sig,tag in [(2,"s2"),(4,"s4")]:
    img=Image.fromarray(((1-r)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(sig))
    arr=np.array(img).astype(np.float32); lo,hi=np.percentile(arr,[5,95]); arr=np.clip((arr-lo)/(hi-lo+1e-6)*255,0,255).astype(np.uint8)
    Image.fromarray(arr).resize((W,H*2)).save(f"{out}_{tag}.png")
print("done",out)
