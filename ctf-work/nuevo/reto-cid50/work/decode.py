import sys
import numpy as np
from PIL import Image, ImageSequence

def load_frames(path):
    im = Image.open(path)
    frames=[]
    for fr in ImageSequence.Iterator(im):
        a = np.array(fr.convert('P'))  # palette indices
        frames.append(a)
    return np.stack(frames)  # (N,H,W) values 0/1

def main(path, out_prefix):
    F = load_frames(path)
    N,H,W = F.shape
    print(path, "frames", N, "H",H,"W",W, "unique", np.unique(F))
    s = F.sum(0).astype(float)  # how often on
    # normalize
    def save(arr, name, invert=False):
        a = arr - arr.min()
        if a.max()>0: a = a/a.max()
        if invert: a = 1-a
        Image.fromarray((a*255).astype('uint8')).save(name)
        print("saved", name)
    save(s, out_prefix+"_sum.png")
    # Density may be uniform; try variance / temporal structure not helpful.
    # Majority vs signal: try subtracting background estimate.
    mean = F.mean(0)
    save(mean, out_prefix+"_mean.png")

if __name__=="__main__":
    main(sys.argv[1], sys.argv[2])
