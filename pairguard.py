"""Suggest separate virtual 47-plane paths using a supplied registration warning."""
import json,argparse
from pathlib import Path
import numpy as np

def inspect(lower,upper,correction):
    l,u=[np.asarray(x) for x in (lower,upper)]
    d=np.asarray(correction)
    if any(x.ndim!=3 or x.shape[1:]!=(9,2) for x in (l,u)) or d.shape!=(2,):
        raise ValueError('Expected two N by 9 by 2 arrays and one XY shift')
    if any(x.dtype.kind not in 'iuf' or not np.isfinite(x).all() or abs(x.astype(float)).max(initial=0)>1e7 for x in (l,u,d)):
        raise ValueError('Expected finite numeric data')
    l,u,d=[x.astype(float) for x in (l,u,d)]
    def match(b):
        delta=b[None,:,0]-l[:,None,0]
        p=6*(l[:,0]-l[:,8])[:,None];q=6*(b[:,8]-b[:,0])[None]
        mag=lambda x:np.linalg.norm(x,axis=-1)
        def mutual(z):
            if not z.size:return np.zeros(z.shape,bool)
            def best(i):
                near=z<=z.min(i,keepdims=True)+1e-10
                return near&(near.sum(i,keepdims=True)==1)
            return best(0)&best(1)&(z<=12)
        line=mutual(np.maximum(mag(delta-p),mag(delta-q)))
        center=delta-(p+q)/2
        more=mutual(mag(center))&~line.any(1)[:,None]&~line.any(0)[None]
        energy=mutual(np.sqrt((center**2+(p-q)**2/12).sum(-1)))
        return line|more,line|(more&energy)
    original,_=match(u)
    b=u-d
    moved,strong=match(b)
    ids=lambda m:np.argwhere(m).tolist()
    out=dict(original=ids(original),alternatives=ids(moved),combined=ids(strong),extra=[],accepted=[],no_match=True)
    if original.any() or np.linalg.norm(d)<=12:return out
    for i,j in ids(strong):
        witnesses=[[a,h] for a,h in ids(strong) if a!=i and h!=j]
        if not witnesses:continue
        t=np.arange(1,48)[:,None]/48
        x=l[i];y=b[j]
        route=x[0]+(3*t**2-2*t**3)*(y[0]-x[0])+6*t*(1-t)*((1-t)*(x[0]-x[8])+t*(y[0]-y[8]))
        out['extra'].append(dict(pair=[i,j],witnesses=witnesses,xy=route.tolist()))
    return out

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('input',type=Path)
    try:
        x=json.loads(p.parse_args().input.read_text())
        if not isinstance(x,dict) or set(x)!={'lower','upper','correction'}:raise ValueError('Expected lower, upper and correction')
        print(json.dumps(inspect(**x),allow_nan=False,indent=2))
    except (ValueError,OSError,OverflowError,TypeError) as e:p.error(str(e))
if __name__=='__main__':main()
