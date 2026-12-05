"""Build the original M1 proxy, export evaluated animation and sample the saved scene."""
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

out = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
assets = out / "assets/lab/m1"
scenes = out / "blender/scenes"
assets.mkdir(parents=True, exist_ok=True)
scenes.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.fps = 30
scene.frame_start, scene.frame_end = 0, 120
S = 0.06
D = math.sqrt(2)


def empty(name, parent=None, position=(0, 0, 0)):
    obj = bpy.data.objects.new(name, None)
    obj.empty_display_size = .003
    scene.collection.objects.link(obj)
    obj.parent = parent
    obj.location = Vector(position) * S
    return obj


def material(name, rgb):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*rgb, 1)
    return mat


red = material("Crimson", (.34, .034, .055))
rose = material("CarvedRuby", (.53, .095, .10))
gold = material("AntiqueGold", (.65, .37, .12))
wood = material("ThroneWood", (.18, .041, .03))
ivory = material("Ivory", (.83, .68, .43))
field = empty("Fixture")
field.location = (.5*S, .5*S, 0)
field.rotation_euler.z = math.pi/4


def shape(name, pos, size, mat, parent, roundness=0):
    if roundness:
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10)
    else:
        bpy.ops.mesh.primitive_cube_add()
    obj = bpy.context.object
    obj.name = name
    obj.scale = Vector(size) * (S / 2)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.parent = parent
    obj.location = Vector(pos) * S
    obj.data.materials.append(mat)
    return obj


chair = empty("ThroneRoot", field)
shape("Seat", (0,0,.35), (.67,.49,.11), wood, chair)
shape("CarvedBack", (0,-.21,.57), (.65,.08,.54), red, chair)
shape("BackRim", (0,-.21,.84), (.67,.08,.06), gold, chair)
for side, sign in [("L",-1), ("R",1)]:
    x = .31 * sign
    shape("Rail_"+side, (x,0,.49), (.065,.48,.07), gold, chair)
    for y in [-.19,.19]:
        shape("Pillar_"+side, (x,y,.245), (.065,.065,.49), wood, chair)
    empty("Grip_"+side, chair, (x,.055,.535))
socket = empty("ImpactSocket", chair, (0,-.25,.87))

knight = empty("KnightIntact", field)
parts = empty("KnightFragments", field)
for name, pos, size, rounded in [
    ("Plinth",(0,0,.09),(.61,.42,.18),0), ("Horse",(0,0,.36),(.32,.50,.44),1),
    ("Neck",(0,.14,.59),(.21,.16,.37),0), ("Muzzle",(0,.22,.735),(.215,.28,.16),0),
    ("EarLeft",(-.073,.14,.86),(.043,.067,.16),1), ("EarRight",(.073,.14,.86),(.043,.067,.16),1),
    ("ForelegL",(-.105,.14,.24),(.075,.09,.20),0), ("ForelegR",(.105,.14,.24),(.075,.09,.20),0),
    ("HindlegL",(-.105,-.14,.24),(.09,.11,.20),0), ("HindlegR",(.105,-.14,.24),(.09,.11,.20),0),
    ("Rider",(0,-.14,.65),(.26,.22,.35),1), ("Helm",(0,-.15,.90),(.22,.22,.23),1),
    ("Shield",(.14,-.10,.63),(.055,.21,.30),1)]:
    intact = shape(name,pos,size,ivory,knight,rounded)
    piece = intact.copy()
    piece.name = "Fragment_"+name
    scene.collection.objects.link(piece)
    piece.parent = parts

arm = bpy.data.armatures.new("ProxySkeleton")
arm.display_type = "STICK"
rig = bpy.data.objects.new("QueenRig", arm)
scene.collection.objects.link(rig)
rig.parent = field
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")


def bone(name, head, tail, parent=None):
    b = arm.edit_bones.new(name)
    b.head, b.tail = Vector(head)*S, Vector(tail)*S
    if parent:
        b.parent = arm.edit_bones[parent]


