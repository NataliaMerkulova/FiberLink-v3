"""Draw separate virtual paths from exterior-only XYZ curves in one scan window."""
import json, argparse, hashlib, sqlite3
from pathlib import Path
import numpy as np
from exterior import visible
from masked import compare
from caution import shortlist
from review import render

def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream,'sha256').hexdigest()

def afv(path, expected, z):
    """Stream trusted, complete, local AFV v2 curves from the requested depth slab."""
    if digest(path)!=expected:
        raise ValueError('AFV SHA256 mismatch')
    db=sqlite3.connect(path.resolve().as_uri()+'?mode=ro&immutable=1',uri=True)
    try:
        db.execute('pragma trusted_schema=OFF')
        db.execute('pragma query_only=ON')
        if not json.loads(db.execute("select value from metadata where key='complete'").fetchone()[0]):
            raise ValueError('Incomplete AFV')
        query='select id,point_count from fibers where max_z>=? and min_z<=? order by id'
        for fid,count in db.execute(query,(z-33,z+33)):
            chunks=[]
            n=0
            for first,blob in db.execute('select first_segment,points from blocks where fiber_id=? order by first_segment',(fid,)):
                part=np.frombuffer(blob,'<f8').reshape(-1,3)
                if n!=first or len(part)<2 or (chunks and not np.array_equal(part[0],chunks[-1][-1])):
                    raise ValueError('Inconsistent block sequence')
                chunks.append(part[1:] if chunks else part)
                n+=len(part)-1
            if not chunks or n+1!=count:
                raise ValueError('Incomplete curve')
            yield np.concatenate(chunks)
    finally:
        db.close()

def nearby(xy,center):
    return min(np.linalg.norm(xy+o-center) for o in (0.,1.5))<=64

def collect(curves,z):
    if type(z)!=int or abs(z)>1e7:
        raise ValueError('Use an integer center Z')
    banks=[[],[]]
    for curve in curves:
        v=np.asarray(curve)
        if v.ndim!=2 or v.shape[1]!=3 or v.dtype.kind not in 'iuf' or not np.isfinite(v).all() or np.abs(v.astype(float)).max(initial=0)>1e7:
            raise ValueError('Use finite native XYZ triples')
        for k,sign in enumerate((-1,1)):
            banks[k].extend(a for a,_ in visible(v,z,sign))
    return [sorted(b,key=lambda a:tuple(a.flat)) for b in banks]

def preview(banks,z,center):
    c=np.asarray(center)
    if c.shape!=(2,) or c.dtype.kind not in 'iuf' or not np.isfinite(c).all():
        raise ValueError('Expected a finite XY center')
    l,u=[[a for a in b if nearby(a[0],c)] for b in banks]
    q=compare(l,u)
    q.update(xy_center=c.tolist(),z=z,lower=[a[0].tolist() for a in l],upper=[a[0].tolist() for a in u],status='unverified',units='native XYZ intervals')
    q['arms']=[[[[float(x),float(y),z+sign*(24+k)] for k,(x,y) in enumerate(a)] for a in group] for group,sign in ((l,-1),(u,1))]
    order=set(shortlist(l,u))
    for p in q['two_way']:
        p['shortlist']=tuple(p['pair']) in order
        i,j=p['pair']
        p['xyz']=[[float(x),float(y),int(t)] for (x,y),t in zip([l[i][0],*p.pop('xy'),u[j][0]],range(z-24,z+25),strict=True)]
    return q

def export(q,out):
    if q.get('accepted')!=[] or q.get('no_match') is not True or q.get('status')!='unverified':
        raise ValueError('Review paths must remain unaccepted')
    card=render(q)
    out.mkdir(exist_ok=False)
    (out/'review.html').write_text(card,encoding='utf-8')
    for k,p in enumerate(q['two_way']):
        path=out/f'preview_{k:04}.obj'
        with path.open('x') as stream:
            stream.write('# Unverified virtual path in native XYZ. No source edits.\n')
            for x,y,z in p['xyz']:
                stream.write(f'v {x} {y} {z}\n')
            stream.write('l '+' '.join(str(i) for i in range(1,50))+'\n')
    (out/'options.json').write_text(json.dumps(q,indent=2,allow_nan=False)+'\n')

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('file',type=Path)
    p.add_argument('folder',type=Path)
    p.add_argument('--center',type=float,nargs=2,required=True,metavar=('X','Y'))
    p.add_argument('--z',type=int,required=True)
    p.add_argument('--sha256',help='Required for local complete AFV exports')
    a=p.parse_args()
    try:
        if a.file.suffix.lower()=='.afv':
            if not a.sha256:p.error('AFV requires --sha256')
            curves=afv(a.file,a.sha256,a.z)
        else:
            obj=json.loads(a.file.read_text())
            if set(obj)!={'curves'}:raise ValueError('Use an object containing only curves')
            curves=obj['curves']
        result=preview(collect(curves,a.z),a.z,a.center)
        result['source_sha256']=digest(a.file)
        export(result,a.folder)
        print(len(result['two_way']),'virtual paths. No accepted links.')
    except (ValueError,TypeError,OverflowError,IndexError,OSError,sqlite3.Error) as exc:p.error(str(exc))
if __name__=='__main__':main()
