"""Build a local noncommercial study from the two original British Museum scans.

Open the approved M1 .blend as the starting scene. Paths after -- are the queen
GLB, knight GLB, sculpt master .blend and output directory. All transforms below are in scene metres.
"""
import hashlib
import json
import math
import sys
from pathlib import Path

import bpy
import bmesh
from mathutils import Matrix, Vector

queen_path, knight_path, sculpt_path, output = map(Path,sys.argv[sys.argv.index("--")+1:])
sculpt_path=sculpt_path.resolve()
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
# Bring in the two closed sculptures from the Blender authoring stage.
bpy.data.objects.remove(q, do_unlink=True)
with bpy.data.libraries.load(str(sculpt_path)) as (available, selected):
    selected.objects = ["QueenUnified", "QueenRig", "ThroneUnified"]
queen, sculpt_rig, throne = selected.objects
for obj in selected.objects:
    scene.collection.objects.link(obj)
sculpt_rig.name = "LewisArmature"
queen.parent = sculpt_rig
sculpt_rig.parent = field
throne.parent = chair
throne.matrix_parent_inverse = Matrix.Identity(4)
throne.matrix_basis = chair.matrix_world.inverted() @ place @ Matrix.Scale(1 / height, 4)

# One skin folds into the seated silhouette. The front of the skirt drapes to
# the board; the rear rises onto the seat. Blend this corrective during rising.
queen.shape_key_add(name="Basis")
seat_pose = queen.shape_key_add(name="SeatedDrape")
def ramp(a, b, x):
    t = max(0, min(1, (x-a)/(b-a)))
    return t*t*(3-2*t)
for vert in seat_pose.data:
    x, y, z = vert.co / height
    low = 1-ramp(.12,.50,z)
    back = ramp(-.14,.07,y)
    vert.co.y -= height * (.18*low + .055*(1-ramp(.27,.56,z)))
    vert.co.z += height * (.25*back*low - .055*ramp(.20,.57,z))
for frame, value in [(0,1),(7,1),(20,0),(102,0),(115,.75),(120,1)]:
    seat_pose.value = value
    seat_pose.keyframe_insert(data_path="value", frame=frame)

# Follow the approved planar path. IK targets track the M1 wrists through the
# lift and swing. A neutral pose releases both arms as the queen settles.
arm_targets = {}
for side in ("L","R"):
    target = bpy.data.objects.new("LewisWristTarget_"+side, None)
    scene.collection.objects.link(target)
    target.parent = field
    arm_targets[side] = target
    hand = sculpt_rig.pose.bones["Hand_"+side]
    ik = hand.constraints.new("IK")
    ik.target = target
    ik.chain_count = 3
    ik.use_stretch = False
    for frame, influence in [(0,0),(10,.12),(32,1),(102,1),(120,0)]:
        ik.influence = influence
        ik.keyframe_insert(data_path="influence", frame=frame)
root = rig.pose.bones["QueenRoot"]
to_field = field.matrix_world.inverted() @ rig.matrix_world
for frame in range(121):
    scene.frame_set(frame)
    grasp = ramp(12,32,frame)*(1-ramp(102,117,frame))
    wrists = {}
    for side, target in arm_targets.items():
        wrists[side] = to_field @ rig.pose.bones["Fore_"+side].tail
        socket = field.matrix_world.inverted() @ bpy.data.objects["Grip_"+side].matrix_world.translation
        wrists[side] = wrists[side].lerp(socket,grasp)
        target.location = wrists[side]
        target.keyframe_insert(data_path="location", frame=frame)
    travel = to_field @ root.head
    travel.z = 0
    heading = root.rotation_euler.y - math.pi
    # Keep the shoulders within reach of the grip through the tilted sweep.
    middle = (wrists["L"] + wrists["R"]) * .5
    advance = Vector((middle.x-travel.x,middle.y-travel.y,0))
    if advance.length > .021:
        travel += advance.normalized() * (advance.length-.021) * grasp
    turn = Matrix.Rotation(heading, 3, "Z")
    for _ in range(4):
        for side in ("L","R"):
            arm = sculpt_rig.data.bones["UpperArm_"+side]
            shoulder = travel + turn @ arm.head_local
            reach = sum(sculpt_rig.data.bones[prefix+side].length for prefix in ("UpperArm_","Forearm_","Hand_")) - .001
            delta = wrists[side] - shoulder
            planar = Vector((delta.x,delta.y,0))
            limit = math.sqrt(max(0,reach**2 - delta.z**2))
            if planar.length > limit:
                travel += planar.normalized()*(planar.length-limit)*grasp
    sculpt_rig.location = travel
    sculpt_rig.rotation_euler.z = heading
    sculpt_rig.keyframe_insert(data_path="location",frame=frame)
    sculpt_rig.keyframe_insert(data_path="rotation_euler",frame=frame)
    chest = sculpt_rig.pose.bones["Chest"]
    chest.rotation_mode = "XYZ"
    chest.rotation_euler.x = rig.pose.bones["Torso"].rotation_euler.x*.65
    chest.keyframe_insert(data_path="rotation_euler",frame=frame)
scene.frame_set(0)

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

bpy.ops.export_scene.gltf(filepath=str(output/"lewis.glb"),export_format="GLB",
    export_animation_mode="SCENE",export_frame_range=True,export_force_sampling=True,
    export_optimize_animation_size=False,export_anim_scene_split_object=False,export_extras=True)
manifest.update(assetId="lewis-scan-study",assetVersion="0.2.0",model="lewis.glb",
    status="rig-study",source="blender/scripts/m2_lewis.py",startPose="seated",endPose="seated",
    attribution="The British Museum, CC BY-NC-SA 4.0. Adapted for internal motion study.",
    sculptHash=hashlib.sha256(sculpt_path.read_bytes()).hexdigest(),
    albedoHashes={im.name:hashlib.sha256(im.packed_file.data).hexdigest() for im in bpy.data.images if im.packed_file and "_Albedo" in im.name},
    sourceHashes=hashes,fragments=records,sha256=hashlib.sha256((output/"lewis.glb").read_bytes()).hexdigest())
(output/"manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")