bone("QueenRoot",(0,0,0),(0,0,.1))
bone("Torso",(0,0,.60),(0,0,1.02),"QueenRoot")
for side, sign in [("L",-1), ("R",1)]:
    x = .295*sign
    bone("Upper_"+side,(x,0,.96),(x,-.10,.60),"Torso")
    bone("Fore_"+side,(x,-.10,.60),(x,0,.23),"Upper_"+side)
    x = .15*sign
    bone("Thigh_"+side,(x,0,.60),(x,.42,.33),"Torso")
    bone("Shin_"+side,(x,.42,.33),(x,.05,.035),"Thigh_"+side)
    bone("Sole_"+side,(x,.05,.035),(x,.20,.035),"QueenRoot")
bpy.ops.object.mode_set(mode="OBJECT")

# Bake rigid vertex weights into a single skinned character mesh.
body = []
def skin(obj, joint):
    group = obj.vertex_groups.new(name=joint)
    group.add(list(range(len(obj.data.vertices))), 1, "REPLACE")
    body.append(obj)


for name,pos,size,mat,rounded in [
    ("Robe",(0,0,.77),(.49,.29,.43),red,1), ("Mantle",(0,0,.91),(.58,.28,.17),rose,1),
    ("Face",(0,0,1.10),(.27,.24,.28),rose,1), ("Crown",(0,0,1.235),(.30,.26,.075),gold,0)]:
    skin(shape(name,pos,size,mat,rig,rounded),"Torso")
for x in [-.10,0,.10]:
    skin(shape("Fleur",(x,0,1.29),(.055,.11,.095),gold,rig),"Torso")
for side in ["L","R"]:
    for joint,width in [("Upper_",.14),("Fore_",.115),("Thigh_",.19),("Shin_",.14)]:
        name = joint+side
        b = arm.bones[name]
        direction = b.tail_local - b.head_local
        obj = shape(name+"Mesh",(b.tail_local+b.head_local)/(2*S),
                    (width,width,direction.length/S+.04), rose if joint=="Fore_" else red,rig,1)
        obj.rotation_euler = direction.to_track_quat("Z","Y").to_euler()
        skin(obj,name)
    skin(shape("Slipper",(sign*.15,.11,.038),(.115,.205,.076),red,rig,1),"Sole_"+side)
    for joint,radius in [("Fore_",.123),("Shin_",.07)]:
        name = joint+side
        skin(shape("Tip",arm.bones[name].tail_local/S,(radius,)*3,rose,rig,1),name)

bpy.ops.object.select_all(action="DESELECT")
for obj in body:
    obj.select_set(True)
bpy.context.view_layer.objects.active = body[0]
bpy.ops.object.join()
mesh = bpy.context.object
mesh.name = "QueenSkin"
mod = mesh.modifiers.new("RigidWeights","ARMATURE")
mod.object = rig

# Author with independent hand and foot targets. Each hand copies its rail during grip.
def key(obj, prop, frame, value):
    setattr(obj, prop, value)
    obj.keyframe_insert(data_path=prop, frame=frame)


def target(name, joint):
    obj = empty(name,field)
    constraint = rig.pose.bones[joint].constraints.new("IK")
    constraint.target = obj
    constraint.chain_count = 2
    constraint.use_stretch = False
    return obj


# Frame, chair Y/Z/pitch, pelvis Y/Z. Local +Y points from e5 towards d6.
poses = [
    (0,D,0,0,D,.47),(8,D,0,0,D+.055,.49),(20,D,0,0,D+.31,.83),
    (32,D,0,0,D+.31,.82),(49,1.06,.28,.27,1.40,.84),
    (61,1.00,.35,-.08,1.33,.80),(70,0,.42,.90,1.12,.77),
    (79,.95,.33,1.00,1.05,.75),(95,.18,.15,.10,.55,.80),
    (102,0,0,0,.33,.81),(110,0,0,0,.24,.76),(120,0,0,0,0,.47)]
# The foremost corner of BackRim meets the actual flat Muzzle face.
theta = .90
hit_y = .36 - (-.25*math.cos(theta)-.87*math.sin(theta))
poses[6] = (70,hit_y,.735-(-.25*math.sin(theta)+.87*math.cos(theta)),theta,1.12,.77)
for f,y,z,angle,hip,height in poses:
    key(chair,"location",f,Vector((0,y,z))*S)
    key(chair,"rotation_euler",f,(angle,0,0))
    key(rig.pose.bones["QueenRoot"],"location",f,(0,0,-hip*S))
    key(rig.pose.bones["Torso"],"location",f,(0,(height-.60)*S,0))
