"""On-disk seat study and R4 waist seam comparison."""
import sys,json,bpy,numpy as np
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from test import out,pair
from capture import mesh_data,open_blend
from scene import shot,save,configure
counts={}
for n in ['queen','king']:
    src=np.load(out.parent/'m3b-r4'/(n+'_body-figure.npz'))
    cloth=np.load(out.parent/'m3b-r8'/(n+'-fabric.npz'))
    parts={}
    counts[n]={}
    for ob in open_blend(out/(n+'.blend')):
        a=mesh_data(ob)
        parts[ob.name.split('.')[-1]]=(a['v'],a['f'])
        counts[n][ob.name]=len(a['f'])
    r={'original':pair((src['v'],src['f']),(cloth['v'],cloth['f']))}
    for key in ['sleeveL','sleeveR','king_cloak']:
        if key in parts:r[key+'-fabric']=pair(parts[key],parts['fabric'])
    v,f=parts['figure']
    mask=src['v'][:,2]<(65 if n=='king' else 57)
    for side in 'LR':mask[src[side+'arm']]=False
    r['below']=pair((v,f[mask[f].all(1)]),parts['fabric'])
    print(n,r,flush=True)
    (out/(n+'-layers.json')).write_text(json.dumps(r,indent=2))
(out/'mesh-counts.json').write_text(json.dumps(counts,indent=2))
for obj in list(bpy.context.scene.objects):
    if obj.name not in ('king_scabbard','king_sword'):bpy.data.objects.remove(obj,do_unlink=True)
center=(-16.265,-28.86,72.65)
configure('Regalia',center,56)
bpy.context.scene.name='R10 | Royal pair'
bpy.context.scene['stage']='R10'
save(out,'king_sheathed')
bpy.data.objects['king_sword'].hide_render=True
shot(out,'case-top',(-16.265,-28.86,60.86),(0,-.4,-1),10)
bpy.data.objects['king_sword'].hide_render=False
shot(out,'pair',center,(0,-1,0),56)
bpy.data.objects['king_scabbard'].location.x=.010
shot(out,'separate',(-11.26,-28.86,72.65),(.15,-1,.05),56)
