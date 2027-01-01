"""Compare how well two shapes fit the same correctly paired, estimated endpoints."""
from collections import Counter,defaultdict
import numpy as np
import json,argparse
from pathlib import Path
from benchmark import PINS,origin,afv,windows,ordered_reference,predict

def measure(folder):
    values=defaultdict(list)
    for pin in json.loads(PINS.read_text()):
        name=pin['frame'].split('/')[0]
        tile=Path(folder)/Path(pin['url']).name
        start=origin(tile,pin)
        for dz in (1024,2048,3072):
            z=int(start[2])+dz
            curves=list(afv(tile,pin['sha256'],z))
            banks=windows(curves,z,start)
            choices=predict(banks)
            for cell,choice in choices.items():
                lower,upper=banks[cell]
                counts=[Counter(k for _,k in s) for s in (lower,upper)]
                for a,idx in lower:
                    for b,jdx in upper:
                        if idx!=jdx or any(c[idx]!=1 for c in counts): continue
                        truth=ordered_reference(curves[idx],z)
                        if truth is None:continue
                        t=np.arange(1.,48.)[:,None]/48
                        line=a[0]+t*(b[0]-a[0])
                        path=a[0]+(3*t*t-2*t**3)*(b[0]-a[0])+6*t*(1-t)*((1-t)*(a[0]-a[8])+t*(b[0]-b[8]))
                        values[name].append(np.linalg.norm(np.stack([line,path])-truth,axis=2))
    out={}
    for k,v in values.items():
        maxima=np.max(v,axis=2)
        out[k]=dict(eligible=len(v),order=['straight_chord','two_way_curve'],
            peak_median=np.round(np.median(maxima,axis=0),5).tolist(),
            lower_peak=[int((maxima[:,j]<maxima[:,1-j]-1e-9).sum()) for j in range(2)],
            median_xy=np.round(np.median(v,axis=0),5).tolist())
    return out
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('folder')
    print(json.dumps(measure(p.parse_args().folder),indent=2))
