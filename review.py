"""Draw two native-coordinate projections without web access or asset dependencies."""
import html
from pathlib import Path

def profile(q,offer,axis):
    i,j=offer['pair']
    lower,upper=q['arms'][0][i],q['arms'][1][j]
    bridge=offer['xyz']
    z=q['z']
    values=[p[axis] for p in [*lower,*bridge,*upper]]
    lo=min(values);hi=max(values)
    mid=(lo+hi)/2
    span=max(4,(hi-lo)*1.24)
    x=lambda v: 66+(v-z+32)*6.7
    y=lambda v: 101-(v-mid)*140/span
    def line(points,color,dash=''):
        path=' '.join(f'{x(p[2]):.3f},{y(p[axis]):.3f}' for p in points)
        return f'<polyline points="{path}" fill="none" stroke="{color}" stroke-width="2.7" stroke-linejoin="round" stroke-dasharray="{dash or "none"}"/>'
    ax='XY'[axis]
    s=f'<svg viewBox="0 0 520 216" role="img" aria-label="{ax} by Z"><rect x="{x(z-24)}" y="21" width="321.6" height="160" fill="#eef2f4"/>'
    for v in [mid-span/2,mid,mid+span/2]:
        s+=f'<path d="M66 {y(v)}h429" stroke="#cbd5d6"/><text x="60" y="{y(v)+4}" text-anchor="end">{v:.1f}</text>'
    s+=f'<text x="12" y="14">{ax}</text><text x="280" y="14" text-anchor="middle">47 hidden planes</text>'
    for a in [-24,0,24]:
        s+=f'<text x="{x(z+a)}" y="204" text-anchor="middle">{z+a}</text>'
    s+='<text x="504" y="204">Z</text>'
    s+=line([bridge[0],bridge[-1]],'#7a858f','4 4')+line(bridge,'#bd521b')+line(lower,'#006960')+line(upper,'#006960')
    return s+'</svg>'

def render(q):
    page=['''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'">
<title>FiberLink | Review paths</title><style>
body{max-width:1050px;margin:auto;padding:30px 4%;font:16px/1.55 system-ui;color:#15343e;background:#f8f7f1}
h1{font:46px Georgia;margin:5px 0 14px}h2{font-size:20px}section{padding:18px 22px;background:white;margin:24px 0;border:1px solid #d4dddd;border-radius:8px;break-inside:avoid}svg{width:50%;font:11px system-ui;fill:#324d54}b{color:#006960}strong{color:#a23e09}code{overflow-wrap:anywhere}small{letter-spacing:.1em}a{color:#006960}
@media(max-width:720px){svg{width:100%}} </style><small>INKDNA / FIBERLINK</small><h1>Inspect the proposed paths</h1>''']
    esc=lambda x:html.escape(str(x))
    page.append(f"<p>XYZ center {esc(q['xy_center'])} at Z {esc(q['z'])} · {len(q['lower'])} lower and {len(q['upper'])} upper arms · {len(q['two_way'])} paths · zero accepted.</p>")
    page.append('<p><b>Green</b> shows estimates from the exterior. <strong>Orange</strong> is the proposed curve. The gray dashed chord is a geometric comparison. Axis ranges vary. Check the original volume and adjacent tiles for occupied space and rival fibers. Any path may be declined.</p>')
    if not q['two_way']:page.append('<section>No reciprocal pair met the rule. Keep this window unresolved.</section>')
    for k,a in sorted(enumerate(q['two_way']),key=lambda p:(not p[1]['shortlist'],p[0])):
        label='Combined baseline' if a['also_combined'] else 'Additional bend · three supporting spans' if a['shortlist'] else 'Additional bend · further review'
        i,j=a['pair']
        page.append(f'<section><h2>Path {k} · {label}</h2>Lower {int(i)} to upper {int(j)} · <a href="preview_{k:04}.obj">OBJ overlay</a><p>'+profile(q,a,0)+profile(q,a,1)+'</p></section>')
    page.append('<p>The sorting rule is experimental. No path is a verified physical join. Review numeric values in <a href="options.json">options.json</a>.</p></html>')
    return ''.join(page)
