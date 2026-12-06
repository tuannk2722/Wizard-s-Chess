"""Build a local noncommercial study from the two original British Museum scans.

Open the approved M1 .blend as the starting scene. Paths after -- are the queen
GLB, knight GLB and output directory. All transforms below are in scene metres.
"""
import hashlib
import json
import math
import sys
from pathlib import Path

import bpy
import bmesh
from mathutils import Matrix, Vector

queen_path, knight_path, output = map(Path,sys.argv[sys.argv.index("--")+1:])
output=output.resolve()
output.mkdir(parents=True,exist_ok=True)
scene=bpy.context.scene
scene.frame_set(0)
field=bpy.data.objects["Fixture"]
rig=bpy.data.objects["QueenRig"]
chair=bpy.data.objects["ThroneRoot"]
knight=bpy.data.objects["KnightIntact"]
parts=bpy.data.objects["KnightFragments"]
S=.06
hashes=["1519c5c94de8d4a53726e5b9b426b7352198b098fb4a7713befa33610c758826",
        "f8e9f737547de339f722e4de717185bff95661a445860eceae0b76499121d7e4"]

def load_scan(path,name,digest):
    if hashlib.sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError("Unexpected source version: "+path.name)
    existing=set(scene.objects)
    bpy.ops.import_scene.gltf(filepath=str(path))
    imported=set(scene.objects)-existing
    meshes=[o for o in imported if o.type=="MESH"]
    bpy.ops.object.select_all(action="DESELECT")
    for o in meshes:
        matrix=o.matrix_world.copy()
        o.parent=None
        o.matrix_world=Matrix.Identity(4)
        o.data.transform(matrix)
        o.select_set(True)
    bpy.context.view_layer.objects.active=meshes[0]
    bpy.ops.object.join()
    obj=bpy.context.object
    obj.name=name
    for o in set(scene.objects)-existing-{obj}:
        bpy.data.objects.remove(o,do_unlink=True)
    return obj

def normalize(obj,facing,height):
    # +X front in the queen's supplied Blender reference pack; knight faces -Y.
    rot=Matrix.Rotation(facing,4,'Z')
    obj.data.transform(rot)
    pts=[v.co.copy() for v in obj.data.vertices]
    lo=Vector([min(p[k] for p in pts) for k in range(3)])
    hi=Vector([max(p[k] for p in pts) for k in range(3)])
    mid=(lo+hi)*.5
    mid.z=lo.z
    obj.data.transform(Matrix.Scale(height/(hi.z-lo.z),4) @ Matrix.Translation(-mid))

interior=bpy.data.materials.new("Recovered inner stone")
interior.diffuse_color=(.17,.108,.055,1)
interior.use_nodes=True
shader=interior.node_tree.nodes.get("Principled BSDF")
shader.inputs["Base Color"].default_value=(.17,.108,.055,1)
shader.inputs["Roughness"].default_value=.93

def surface(obj):
    bm=bmesh.new()
    bm.from_mesh(obj.data)
    # Preserve loop UVs across the exporter partitions while closing coincident seams.
    bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.000002)
    return bm

def cut(bm,point,normal,slot):
    """Split at one plane and cap newly exposed edges; preserve the photographic UVs."""
    halves=[]
    for clear in [False,True]:
        half=bm.copy()
        cut=bmesh.ops.bisect_plane(half,geom=list(half.verts)+list(half.edges)+list(half.faces),
            plane_co=point,plane_no=normal,dist=1e-8,clear_inner=clear,clear_outer=not clear)
        rim=[e for e in cut["geom_cut"] if isinstance(e,bmesh.types.BMEdge) and e.is_boundary]
        if rim:
            for poly in bmesh.ops.holes_fill(half,edges=rim,sides=0)["faces"]:
                poly.material_index=slot
                poly.smooth=False
        halves.append(half)
    bm.free()
    return halves # negative half, positive half

def piece(bm,template,name,parent,transform):
    mesh=bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    for mat in template.data.materials:
        mesh.materials.append(mat)
    mesh.transform(transform)
    o=bpy.data.objects.new(name,mesh)
    scene.collection.objects.link(o)
    o.parent=parent
    return o

