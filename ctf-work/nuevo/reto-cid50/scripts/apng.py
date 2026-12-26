import sys
from PIL import Image, ImageSequence
import numpy as np

path = sys.argv[1]
im = Image.open(path)
frames = []
for fr in ImageSequence.Iterator(im):
    frames.append(np.array(fr.convert("L")))
A = np.stack(frames).astype(np.float32)  # (N,H,W)
print("frames", A.shape, "min/max", A.min(), A.max())
# how many distinct values
print("unique first frame vals", np.unique(A[0]))
# per-pixel std over time -> moving pixels
std = A.std(axis=0)
print("pixels that ever change:", int((std>1).sum()))
