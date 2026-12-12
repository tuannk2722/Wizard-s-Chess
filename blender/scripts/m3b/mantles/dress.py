"""Build non-destructive R5 dressing studies on the neutral R4 copies."""
from pathlib import Path
import sys
import numpy as np
import bpy
from mathutils import Vector,Matrix
sys.path.insert(0,str(Path(__file__).parent))
from capture import pairs,open_blend
from scene import save,shot,material


def inspect_views(out,n,cape):
    king=n=='king_cloak'
    H=111 if king else 97
    offset=90 if king else 65
    whole=[0,1,H*.5]
    center=[0,1,offset]
    def show(label,look,loc=whole,size=H*1.115,neutral=True,clip=False):
        shot(out,n+'-'+label,loc,look,size,clip=clip,neutral=neutral)
    show('top',(0,0,1),center,55)
    show('board',(.45,-.79,1),center,58)
    show('front',(0,-1,0))
    show('rear',(0,1,0))
    show('angle',(.62,-1,.13))
    show('side',(1,0,0))
    show('collar',(.23,-1,.24),center,50)
    show('cut',(0,-1,0),[0,3,offset-9],58,False,True)
    show('bottom',(0,0,-1),[0,0,0],75)
    if not king:
        keys=cape.data.shape_keys.key_blocks
        for key in ('Lift.L','Lift.R'):
            keys[key].value=1
            bpy.context.view_layer.update()
            show(key,(0,-1,0))
            keys[key].value=0
        keys['Lift.L'].value=keys['Lift.R'].value=1
        bpy.context.view_layer.update()
        show('open',(0,-1,0))
        show('open-side',(.67,-1,.14))
        keys['Lift.L'].value=keys['Lift.R'].value=0
    for obj in bpy.context.scene.objects:
        if obj.type=='MESH' and obj!=cape:
            obj.hide_render=True
    show('inside',(-.25,-1,-.35),[0,2,58 if king else 40],98)
    show('lining',(0,0,-1),[0,2,0],76)
    show('cloth',(0,-1,0),[0,2,58 if king else 40],93)


def build(out,n,body):
    rest=out.parent/'m3b'/'rest'/(n+'.blend')
    path=out.parent/'m3b-r4'/(body+'.blend')
    open_blend(path)
    with bpy.data.libraries.load(str(rest),link=False) as (src,dst):
        assert n in src.objects
        dst.objects=[n]
    cape,=dst.objects
    cape.parent=None
    cape.matrix_world=Matrix.Identity(4)
    mesh=cape.data
    print(n,'normals',mesh.has_custom_normals,'modifiers',list(cape.modifiers),flush=True)
    scene=bpy.context.scene
    group=bpy.data.collections.new('R5 | Mantle')
    scene.collection.children.link(group)
    group.objects.link(cape)
    fit=dict(np.load(out/(n+'-clean.npz')))
    mesh.vertices.foreach_set('co',(fit['v']*.001).astype('f').ravel())
    mesh.update()
    if mesh.has_custom_normals:
        mesh.normals_split_custom_set_from_vertices([(0.,0.,0.)]*len(mesh.vertices))
    if not mesh.materials:
        mesh.materials.append(material('R5 | Cope',(.33,.45,.53)))
    if 'open' in fit:
        cape.shape_key_add(name='Basis',from_mix=False)
        for sign,side in [(1,'L'),(-1,'R')]:
            key=cape.shape_key_add(name='Lift.'+side,from_mix=False)
            co=np.where((fit['v'][:,0]*sign>0)[:,None],fit['open'],fit['v'])
            key.data.foreach_set('co',(co*.001).astype('f').ravel())
            key.value=0
            key.slider_min=0
            key.slider_max=1
    cape['baseline']=str(rest.name)
    cape['study']='R5 / neutral dressing only'
    cape['unit']='mm'
    scene['stage']='R5 / neutral mantle study'
    scene.name='R5 - '+n
    scene.render.filepath='//'+n+'-preview.png'
    H=111 if n=='king_cloak' else 97
    for obj in list(bpy.context.selected_objects):
        obj.select_set(False)
    bpy.context.view_layer.update()
    bpy.context.view_layer.objects.active=cape
    cape.select_set(True)
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            space=area.spaces.active
            space.shading.color_type='MATERIAL'
            space.overlay.show_overlays=False
            rv=space.region_3d
            rv.view_location=Vector([0.,0.,H*.0005])
            rv.view_rotation=Vector((-.18,1,-.065)).to_track_quat('-Z','Y')
            rv.view_distance=H*.00162
            rv.view_perspective='ORTHO'
    save(out,n)
    open_blend(out/(n+'.blend'))
    inspect_views(out,n,bpy.data.objects[n])


if __name__=='__main__':
    out=Path(sys.argv[-1])
    (out/'views').mkdir(exist_ok=True)
    for n,body in pairs.items():
        build(out,n,body)
