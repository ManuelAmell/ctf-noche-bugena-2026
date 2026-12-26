import sys
from PIL import Image, ImageSequence, ImageFilter
import numpy as np
im=Image.open(sys.argv[1]); out=sys.argv[2]; bx,by=int(sys.argv[3]),int(sys.argv[4]); sx,sy=int(sys.argv[5]),int(sys.argv[6])
A=(np.stack([np.array(fr.convert("L")) for fr in ImageSequence.Iterator(im)]).astype(np.float32)>127).astype(np.float32)
N,H,W=A.shape
def shift(b,dx,dy): return np.roll(np.roll(b,dy,0),dx,1)
def cooc(dx,dy):
    g=np.zeros((H,W),np.float32)
    for t in range(N-1): g+=A[t]*shift(A[t+1],dx,dy)
    return g
D=cooc(sx,sy)-cooc(bx,by)
img=Image.fromarray(((D-D.min())/(np.ptp(D)+1e-6)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2))
a=np.array(img).astype(np.float32); lo,hi=np.percentile(a,[6,94]); a=np.clip((a-lo)/(hi-lo+1e-6)*255,0,255)
Image.fromarray((255-a).astype(np.uint8)).save(out)
