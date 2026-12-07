"""Build the Lewis cinematic lab from the licensed scans and sculpt master."""
import hashlib
import json
import math
import sys
from pathlib import Path

import bpy
import bmesh
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0,str(Path(__file__).resolve().parent))
from lewis_choreography import author, END, EVENTS, FPS
from lewis_fracture import voronoi_cells

queen_path, knight_path, sculpt_path, output = map(Path,sys.argv[sys.argv.index("--")+1:])
sculpt_path=sculpt_path.resolve()
output=output.resolve()
output.mkdir(parents=True,exist_ok=True)
scene=bpy.context.scene
scene.frame_start = 0
scene.frame_end = END
scene.render.fps = FPS
scene.name = "Queen_Capture_Throne"


def anchor(name, parent=None, location=(0,0,0)):
    obj = bpy.data.objects.new(name,None)
    obj.parent = parent
    obj.location = location
    scene.collection.objects.link(obj)
    return obj


field = anchor("Fixture",location=(.03,.03,0))
field.rotation_euler.z = math.pi/4
chair = anchor("ThroneRoot",field)
knight = anchor("KnightIntact",field)
parts = anchor("KnightFragments",field)
bpy.context.view_layer.update()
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
for obj in (k,):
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
sculpt_rig.location = (0,0,0)
throne.matrix_basis = Matrix.Identity(4)
grips = {side:anchor("Grip_"+side,chair,(sign*.135*height,.089*height,.533*height))
         for side,sign in (("L",-1),("R",1))}
author(scene,sculpt_rig,queen,chair,grips,height)
for name,frame in EVENTS.items():
    scene.timeline_markers.new(name,frame=frame)

k.data.transform(Matrix.Scale(1.06*S,4))
k.parent=knight
# The Knight's marked square is shared by its visible scan and all fracture cells.
victim_position = Vector((0,0,0))
knight.location = parts.location = victim_position
scene.frame_set(EVENTS["Impact"])
matrix = chair.matrix_world
# Pick an actual intersecting surface near the knight's upper body.
def world_surface(obj):
    return BVHTree.FromPolygons([obj.matrix_world @ v.co for v in obj.data.vertices],
                                [tuple(f.vertices) for f in obj.data.polygons])


contacts = world_surface(throne).overlap(world_surface(k))
if not contacts:
    raise ValueError("Throne misses the knight at Impact")
target = knight.matrix_world @ Vector((0,0,.048))
face = min({i for i,_ in contacts},
           key=lambda i:(matrix @ throne.data.polygons[i].center-target).length_squared)
anchor("ImpactSocket",chair,throne.data.polygons[face].center)
k.data.materials.append(interior)
records=[]
template=surface(k)
for i,cell in enumerate(voronoi_cells(template,22,len(k.data.materials)-1)):
    origin=sum((v.co for v in cell.verts),Vector())/len(cell.verts)
    volume=abs(cell.calc_volume())
    points=[v.co-origin for v in cell.verts]
    directions=[Vector((x,y,z)) for x in range(-2,3) for y in range(-2,3)
                for z in range(-2,3) if (x,y,z)!=(0,0,0)]
    hull={tuple(max(points,key=direction.dot)) for direction in directions}
    obj=piece(cell,k,f"StoneShard_{i:02}",parts,Matrix.Translation(-origin))
    obj.location=origin
    obj.hide_set(True)
    records.append(dict(node=obj.name,translation=[origin.x,origin.z,-origin.y],
                        collider=[c for x,y,z in sorted(hull) for c in (x,z,-y)],
                        mass=volume*2200))
template.free()
if not 15 <= len(records) <= 25:
    raise ValueError("Unexpected number of Voronoi cells")
manifest=dict(schemaVersion=1,sourceFps=FPS,squareMeters=S,frames=END,events=EVENTS)
scene.frame_set(0)
scene.render.fps=FPS
bpy.ops.file.pack_all()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(output/"lewis.blend"),compress=True)
bpy.ops.wm.open_mainfile(filepath=str(output/"lewis.blend"))
for o in bpy.data.objects["KnightFragments"].children:
    o.hide_set(False)

bpy.ops.export_scene.gltf(filepath=str(output/"lewis.glb"),export_format="GLB",
    export_animation_mode="SCENE",export_frame_range=True,export_force_sampling=True,
    export_optimize_animation_size=False,export_anim_scene_split_object=False,export_extras=True)
manifest.update(assetId="lewis-scan-study",assetVersion="0.3.0",model="lewis.glb",
    status="rig-study",source="blender/scripts/m2_lewis.py",startPose="seated",endPose="hold",
    attribution="The British Museum, CC BY-NC-SA 4.0. Adapted for internal motion study.",
    sculptHash=hashlib.sha256(sculpt_path.read_bytes()).hexdigest(),
    albedoHashes={im.name:hashlib.sha256(im.packed_file.data).hexdigest() for im in bpy.data.images if im.packed_file and "_Albedo" in im.name},
    sourceHashes=hashes,fragments=records,sha256=hashlib.sha256((output/"lewis.glb").read_bytes()).hexdigest())
(output/"manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")
