"""Temporary board studies, no runtime or master changes."""
import bpy,sys,math
from pathlib import Path
from mathutils import Vector,Matrix
out=Path(sys.argv[-1])
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'m3a'))
from previews import configure_render
bpy.ops.wm.open_mainfile(filepath=str(out.parent/'m3b-r12/preview.blend'),load_ui=False,use_scripts=False)
scene=configure_render()
scene.display.shading.color_type='OBJECT'
scene.display.shading.show_shadows=False
scene.display.shading.show_cavity=True
scene.display.shading.cavity_type='WORLD'
scene.render.resolution_x=scene.render.resolution_y=1440
models={}
for j,n in enumerate('king queen bishop rook knight pawn'.split()):
    col=bpy.data.collections[n]
    models[n]=[(ob,ob.location-Vector(((j-2.5)*.066,0,0))) for ob in col.objects]
    scene.collection.children.unlink(col)
camera=bpy.data.cameras.new('Study')
camera.type='ORTHO'
camera.clip_start=.001
cam=bpy.data.objects.new('Study',camera)
scene.collection.objects.link(cam)
scene.camera=cam
def shot(name,dir,span,h):
    target=Vector((0,0,h))
    cam.location=target+Vector(dir).normalized()*1.5
    cam.rotation_euler=(-Vector(dir)).to_track_quat('-Z','Y').to_euler()
    if dir==(0,0,1):cam.rotation_euler=(0,0,0)
    camera.ortho_scale=span
    scene.render.filepath=str(out/(name+'.png'))
    bpy.ops.render.render(write_still=True)
def clear():
    for ob in list(scene.objects):
        if ob!=cam:bpy.data.objects.remove(ob,do_unlink=True)
def tile(i,j,x,y,s):
    bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y,-.002))
    obj=bpy.context.object
    obj.dimensions=(s-.00032,s-.00032,.004)
    obj.color=(.29,.38,.41,1) if (i+j)%2 else (.085,.128,.15,1)
def add(n,x,y,sg,diagonal=False):
    yaw=(math.copysign(math.pi/4,-x*sg) if x else math.pi/4) if diagonal and n=='knight' else 0
    for ob,offset in models[n]:
        obj=ob.copy()
        scene.collection.objects.link(obj)
        obj.location=Vector((x,y,0))+Matrix.Rotation(yaw,3,'Z')@offset*sg
        obj.rotation_euler.z=yaw+(0 if sg==1 else math.pi)
        obj.color=(.95,.81,.57,1) if sg==-1 else (.35,.082,.045,1)
if __name__=='__main__':
    for pitch,diagonal in [(60,False),(60,True),(72,False)]:
        label=str(pitch)+('-45' if diagonal else '')
        s=pitch*.001
        clear()
        for i in range(8):
            for j in range(8):
                x,y=(i-3.5)*s,(j-3.5)*s
                tile(i,j,x,y,s)
                if j in (0,1,6,7):
                    add('rook knight bishop queen king bishop knight rook'.split()[i] if j in (0,7) else 'pawn',x,y,1 if j>4 else -1,diagonal)
        shot('top-'+label,(0,0,1),s*8.32,0)
        shot('angle-'+label,(.42,-1,1.15),s*10.96,.035)
        clear()
        for j in range(2):
            y=(j-.5)*s
            tile(0,j,0,y,s)
            add('knight',0,y,1 if j else -1,diagonal)
        shot('pair-'+label,(1,0,.08),.16,.043)
