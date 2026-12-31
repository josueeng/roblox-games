import numpy as np, OpenEXR
def le_rgb(f):
    c = OpenEXR.File(f).channels(); k = list(c)
    a = c[k[0]].pixels if len(k) == 1 else np.stack([c[x].pixels for x in 'RGB'], -1)
    return np.nan_to_num(a[..., :3].astype('f4'))
