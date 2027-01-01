"""Build observations solely from contiguous runs outside a 47-plane mask."""
import numpy as np
def visible(curve,z,sign):
    if sign not in (-1,1) or not np.isfinite(z):raise ValueError('Invalid plane or side')
    v=np.asarray(curve,float)
    if v.ndim!=2 or v.shape[1]!=3:raise ValueError('Need XYZ coordinates')
    dist=(v[:,2]-z)*sign-24
    selected=np.flatnonzero(dist>=0)
    if not len(selected):return
    for run in np.split(selected,np.flatnonzero(np.diff(selected)!=1)+1):
        for ix in (run,run[::-1]):
            t=dist[ix]
            if t[0]>8:continue
            j=np.flatnonzero(t>=t[0]+8)
            if not len(j):continue
            n=j[0]+1
            if np.any(np.diff(t[:n])<=0) or np.any(t[n:]<=t[0]+8):continue
            p=v[ix[:n],:2]
            if not np.isfinite(p).all():raise ValueError('Nonfinite visible coordinate')
            def positions(q):return np.column_stack([np.interp(q,t[:n],a) for a in p.T])
            h=np.arange(1.,9.);d=positions(t[0]+h)-p[0]
            pos=np.arange(9.);base=positions(pos);dt=np.minimum(pos-t[0],0)[:,None]
            strict=base+dt*(d[-1]/8)
            yield strict, strict[0]+pos[:,None]*(d[-1]/8)
