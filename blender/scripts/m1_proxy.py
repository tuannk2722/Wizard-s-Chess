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
    empty("Grip_"+side, chair, (.17-sign*.14,-.21,.87))
# The unheld end sweeps into the knight. Both wrists stay on the top moulding.
empty("ImpactSocket", chair, (-.3425,-.19,0))
for child in chair.children:
    child.location -= Vector((0,-.21,.87))*S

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
bone("FaceCenter",(0,0,1.10),(0,.13,1.10),"Torso")
bone("FaceFront",(0,.13,1.10),(0,.14,1.10),"FaceCenter")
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
    ("Nose",(0,.113,1.105),(.075,.099,.09),rose,1), ("Face",(0,0,1.10),(.27,.24,.28),rose,1), ("Crown",(0,0,1.235),(.30,.26,.075),gold,0)]:
    skin(shape(name,pos,size,mat,rig,rounded),"Torso")
for x in [-.063,.063]:
    skin(shape("Eye",(x,.102,1.145),(.032,.024,.021),wood,rig,1),"Torso")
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


# Local +Y runs from e5 toward d6. The queen's face starts along -Y.
# Pose fields: frame, pelvis x/y, height, heading in degrees, torso inclination.
poses = [
    (0,0,D,.47,180,0),(8,0,1.27,.49,180,5),(13,-.06,.95,.79,180,2),(17,-.29,.78,.86,180,0),(20,-.50,.83,.88,187,0),(26,-.79,1.01,.92,243,4),
    (32,-.70,1.38,.90,295,12),(42,-.64,1.43,.88,303,7),
    (51,-.45,1.35,.83,291,5),(61,-.45,1.34,.80,323,9),
    (65,-.45,1.34,.79,286,9),(70,-.45,1.34,.78,228,8),
    (77,-.46,1.32,.79,180,6),(83,-.46,1.31,.80,178,5),
    (94,-.64,.68,.86,276,9),(99,-.66,.32,.89,283,10),(102,-.67,.13,.86,287,10),
    (106,-.76,-.34,.88,221,4),(110,-.47,-.52,.85,190,3),
    (114,-.12,-.45,.81,180,2),(117,-.02,-.20,.66,180,0),(120,0,0,.47,180,0)]
root = rig.pose.bones["QueenRoot"]
torso = rig.pose.bones["Torso"]
root.rotation_mode = torso.rotation_mode = "XYZ"
for f,x,y,height,yaw,lean in poses:
    key(root,"location",f,Vector((x,0,-y))*S)
    key(root,"rotation_euler",f,(0,math.radians(yaw),0))
    key(torso,"location",f,(0,(height-.60)*S,0))
    key(torso,"rotation_euler",f,(-math.radians(lean),0,0))

# Rotate the grip about a vertical pivot: the free end travels around the body,
# including between authored poses. Pitch tips the seat outward before the sweep.
pivot = empty("SweepPivot",field)
handle = empty("HandlePath",pivot)
path = [
    # frame, pivot x/y, grip radius, height, orbit angle, chair yaw, pitch
    (0,0,D,.21,.87,0,180,0),(8,0,1.27,.21,.87,0,180,0),
    (32,0,1.27,.21,.87,0,180,0),
    (37,-.32,1.35,.36,1.09,-65,180,-35),
    (42,-.47,1.55,.49,1.09,-54,140,-48),
    (51,-.45,1.35,.38,.99,-37,143,-76),
    (61,-.45,1.34,.39,.94,-7,173,-86),
    (65,-.45,1.34,.38,.86,-49,131,-89),
    (70,-.49177,1.34,.32,.755,-135,45,-90),
    (77,-.46,1.32,.37,.75,-187,-7,-86),
    (83,-.46,1.31,.37,.73,-190,-10,-83),
    (94,-.56,.70,.36,1.01,-70,122,-54),(97,-.23,.50,.32,1.13,-46,163,-28),
    (99,-.10,.30,.24,1.08,-32,176,-7),
    (102,0,0,.21,.87,0,180,0),(120,0,0,.21,.87,0,180,0)]