q=load_scan(queen_path,"QueenSource",hashes[0])
normalize(q,-math.pi/2,1)
k=load_scan(knight_path,"KnightScan",hashes[1])
# Both actors face one another in the fixture. Relative scaling is uniform.
normalize(k,math.pi,1)
for o in [bpy.data.objects["QueenSkin"],*knight.children,*parts.children,*chair.children]:
    if o.type=="MESH":
        bpy.data.objects.remove(o,do_unlink=True)
# Keep the measured capture rig. Convert the scan at its seated pose to
# rest coordinates for each bone, so the initial surface stays registered.
height=1.64*S
place=field.matrix_world @ Matrix.Translation((0,1.369*S,0)) @ Matrix.Scale(height,4)
# Keep a separately inspectable, textured, seated baseline before any cuts.
reference=bpy.data.scenes.new("Intact scans")
for original,matrix in [(q,place),(k,field.matrix_world @ Matrix.Scale(1.06*S,4))]:
    copy=original.copy()
    copy.data=original.data.copy()
    reference.collection.objects.link(copy)
    copy.matrix_world=matrix
cam=bpy.data.cameras.new("Review")
camera=bpy.data.objects.new("Review",cam)
reference.collection.objects.link(camera)
target=field.matrix_world @ Vector((0,.68*S,.65*S))
camera.location=target+Vector((.22,-.10,.095))
camera.rotation_euler=(target-camera.location).to_track_quat("-Z","Y").to_euler()
cam.type="ORTHO"
cam.ortho_scale=.21
cam.clip_start=.001
reference.camera=camera
reference.render.engine="BLENDER_WORKBENCH"
reference.display.shading.color_type="TEXTURE"
reference.display.shading.light="FLAT"
reference.render.resolution_x=1000
reference.render.resolution_y=680
reference.render.resolution_percentage=100
reference.render.filepath=str((output/"intact-reference.png").resolve())
bpy.ops.render.render(scene=reference.name,write_still=True)
bpy.data.libraries.write(str(output/"intact-reference.blend"),{reference},fake_user=True,compress=True)
bpy.data.scenes.remove(reference)
# Keep the raw albedo and UVs; light the working copy as rough carved material.
for obj in (q,k):
    source=obj.data.materials[0]
    albedo=next(n.image for n in source.node_tree.nodes if n.type=="TEX_IMAGE")
    mat=bpy.data.materials.new(obj.name+" aged ivory")
    mat.use_nodes=True
    bsdf=mat.node_tree.nodes.get("Principled BSDF")
    tex=mat.node_tree.nodes.new("ShaderNodeTexImage")
    tex.image=albedo
    mat.node_tree.links.new(tex.outputs["Color"],bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value=.86
    bsdf.inputs["Metallic"].default_value=0
    obj.data.materials[0]=mat
q.data.materials.append(interior)
slot=len(q.data.materials)-1

def smooth(a,b,x):
    t=max(0,min(1,(x-a)/(b-a)))
    return t*t*(3-2*t)


# Bind the scan in its seated reference pose. Copy the evaluated M1 transforms
# onto these rest axes; blending inverses of individually bent bind bones can
# magnify vertices near the elbow when two axes oppose one another.
skeleton=bpy.data.armatures.new("SeatedBind")
deform=bpy.data.objects.new("ScanSkeleton",skeleton)
scene.collection.objects.link(deform)
deform.parent=field
deform.matrix_parent_inverse=Matrix.Identity(4)
deform.matrix_basis=rig.matrix_basis.copy()
bpy.ops.object.select_all(action="DESELECT")
deform.select_set(True)
bpy.context.view_layer.objects.active=deform
bpy.ops.object.mode_set(mode="EDIT")
for pose in rig.pose.bones:
    bone=skeleton.edit_bones.new("Scan_"+pose.name)
    if pose.parent:
        bone.parent=skeleton.edit_bones["Scan_"+pose.parent.name]
    bone.head=pose.head
    bone.tail=pose.tail
    bone.align_roll(pose.matrix.to_3x3().col[2])
bpy.ops.object.mode_set(mode="OBJECT")
for pose in rig.pose.bones:
    follower=deform.pose.bones["Scan_"+pose.name]
    c=follower.constraints.new("COPY_TRANSFORMS")
    c.target=rig
    c.subtarget=pose.name
    c.owner_space=c.target_space="POSE"
bpy.context.view_layer.update()


def body(bm,name,bone):
    # The garment crosses the knees and shoulders. Adjacent courses of cloth
    # share the same weights at their boundary, unlike the rigid face and hands.
    import numpy as np
    o=piece(bm,q,name,deform,Matrix.Identity(4))
    mesh=o.data
    xyz=np.empty((len(mesh.vertices),3),dtype=np.float32)
    mesh.vertices.foreach_get("co",xyz.ravel())
    buckets={}
    for i,(x,y,z) in enumerate(xyz):
        side="R" if x<0 else "L"
        if name.startswith(("Lap","LowerRobe","LowerMantle","Gown")):
            # The film shows a single floor-length garment. The hem follows
            # both planted soles while the waist follows the torso.
            waist=smooth(.035,.49,z)
            left=smooth(-.155,.155,x)
            weights={"Sole_L":(1-waist)*left,"Sole_R":(1-waist)*(1-left),"Torso":waist}
        elif name.startswith("Shoulder"):
            w=smooth(.125,.18,abs(x))*(1-smooth(.57,.65,z))
            weights={bone:w,"Torso":1-w}
        elif name in ("CrossedSleeve","RightCuff"):
            # The crossed cuffs occupy the front of the torso, above the lap.
            w=smooth(.393,.455,z)*smooth(.03,.075,-y)
            weights={bone:w,"Torso":1-w}
        else:
            weights={bone:1.}
        # Quantize stone joint envelopes and batch identical weights.
        key=tuple((b,round(float(w)*32)) for b,w in weights.items() if round(float(w)*32)>0)
        buckets.setdefault(key,[]).append(i)
    for key,ids in buckets.items():
        total=sum(w for _,w in key)
        for b,w in key:
            group=o.vertex_groups.get("Scan_"+b) or o.vertex_groups.new(name="Scan_"+b)
            group.add(ids,w/total,"REPLACE")
    mesh.transform(rig.matrix_world.inverted() @ place)
    o.modifiers.new("Scan binding","ARMATURE").object=deform
    return o


def throne(bm,name):
    return piece(bm,q,name,chair,chair.matrix_world.inverted() @ place)

# In normalized scan coordinates +Y points toward the back carving.
lower,upper=cut(surface(q),(0,0,.526),(0,.035,1),slot)
lower,back=cut(lower,(0,.085,0),(0,1,-.015),slot)
throne(back,"ThroneBackScroll")
base,ribs=cut(lower,(0,0,.255),(0,0,1),slot)
base,seat=cut(base,(0,-.048,0),(0,1,0),slot)
throne(seat,"ThroneSeat")
# Side apron plates are the original rosette relief on the outside of the seat.
left,base=cut(base,(-.185,0,0),(1,0,0),slot)
base,right=cut(base,(.185,0,0),(1,0,0),slot)
throne(left,"ThroneApronL")
throne(right,"ThroneApronR")
left,right=cut(base,(0,0,0),(1,0,0),slot)
body(left,"LowerRobeR","Shin_R")
body(right,"LowerRobeL","Shin_L")
lap,mid=cut(ribs,(0,0,.373),(0,0,1),slot)
left,right=cut(lap,(0,0,0),(1,0,0),slot)
body(left,"LapR","Thigh_R")
body(right,"LapL","Thigh_L")
# Separate forearms and sleeves from the front surface; the mantle and crown
# stay rigid. The reconstructed cut surfaces belong to the articulated study.
mid,core=cut(mid,(0,-.027,0),(0,1,0),slot)
body(core,"LowerMantle","Torso")
left,right=cut(mid,(-.027,0,0),(1,0,0),slot)
body(left,"RightCuff","Fore_R")
fold,cuff=cut(right,(0,0,.445),(0,0,1),slot)
body(fold,"LowerMantleFront","Torso")
body(cuff,"CrossedSleeve","Fore_L")
shoulders,head=cut(upper,(0,0,.654),(0,.12,1),slot)
left,middle=cut(shoulders,(-.112,0,0),(1,0,0),slot)
middle,right=cut(middle,(.112,0,0),(1,0,0),slot)
body(left,"ShoulderR","Upper_R")
body(right,"ShoulderL","Upper_L")
body(middle,"Chest","Torso")
# Cheek-hand mask terminates below the eye and follows the raised hand in front view.
chin,crown=cut(head,(0,0,.81),(0,0,1),slot)
forward,chin=cut(chin,(0,-.058,0),(0,1,0),slot)
hand,face=cut(forward,(-.042,0,0),(1,0,0),slot)
veil,hand=cut(hand,(-.094,0,0),(1,0,0),slot)
body(veil,"SideVeil","Torso")
body(hand,"CheekHand","Fore_R")
body(face,"FaceFrontScan","Torso")
body(chin,"HeadAndVeil","Torso")
body(crown,"CrownAndBrow","Torso")
# Complete the hidden back and sides of the dress inside the chair recess.
# Photographic UVs on this new surface are projected from the existing robe.
from mathutils.bvhtree import BVHTree
from mathutils.geometry import barycentric_transform
q.data.calc_loop_triangles()
triangles=list(q.data.loop_triangles)
tree=BVHTree.FromPolygons([v.co for v in q.data.vertices],
                          [t.vertices[:] for t in triangles],all_triangles=True)
scan_uv=q.data.uv_layers.active.data


def fabric_uv(x,z):
    pos,_,index,_=tree.ray_cast(Vector((x,-.4,z)),Vector((0,1,0)))
    if index is None:
        pos,_,index,_=tree.find_nearest(Vector((x,-.11,z)))
    tri=triangles[index]
    source=[q.data.vertices[i].co for i in tri.vertices]
    target=[Vector((*scan_uv[i].uv,0)) for i in tri.loops]
    return barycentric_transform(pos,*source,*target).xy


cloth=bmesh.new()
uv=cloth.loops.layers.uv.new("Photographic fabric")
rows=[]
for j in range(33):
    z=.011+.63*j/32
    rx=.145+.024*math.sin(math.pi*j/32)
    depth=.090-.022*j/32
    row=[]
    for i in range(64):
        a=2*math.pi*i/64
        fluting=1+.029*math.cos(10*a+.5*j/32)
        row.append(cloth.verts.new((rx*math.cos(a)*fluting,
                                    -.013+depth*math.sin(a)*fluting,z)))
    rows.append(row)
for j in range(len(rows)-1):
    for i in range(64):
        nxt=(i+1)%64
        f=cloth.faces.new((rows[j][i],rows[j][nxt],rows[j+1][nxt],rows[j+1][i]))
        f.smooth=True
        for loop in f.loops:
            v=loop.vert.co
            loop[uv].uv=fabric_uv(v.x*.89,.03+.45*(v.z/.65))
for row in [list(reversed(rows[0])),rows[-1]]:
    f=cloth.faces.new(row)
    f.material_index=slot
body(cloth,"GownInnerFolds","Torso")

# Missing anatomy inside the fused scan. Construct joint-centred volumes,
# using the lab bind skeleton so hand tips and planted soles reach its markers.
# The intact comparison GLBs remain available for a separate surface review.
def anatomy(name,bone,a,b,rx,ry):
    delta=b-a
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=16)
    o=bpy.context.object
    o.name=name
    orient=delta.to_track_quat("Z","Y").to_matrix().to_4x4()
    mat=Matrix.Translation((a+b)/2) @ orient @ Matrix.Diagonal(Vector((rx*S,ry*S,delta.length*.57,1)))
    o.data.transform(mat)
    o.parent=rig
    o.data.materials.append(interior)
    for f in o.data.polygons: f.use_smooth=True
    g=o.vertex_groups.new(name=bone)
    g.add(list(range(len(o.data.vertices))),1,"REPLACE")
    o.modifiers.new("Rigid underlying stone","ARMATURE").object=rig