for side,sign in [("L",-1),("R",1)]:
    hand = target("HandGoal_"+side,"Fore_"+side)
    for f,y,z in [(0,D+.21,.56),(20,D+.40,.73),(32,D+.055,.535),
                  (102,.055,.535),(110,.34,.71),(120,.21,.56)]:
        key(hand,"location",f,Vector((sign*.31,y,z))*S)
    lock = hand.constraints.new("COPY_LOCATION")
    lock.target = bpy.data.objects["Grip_"+side]
    for f,weight in [(0,0),(26,0),(32,1),(102,1),(110,0),(120,0)]:
        key(lock,"influence",f,weight)
    foot = target("FootGoal_"+side,"Shin_"+side)
    sole = rig.pose.bones["Sole_"+side].constraints.new("COPY_LOCATION")
    sole.target = foot
    # Alternating planted steps before and after impact.
    first, landing = (32,44) if sign<0 else (44,54)
    second, planted = (79,91) if sign<0 else (91,102)
    last, rest = (102,111) if sign<0 else (111,120)
    for f,y,h in [(0,D+.18,0),(first,D+.18,0),((first+landing)//2,D+.06,.08),
                  (landing,1.30,0),(second,1.30,0),
                  ((second+planted)//2,.89,.12),(planted,.48,0),
                  (last,.48,0),((last+rest)//2,.31,.06),(rest,.18,0),(120,.18,0)]:
        key(foot,"location",f,Vector((sign*.15,y,.035+h))*S)

for name,f in [("GripOn",32),("Lifted",49),("WindUp",61),("Impact",70),("ThronePlaced",102),("Complete",120)]:
    scene.timeline_markers.new(name,frame=f)
scene.frame_set(0)
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type == "VIEW_3D":
            space = area.spaces.active
            space.overlay.show_overlays = False
            space.shading.color_type = "MATERIAL"
            space.clip_start = .001
            space.region_3d.view_location = (0,.065,.033)
            space.region_3d.view_distance = .28
            space.region_3d.view_rotation = Vector((.20,-.09,.13)).to_track_quat("Z","Y")
# Hide the assembled duplicate geometry while inspecting the source mesh in Blender.
for part in parts.children:
    part.hide_set(True)
scene_path = scenes/"m1-proxy.blend"
bpy.ops.wm.save_as_mainfile(filepath=str(scene_path))
bpy.ops.wm.open_mainfile(filepath=str(scene_path))
scene = bpy.context.scene
rig = bpy.data.objects["QueenRig"]
# Compare bone endpoints with rendered GLB joints via explicit socket bones' tail offsets.
samples = []
for f in range(121):
    scene.frame_set(f)
    def point(v):
        return [v.x,v.z,-v.y]  # Blender to glTF
    row = {}
    for name in ["Grip_L","Grip_R","ImpactSocket","ThroneRoot"]:
        row[name] = point(bpy.data.objects[name].matrix_world.translation)
    for name in ["QueenRoot","Fore_L","Fore_R","Shin_L","Shin_R","Sole_L","Sole_R","Torso"]:
        b = rig.pose.bones[name]
        row[name] = point(rig.matrix_world @ (b.tail if name.startswith(("Fore","Shin")) else b.head))
    samples.append(row)
scene.frame_set(0)
for part in bpy.data.objects["KnightFragments"].children:
    part.hide_set(False)
bpy.ops.export_scene.gltf(filepath=str(assets/"proxy.glb"),export_format="GLB",
    export_animation_mode="SCENE",export_frame_range=True,export_force_sampling=True,
    export_optimize_animation_size=False,export_anim_scene_split_object=False,
    export_current_frame=False)
qa = out/"validation/m1"
qa.mkdir(parents=True,exist_ok=True)
(qa/"blender-samples.json").write_text(json.dumps(samples,separators=(",",":")))
manifest = dict(schemaVersion=1,assetId="queen-knight-proxy",assetVersion="0.1.0",
    model="proxy.glb",sourceFps=scene.render.fps,squareMeters=S,frames=scene.frame_end,
    events={m.name:m.frame for m in scene.timeline_markers},
    tailLengths={b.name:b.length for b in rig.data.bones if b.name.startswith(("Fore","Shin"))},
    source="blender/scripts/m1_proxy.py",credits=0)
(assets/"manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")
