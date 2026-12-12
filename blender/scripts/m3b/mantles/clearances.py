"""Local clearances and the swept paths of R4 sleeve and hand samples."""
from pathlib import Path
import sys
import numpy as np
from mathutils import Vector,Matrix
sys.path.insert(0,str(Path(__file__).parent))
from capture import pairs,read_json,write_json
from validate import tree


def regions(out,n,body):
    d=dict(np.load(out/(n+'-clean.npz')))
    cloth=np.load(out/(n+'-rest.npz'))
    source=out.parent/'m3b-r4'
    marks=read_json(source/(body+'-joints.json'))
    data=dict(np.load(source/(body+'-figure.npz')))
    figure=np.load(out/(body+'.figure.npz'))['v']
    robe=np.load(out/(body+'.fabric.npz'))['v']
    arm={s:np.load(out/(body+'.sleeve'+s+'.npz'))['v'] for s in 'LR'}
    a,b=(78,90) if n=='king_cloak' else (57,67)
    z=figure[:,2]
    sections=dict(neck=figure[(z>=b)&(z<b+10)],shoulders=figure[(z>=a)&(z<b)],
                  lower=robe,body=figure[z<a])
    result={}
    for side in 'LR':
        sections['sleeve'+side]=arm[side]
        sections['hand'+side]=figure[data[side+'hand']]
    states={'v':d['v']}
    if 'open' in d:
        for mode,sign in [('left',1),('right',-1)]:
            states[mode]=np.where(d['v'][:,0:1]*sign>0,d['open'],d['v'])
        states['open']=d['open']
    for mode,coordinates in states.items():
        v=(coordinates*.001).astype('f')*1000
        surface=tree(v,cloth['f'])
        metrics={}
        for label,values in sections.items():
            pts=values[::max(1,len(values)//22000)]
            distances=[surface.find_nearest(p)[3] for p in pts]
            metrics[label]=dict(samples=len(pts),minimum=min(distances),
                                nearest=pts[np.argmin(distances)].tolist())
        movements={}
        for side in 'LR':
            joint=marks[side]
            E=np.array(joint['elbow'])
            m=np.asarray(joint['frame'])
            zaxis=m[:,2]
            axis=Vector(np.cross(zaxis,m[:,0]))
            sleeve=arm[side]
            fore=sleeve[(sleeve-E)@zaxis>1.5]
            for item,pts in [('sleeve',fore[::9]),('hand',sections['hand'+side][::8])]:
                hits=set()
                before=pts
                sweep=[]
                for angle in range(5,61,5):
                    R=np.array(Matrix.Rotation(np.deg2rad(angle),3,axis))
                    after=(pts-E)@R.T+E
                    for i,(p,delta) in enumerate(zip(before,after-before)):
                        direction=Vector(delta)
                        if i not in hits and surface.ray_cast(p,direction.normalized(),direction.length)[0] is not None:
                            hits.add(i)
                    sweep.append([angle,len(hits)])
                    before=after
                movements[item+side]=dict(samples=len(pts),cumulative=sweep)
        result[mode]=dict(clearance=metrics,flexion=movements)
        print(n,mode,{k:round(x['minimum'],3) for k,x in metrics.items()},
              {k:x['cumulative'][-1] for k,x in movements.items()},flush=True)
        del surface
    write_json(out/(n+'-clearances.json'),result)


if __name__=='__main__':
    out=Path(sys.argv[-1])
    for n,b in pairs.items():
        regions(out,n,b)