torso=rig.data.bones["Torso"]
anatomy("TorsoUnderMantle","Torso",torso.head_local-Vector((0,0,.075*S)),
        torso.tail_local+Vector((0,0,.29*S)),.195,.134)
for side in ("L","R"):
    for joint,w,d in [("Upper_",.089,.085),("Fore_",.066,.063),
                      ("Thigh_",.118,.118),("Shin_",.087,.091),("Sole_",.073,.034)]:
        b=rig.data.bones[joint+side]
        anatomy("Inner"+b.name,b.name,b.head_local,b.tail_local,w,d)
    wrist=rig.data.bones["Fore_"+side]
    axis=(wrist.tail_local-wrist.head_local).normalized()
    anatomy("GripHand"+side,wrist.name,wrist.tail_local-axis*.048*S,
            wrist.tail_local+axis*.042*S,.051,.044)
# An undivided copy supplies the visible seated sculpture at the two rest
# endpoints. It keeps the source UVs, face details and original hand-on-cheek.
q.name="QueenSeatedScan"
q.data.transform(chair.matrix_world.inverted() @ place)
q.parent=chair
q.hide_set(True)
for obj in scene.objects:
    if obj.type=="MESH" and obj!=q and obj.parent in (chair,rig,deform):
        obj["articulatedQueen"]=True

