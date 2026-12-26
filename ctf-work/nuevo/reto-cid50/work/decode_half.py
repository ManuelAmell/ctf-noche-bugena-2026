# Decode one APNG half-key file -> prints 4 symbols. Outputs the cleaned PNG for visual check.
import sys
from PIL import Image, ImageSequence, ImageFilter
import numpy as np
path=sys.argv[1]; out=sys.argv[2]
im=Image.open(path)
A=np.stack([np.array(fr.convert('L')) for fr in ImageSequence.Iterator(im)]).astype(np.float32)
A=(A>127).astype(np.float32)
N,H,W=A.shape
def shift(b,dx,dy): return np.roll(np.roll(b,dy,0),dx,1)
bwd=np.zeros((H,W),np.float32)
for s in range(0,N,16):
    e=min(s+16,N); best=None
    for dy in range(-4,5):
        for dx in range(-4,5):
            if dx==0 and dy==0: continue
            tot=sum((A[t]*shift(A[t+1],dx,dy)).sum() for t in range(s,e-1))
            if best is None or tot>best[0]: best=(tot,dx,dy)
    _,dx,dy=best
    for t in range(s,e-1): bwd+=A[t]*shift(A[t+1],dx,dy)
img=Image.fromarray(np.clip((bwd-bwd.min())/(bwd.max()-bwd.min()+1e-9)*255,0,255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3))
arr=np.array(img).astype(np.float32)
lo,hi=np.percentile(arr,[2,98]); n=np.clip((arr-lo)/(hi-lo+1e-9),0,1)
Image.fromarray((np.clip(1-n,0,1)*255).astype(np.uint8)).save(out)
print("saved",out)
