"""Contact samples across the supporting surfaces on R4."""
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).parent))
from capture import pairs,write_json
from validate import tree

out=Path(sys.argv[-1])
report={}
for n,b in pairs.items():
    h=90 if n=='king_cloak' else 66
    src=np.load(out/(b+'.figure.npz'))
    arm=tree(src['v'],src['f'])
    v=np.load(out/(n+'-clean.npz'))['v']
    cloth=tree(v,np.load(out/(n+'-rest.npz'))['f'])
    rows={}
    for label,start,end,low,high in [('L',78,105,10,17),('R',-105,-78,10,17),('nape',-18,18,8,12),('upper',-30,30,14,18),('chest',120,134,14,18),('rear',-30,30,8,18)]:
        vals=[]
        for a in np.linspace(start,end,24):
            x,y=np.sin(np.radians(a)),np.cos(np.radians(a))
            for u in np.linspace(low,high,25):
                p=arm.ray_cast((x*40,y*40+1.5,h+40-u),(-x,-y,-1))[0]
                if p:
                    vals.append(cloth.find_nearest(p)[3])
        rows[label]=np.percentile(vals,[0,10,50,90,100]).tolist()
        samples=np.array(vals).reshape(24,25)
        print(label,np.round(np.median(samples,axis=0)[::3],2))
        print(n,label,np.round(rows[label],3),flush=True)
    report[n]=rows
    del arm,cloth
write_json(out/'contact.json',report)