# Keep the mounted knight intact until the marker. Four oblique cuts create
# real fracture interiors while leaving mounted pose and surface UVs untouched.
k.data.transform(Matrix.Scale(1.06*S,4))
k.parent=knight
k.data.materials.append(interior)
cells=[surface(k)]
for z,n in [(.26,(.22,-.1,1)),(.56,(-.18,.31,1)),(.80,(.12,-.14,1)),(.46,(1,.18,.16))]:
    result=[]
    for bm in cells:
        p=Vector((0,0,z*S))
        norm=Vector(n)
        values=[norm.dot(v.co-p) for v in bm.verts]
        if min(values)<0<max(values):
            result.extend(cut(bm,p,n,len(k.data.materials)-1))
        else:
            result.append(bm)
    cells=result
records=[]
for i,bm in enumerate(cells):
    origin=sum((v.co for v in bm.verts),Vector())/len(bm.verts)
    o=piece(bm,k,f"StoneShard_{i:02}",parts,Matrix.Translation(-origin))
    o.location=origin
    o.hide_set(True)
    records.append(dict(node=o.name,translation=[origin.x,origin.z,-origin.y]))
base=Path(__file__).resolve().parents[2]
manifest=json.loads((base/"assets/lab/m1/manifest.json").read_text())
scene.name="Queen_Capture_Throne"
scene.frame_set(0)
scene.render.fps=30
bpy.ops.file.pack_all()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(output/"lewis.blend"),compress=True)
bpy.ops.wm.open_mainfile(filepath=str(output/"lewis.blend"))
for o in bpy.data.objects["KnightFragments"].children:
    o.hide_set(False)
bpy.data.objects["QueenSeatedScan"].hide_set(False)
bpy.ops.export_scene.gltf(filepath=str(output/"lewis.glb"),export_format="GLB",
    export_animation_mode="SCENE",export_frame_range=True,export_force_sampling=True,
    export_optimize_animation_size=False,export_anim_scene_split_object=False,export_extras=True)
manifest.update(assetId="lewis-scan-study",assetVersion="0.1.0",model="lewis.glb",
    status="rig-study",source="blender/scripts/m2_lewis.py",startPose="seated",endPose="seated",
    attribution="The British Museum, CC BY-NC-SA 4.0. Adapted for internal motion study.",
    sourceHashes=hashes,fragments=records,sha256=hashlib.sha256((output/"lewis.glb").read_bytes()).hexdigest())
(output/"manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")
