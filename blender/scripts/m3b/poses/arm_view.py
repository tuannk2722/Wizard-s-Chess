"""Examine each saved arm, first with its sleeve and then with the sleeve hidden."""
from pathlib import Path
import json,sys,numpy as np
sys.path.insert(0,str(Path(__file__).parent))
from test import out,pair
from capture import open_blend,mesh_data
from scene import shot
from surface import intersect

def inspect(folder):
    objs=open_blend(folder/'king.blend')
    ref=np.load(out.parent/'m3b-r9e/king_figure.npz')
    parts={}
    for obj in objs:
        key=obj.name.split('.')[-1]
        obj.hide_render=key not in ('figure','sleeveR','sleeveL')
        if not obj.hide_render:
            a=mesh_data(obj)
            parts[key]=(a['v'],a['f'])
    for state in ['cloth','arm']:
        for side,sign in [('L',1),('R',-1)]:
            shot(out,folder.name+'-'+state+side,(15*sign,-11,49),(sign,-.35,.28),40)
        for obj in objs:obj.hide_render=not obj.name.endswith('figure')
    b,f=parts['figure']
    report={}
    for side in 'LR':
        live=np.zeros(len(b),bool)
        live[ref[side+'arm']]=True
        arm=f[live[f].all(1)]
        body=f[~live[f].any(1)]
        sleeve=parts['sleeve'+side]
        # Exclude the shared shoulder attachment ring from cross-mesh tests.
        inside=arm[~np.isin(arm,ref[side+'root']).any(1)]
        checks=dict(arm_self=len(intersect(b,arm)),cloth_self=len(intersect(*sleeve)),
                    sleeve_torso=pair(sleeve,(b,body)),sleeve_arm=pair(sleeve,(b,inside)),
                    arm_torso=pair((b,inside),(b,body)))
        print(folder.name,side,checks,flush=True)
        report[side]=checks
    return report

results={name:inspect(out.parent/name) for name in sys.argv[sys.argv.index('--')+2:]}
(out/'arms.json').write_text(json.dumps(results,indent=2))