for f,x,y,radius,height,orbit,yaw,pitch in path:
    key(pivot,"location",f,Vector((x,y,height))*S)
    key(pivot,"rotation_euler",f,(0,0,math.radians(orbit)))
    key(handle,"location",f,Vector((0,radius,0))*S)
    key(chair,"rotation_euler",f,(math.radians(pitch),0,math.radians(yaw)))
chair.constraints.new("COPY_LOCATION").target = handle

def stance(frame, side, forward):
    scene.frame_set(frame)
    return root.matrix @ Vector((side*S,0,-forward*S))

# Place one foot at a time. Same position on both ends of each planted interval.
steps = {
    "L":[(7,16),(24,32),(39,48),(56,65),(72,79),(85,92),(99,105),(110,120)],
    "R":[(16,24),(32,39),(48,56),(65,72),(79,85),(92,99),(105,110)]}
for side,sign in [("L",-1),("R",1)]:
    hand = target("HandGoal_"+side,"Fore_"+side)
    for f,height in [(0,.56),(8,.58),(20,.72),(28,.79),(102,.86),(110,.70),(120,.56)]:
        if side == "R" and f in (0,8,120):
            scene.frame_set(f)
            pos = torso.matrix @ (Vector((.167,.49,-.055))*S)
        else:
            pos = stance(f,sign*.31,.31)
            pos.z = height*S
        key(hand,"location",f,pos)
    lock = hand.constraints.new("COPY_LOCATION")
    lock.target = bpy.data.objects["Grip_"+side]
    for f,weight in [(0,0),(20,0),(32,1),(102,1),(110,0),(120,0)]:
        key(lock,"influence",f,weight)
    foot = target("FootGoal_"+side,"Shin_"+side)
    rig.pose.bones["Sole_"+side].constraints.new("COPY_LOCATION").target = foot
    rig.pose.bones["Sole_"+side].constraints.new("COPY_ROTATION").target = foot
    pos = stance(0,sign*.15,.42)
    heading = root.rotation_euler.y
    pos.z = .035*S
    key(foot,"location",0,pos)
    key(foot,"rotation_euler",0,(0,0,heading))
    for i,(first,last) in enumerate(steps[side]):
        next_step = steps[side][i+1][0] if i+1 < len(steps[side]) else 120
        dest_frame = 120 if last >= 110 else (last+next_step)//2
        dest = stance(dest_frame,sign*.15,.42 if dest_frame == 120 else -.04)
        key(foot,"rotation_euler",first,(0,0,heading))
        heading = root.rotation_euler.y
        key(foot,"rotation_euler",last,(0,0,heading))
        # Round the chair at its open front before crossing the side posts.
        if last == 16:
            dest.y = min(dest.y,.77*S)
        if last==105:
            dest.x = -.78*S
            dest.y = -.40*S
        dest.z = .035*S
        key(foot,"location",first,pos)
        middle = (pos+dest)/2 + Vector((0,0,.085*S))
        if last == 110:
            middle.x, middle.y = -.54*S, -.40*S
        key(foot,"location",(first+last)//2,middle)
        key(foot,"location",last,dest)
        pos = dest
    key(foot,"location",120,pos)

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
    for name in ["QueenRoot","Fore_L","Fore_R","Shin_L","Shin_R","Sole_L","Sole_R","Torso","FaceCenter","FaceFront"]:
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
qa = out/"web-preview/tests/fixtures"
qa.mkdir(parents=True,exist_ok=True)
(qa/"blender-samples.json").write_text(json.dumps(samples,separators=(",",":")))
manifest = dict(schemaVersion=1,assetId="queen-knight-proxy",assetVersion="0.2.1",
    model="proxy.glb",sourceFps=scene.render.fps,squareMeters=S,frames=scene.frame_end,
    events={m.name:m.frame for m in scene.timeline_markers},
    tailLengths={b.name:b.length for b in rig.data.bones if b.name.startswith(("Fore","Shin"))},
    steps=steps,
    source="blender/scripts/m1_proxy.py",credits=0)
(assets/"manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")
