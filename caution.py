"""Prioritize a subset for manual review. Retain the full list and abstention."""
import numpy as np
from pairguard import inspect

def shortlist(left,right):
    """Combined offers plus unused-end bends with three tighter reciprocal votes."""
    if not len(left) or not len(right):
        return []
    q=inspect(left,right,[0.,0.])
    keep=set(map(tuple,q['combined']))
    a,b=np.asarray(left,float),np.asarray(right,float)
    candidates=set(map(tuple,q['original']))-keep
    for k in (8,6,4):
        if not candidates:break
        x=a[:,0]+(24/k)*(a[:,0]-a[:,k])
        y=b[:,0]+(24/k)*(b[:,0]-b[:,k])
        miss=np.linalg.norm(x[:,None]-y[None,:],axis=-1)
        row=miss<=miss.min(1,keepdims=True)+1e-10
        col=miss<=miss.min(0,keepdims=True)+1e-10
        votes=(miss<=6)&row&col&(row.sum(1,keepdims=True)==1)&(col.sum(0,keepdims=True)==1)
        candidates.intersection_update(map(tuple,np.argwhere(votes).tolist()))
    return sorted(keep|candidates)
