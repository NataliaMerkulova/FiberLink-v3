"""Offline preview from a group of native XYZ polylines. No IDs or accepted links."""
from exterior import visible
from pairguard import inspect
import numpy as np
import argparse,json
def compare(left,right):
    if not len(left) or not len(right):
        return dict(two_way=[],combined=[],no_match=True,accepted=[])
    q=inspect(left,right,[0,0])
    combined=q['combined']
    t=np.arange(1,48,dtype=float)[:,None]/48
    out=[]
    for i,j in q['original']:
        a,b=left[i],right[j]
        xy=a[0]+(3*t*t-2*t**3)*(b[0]-a[0])+6*t*(1-t)*((1-t)*(a[0]-a[8])+t*(b[0]-b[8]))
        out.append(dict(pair=[i,j],also_combined=[i,j] in combined,xy=xy.tolist()))
    return dict(two_way=out,combined=combined,no_match=True,accepted=[])
def preview(curves,z):
    if type(z) is not int:raise ValueError('Use an integer center Z')
    banks=[]
    for sign in [-1,1]:
        bank=[]
        for i,v in enumerate(curves):
            for j,(a,_) in enumerate(visible(v,z,sign)):bank.append((a,[i,j]))
        bank.sort(key=lambda x:tuple(x[0].flat))
        banks.append(bank)
    out=compare(*[[a for a,_ in bank] for bank in banks])
    out.update(lower=[b for a,b in banks[0]],upper=[b for a,b in banks[1]],z_start=z-23,z_end=z+23)
    return out
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('file')
    try:
        with open(p.parse_args().file) as f:print(json.dumps(preview(**json.load(f)),allow_nan=False))
    except (ValueError,TypeError,OSError,OverflowError) as e:p.error(str(e))
