"""Build the two-panel comparison from the two aggregate result files."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from pathlib import Path
import json
import numpy as np
folder=Path(__file__).resolve().parent
records=json.loads((folder/'results.json').read_text())
shape=json.loads((folder/'shapes.json').read_text())
ink='#17333a'; muted='#495f65'; teal='#00685f'; orange='#aa4925'; blue='#547590'
f,axs=plt.subplots(2,2,figsize=(12.6,8.5),facecolor='#fcfbf6')
f.subplots_adjust(left=.20,right=.963,top=.737,bottom=.164,hspace=.62,wspace=.28)
f.text(.046,.917,'Which paths match the published trace?',size=22,color=ink,weight='bold')
f.text(.048,.858,'Six AFV tiles   /   47 planes hidden per interval   /   Exterior observations only   /   No automatic joins',size=12,color=muted)
f.text(.20,.789,'Full matches  /  Different-ID offers',size=13,weight='bold',color=ink)
f.text(.634,.789,'Median XY error by plane',size=13,weight='bold',color=ink)
for row,(name,v) in enumerate(records.items()):
    a,b=axs[row]
    for q in (a,b):
        q.set_facecolor('#fcfbf6');q.spines[:].set_visible(False)
        q.tick_params(length=0,labelcolor=muted,labelsize=10)
        q.set_axisbelow(True)
    a.text(-.47,1.055,name,transform=a.transAxes,weight='bold',color=ink,size=14)
    a.text(-.47,.941,f"{v['eligible']:,} intervals",transform=a.transAxes,color=muted,size=10.5)
    for n,(m,c) in enumerate([('combined',blue),('shortlist',teal),('two_way','#367f88')]):
        hits=v[m]['full'];width=100*hits/v['eligible']
        a.barh(2-n,width,color=c,height=.54)
        a.text(width+2.6,2-n,f"{hits}  /  {v[m]['different_id']}",color=ink,weight='bold',size=11,va='center')
    a.set_xlim(0,131);a.set_ylim(-.55,2.55)
    a.set_xticks([0,25,50,75,100],['0','25%','50%','75%','100%'])
    a.set_yticks([2,1,0],['Combined','Shortlist','Full list'],color=ink,fontsize=11)
    a.grid(axis='x',alpha=.25)
    for s,c,l in zip(shape[name]['median_xy'],(orange,teal),('Straight chord','FiberLink')):
        b.plot(range(-23,24),s,color=c,label=l,lw=2.7)
    b.set_xticks([-23,-12,0,12,23]);b.set_xlim(-24,24);b.set_ylim(0,2.85)
    b.set_xlabel('Plane relative to center',size=10.5,color=muted);b.set_ylabel('Native voxels',size=10.5,color=muted)
    b.grid(axis='y',alpha=.24)
    if row==0:b.legend(ncol=2,loc='upper center',frameon=False,fontsize=10)
f.text(.047,.072,'Left   Each match requires a shared source ID and ≤12 voxels of XY error at every hidden plane and interior vertex.',color=ink,size=10.5)
f.text(.047,.036,'Right   Both curves use the same correctly paired endpoints. This isolates shape error. Physical continuity is unverified.',color=ink,size=10.5)
f.savefig(folder/'comparison.png',dpi=150)
