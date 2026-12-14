"""Static royal miniatures. Source and control points are in scene millimetres."""
from pathlib import Path
import bpy,numpy as np,sys,json
from mathutils import Matrix
sys.path.insert(0,str(Path(__file__).parent))
from test import pair,out
from capture import mesh_data,open_blend
from scene import material,save,shot,configure
from riding import ease
base=out.parent
r8=base/'m3b-r8'
r9=base/'m3b-r9e'
args=sys.argv[sys.argv.index('--')+2:]

def put(obj,v):
    obj.shape_key_clear()
    obj.matrix_world=Matrix.Identity(4)
    obj.data.vertices.foreach_set('co',(.001*v).astype('f').ravel())
    obj.data.update()

def legs(p,k,cloth):
    x,y,z=p.T
    h=55 if k else 50
    j=28 if k else 24
    a=35 if k else 29
    knee=33.2 if k else 26
    hip=-6 if k else -5
    front=-31 if k else -27
    # Smooth quarter turns around the knee and hip, preserving layer order.
    rk,rh=(9.,10.) if k else (8.,9.)
    ankle=j-rk
    t=np.clip((z-ankle)/(2*rk),0,1)*np.pi*.5
    u=np.clip((h+rh-z)/(2*rh),0,1)*np.pi*.5
    mid=np.clip((z-j-rk)/(h-rh-j-rk),0,1)
    d=y-(1 if k else 0)
    if cloth:
        d+=.27*np.sin(x*1.65)*ease((-y-2)/6)*ease((h-z)/8)
        x=x*(1-.075*ease((z-8)/21))
    # Compress the layers together on the inner arcs.
    depth=d-.61*np.logaddexp(0,d-3.8)*ease((h+6-z)/14)
    depth+=.52*np.logaddexp(0,-depth-5)*ease((z-j)/12)*ease((h+rh-z)/6)
    yy=front+rk-(rk-depth)*np.cos(t)+(hip-rh-front-rk)*mid+(rh+depth)*np.cos(u)
    zz=knee-rk+(rk-depth)*np.sin(t)+(a-knee)*mid+(rh+depth)*(1-np.sin(u))
    zz+=np.minimum(z-ankle,0)*(knee-rk)/ankle+np.maximum(z-h-rh,0)
    if cloth:
        edge=-24 if k else -19.8
        level=28.32 if k else 21.35
        yy-=np.logaddexp(0,yy-edge)*ease((level+1-zz)/4)
        zz+=np.logaddexp(0,3*(level-zz))/3*ease((yy-edge+1)/.9)
    # Preserve the original tailoring at the belt seam.
    lock=ease((z-h-2.5)/4.5)
    return np.c_[x+(p[:,0]-x)*lock,yy+(hip+d-yy)*lock,zz+(z-h+a-zz)*lock]

def arm(p,k):
    x,y,z=p.T
    side=np.sign(x)
    u=abs(x)
    if k:
        from mathutils import Vector
        pivot=np.array([14,3.6,79])
        R=np.array(Vector((12,-3.6,-20)).rotation_difference(Vector((6,-18,-13))).to_matrix())
        w=ease(((u-14)*.5+(79-z)*.87)/12)
        q=(p-pivot)@R.T+pivot
        q[:,2]-=2.3*ease((60-z)/10)
        return p+(q-p)*w[:,None]+[0,-7,-20]
    w=ease((u-18.2)/13)
    q=np.maximum(u-19,0)
    yy=y*(1-w)-5-q*.74
    zz=z-21-w*(10.6+.17*(u-37))
    zz+=np.logaddexp(0,35.88-zz)
    return np.c_[side*(19+(u-19)*(1-w)+w*(y+1)*.86),yy,zz]

def seat(n):
    k=n=='king'
    shift=np.array([0,-7,-20] if k else [0,-5,-21])
    objects=open_blend(r9/'king.blend' if k else base/'m3b-r4/queen_body.blend')
    for extra in list(bpy.context.scene.objects):
        if extra.type!='MESH':bpy.data.objects.remove(extra,do_unlink=True)
    ref=np.load(r9/'king_figure.npz' if k else base/'m3b-r4/queen_body-figure.npz')
    parts={}
    for obj in objects:
        key=obj.name.split('.')[-1]
        data=mesh_data(obj)
        v=data['v'].astype(float)
        x,y,z=v.T
        b=v+shift
        if key=='figure':
            mask=z<(65 if k else 59)
            for side in 'LR':
                idx=ref[side+'arm']
                mask[idx]=False
                if not k or side=='L':b[idx]=arm(v[idx],k)
            b[mask]=legs(v[mask],k,False)
        if key=='fabric':b=legs(v,k,True)
        if key.startswith('sleeve') and (not k or key.endswith('L')):b=arm(v,k)
        if key=='king_cloak':
            w=ease((81-z)/40)
            b[:,2]+=w*(28+.59*(38-z))
            b[:,0]*=1-.52*w
            b[:,1]+=w*(9-.53*y)
            b[:,1]-=5*ease((abs(x)-11)/7)*ease((80-z)/16)*ease((y+2)/9)
        put(obj,b)
        parts[key]=(b,data['f'])
    if k:
        from regalia import enamel
        shell=enamel(shift)
        data=mesh_data(shell)
        parts['case']=(data['v'],data['f'])
    chair=n+'_throne'
    with bpy.data.libraries.load(str(r8/(chair+'.blend'))) as (src,dst):
        dst.objects=[a for a in src.objects if a==chair]
    obj=dst.objects[0]
    bpy.context.scene.collection.objects.link(obj)
    v=np.load(r8/(n+'-saved.npy')).astype(float)
    v[:,0]*=1.08 if k else 1.14
    v[:,1]*=1. if k else 1.04
    put(obj,v)
    obj.data.materials.clear()
    obj.data.materials.append(material('Honey ivory',(.56,.34,.17)))
    throne=(v,np.load(r8/(chair+'.npz'))['f'])
    bpy.context.view_layer.update()
    center=(0,-8,48 if k else 40)
    span=109 if k else 94
    configure(n,center,span)
    bpy.context.scene['stage']='M3B R10 + R11'
    bpy.context.scene.name='Royal | '+n
    for label,d in [('front',(0,-1,.07)),('angle',(.69,-1,.37)),('side',(1,0,.03))]:
        shot(out,n+'-'+label,center,d,(121 if k else 108) if label=='angle' else span)
    report={}
    if k:
        for key in ['king_sword','figure','sleeveR','king_cloak']:
            report['case-'+key]=pair(parts['case'],parts[key])
            print('case',key,report['case-'+key],flush=True)
        shot(out,'enamel',(-16.26,-28.86,78.9),(0,-1,.02),42)
        shot(out,'crown',(-16.26,-28.86,60),(0,-1,.35),15)
    for key,val in parts.items():
        report[key]=pair(val,throne)
        print(n,key,report[key],flush=True)
    report['figure-fabric']=pair(parts['figure'],parts['fabric'])
    print(n,'cloth',report['figure-fabric'],flush=True)
    (out/(n+'-contacts.json')).write_text(json.dumps(report,indent=2))
    if '--save' in args:
        save(out,n)
        bpy.ops.export_scene.gltf(filepath=str(out/(n+'.glb')),export_format='GLB',
            export_animations=False,export_cameras=False,export_texcoords=False,export_materials='NONE',
            export_image_format='NONE',export_normals=False)

for n in args:
    if n in ('king','queen'):seat(n)
