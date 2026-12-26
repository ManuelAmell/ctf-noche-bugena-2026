import sys
from PIL import Image, ImageSequence, ImageFilter
import numpy as np
for path,tag in [(sys.argv[1],"mean"),(sys.argv[1],"std")]:
    pass
im=Image.open(sys.argv[1]); out=sys.argv[2]
A=np.stack([np.array(fr.convert("L")) for fr in ImageSequence.Iterator(im)]).astype(np.float32)
A=(A>140).astype(np.float32)
N,H,W=A.shape
mean=A.mean(0)
print("duty mean range",round(float(mean.min()),3),round(float(mean.max()),3),"global",round(float(mean.mean()),3))
for name,arr in [("mean",mean)]:
    a=(arr-arr.min())/(arr.max()-arr.min()+1e-6)*255
    img=Image.fromarray(a.astype(np.uint8)).filter(ImageFilter.GaussianBlur(4))
    aa=np.array(img).astype(np.float32); lo,hi=np.percentile(aa,[2,98]); aa=np.clip((aa-lo)/(hi-lo+1e-6)*255,0,255)
    Image.fromarray(aa.astype(np.uint8)).save(f"{out}_{name}.png")
print("saved",out)
