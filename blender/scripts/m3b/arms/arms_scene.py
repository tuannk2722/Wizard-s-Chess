"""Create neutral R4 scene copies and view the hands and underarms from both sides."""
from pathlib import Path
import sys
import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'garments'))
from source import NAMES,read_json,open_blend
from scene import load_buffers,material,marker,shot,save


def pictures(out,n,stage,info):
    for side in 'LR':
        s=info[side]
        basis=np.array(s['basis'])
        x,y,z=basis.T
        wrist=np.array(s['center'])
        length=12*s['scales'][2]
        center=wrist+z*length*.46+x*.56+y*.84
        prefix=n+'-'+side+'-'+stage
        # Hide only the separate skirt while inspecting each palm.
        fabric=bpy.data.objects[n+'.fabric']
        fabric.hide_render=True
        shot(out,prefix,center,y+.14*z+.29*x,length*1.53,neutral=True)
        if stage=='new':
            shot(out,prefix+'-back',center,-y+.2*z-.23*x,length*1.44,neutral=True)
            shot(out,prefix+'-cuff',wrist,z+.62*x+.74*y,length*1.72)
        fabric.hide_render=False
        if side=='L':
            mid=wrist+np.array(s['frame'])[:,2]*(s['start']*.65)
            view=(0,-1,-.11)
            span=length*2.3-s['start']
            shot(out,n+'-arm-'+stage,mid,view,span,neutral=True)
            if stage=='new':
                obj=bpy.data.objects[n+'.sleeveL']
                obj.hide_render=True
                shot(out,n+'-inside',mid,view,span)
                obj.hide_render=False


def create(out,n):
    info=read_json(out/(n+'-joints.json'))
    open_blend(out.parent/'m3b-r3'/(n+'.blend'))
    pictures(out,n,'old',info)
    old=bpy.data.objects[n+'.figure']
    mats=list(old.data.materials)
    assert len(mats)==4
    uv=old.data.uv_layers.active.name if old.data.uv_layers else ''
    mats.extend([material('R4 | Carved hand and arm',(.78,.61,.39)),
                 material('R4 | Turned edge',(.48,.33,.19))])
    bpy.data.objects.remove(old,do_unlink=True)
    body=load_buffers(out,n,'figure',mats,uv)
    d=np.load(out/(n+'-figure.npz'))
    body.vertex_groups.new(name='R3.Pelvis_and_thighs').add(d['edit'].tolist(),1,'REPLACE')
    for side in 'LR':
        s=info[side]
        sleeve=load_buffers(out,n,'sleeve'+side,mats,uv)
        sleeve.vertex_groups['Waist'].name='R4.Sleeve_root'
        cloth=np.load(out/(n+'-sleeve'+side+'.npz'))
        sleeve.vertex_groups.new(name='R4.Cuff').add(cloth[side+'lip'].tolist(),1,'REPLACE')
        sleeve['construction']='Open sleeve with returned edge. Root coincident with body seam.'
        for key in ('arm','wrist','hand','root'):
            body.vertex_groups.new(name='R4.'+side+'.'+key).add(d[side+key].tolist(),1,'REPLACE')
        for key in ('elbow','center'):
            marker('R4.'+side+'.'+('wrist' if key=='center' else key),s[key])
        for finger,path in zip(['Little','Ring','Middle','Index','Thumb'],s['paths']):
            for i,point in enumerate(path[1:]):
                marker('R4.'+side+'.'+finger+'.'+str(i),point)
    scene=bpy.context.scene
    scene.name='M3B R4 - '+n
    scene['stage']='M3B R4 / arms and hands / rest'
    scene.render.filepath='//'+n+'-frame.png'
    scene.display.shading.color_type='MATERIAL'
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            view=area.spaces.active
            view.shading.color_type='MATERIAL'
            view.overlay.show_overlays=False
            view.clip_start=.00001
            rv=view.region_3d
            rv.view_location=Vector([0,0,d['v'][:,2].max()*.00058])
            rv.view_distance=.165
            rv.view_rotation=Vector((.07,1,-.1)).to_track_quat('-Z','Y')
            rv.view_perspective='ORTHO'
    save(out,n)
    open_blend(out/(n+'.blend'))
    pictures(out,n,'new',info)


if __name__=='__main__':
    folder=Path(sys.argv[-1])
    (folder/'views').mkdir(exist_ok=True)
    for n in NAMES:
        create(folder,n)
