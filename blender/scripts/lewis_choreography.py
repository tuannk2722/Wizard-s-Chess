"""Author and bake the M2 choreography on the closed Lewis sculptures."""
import math

import bpy
from mathutils import Matrix, Vector

FPS = 30
END = 96
GRIP = 45
SWING = 63
HIT = 68
EVENTS = {"ApproachComplete":24, "GripOn":GRIP, "Lifted":53, "WindUp":SWING,
          "Impact":HIT, "FollowThrough":72, "Complete":END}


def ease(t):
    t = min(1, max(0, t))
    return t*t*t*(10 + t*(-15 + 6*t))


def beat(frame, start, end):
    return ease((frame-start)/(end-start))


def seated_drape(queen, height):
    """Fold over the front seat edge and keep the back inside its inner face."""
    queen.shape_key_add(name="Basis")
    shape = queen.shape_key_add(name="SeatedDrape")
    for v in shape.data:
        x,y,z = v.co/height
        skirt = 1-ease((z-.22)/.27)
        # Linear compression in depth maintains vertex order across the lap.
        # The back of the skirt rises onto the seat; the hem folds ahead of it.
        depth = y + .17
        on_seat = ease((depth-.045)/.13)
        v.co.x = height*x*(1-.27*skirt)
        v.co.y = height*(y*(1-.19*skirt)-.13*skirt-.016)
        # Raise the back before it reaches the front of the seat at y=-.1445 H.
        v.co.z = height*(z + skirt*on_seat*max(0,.278-z) -
                             .090*ease((z-.42)/.27))
    return shape


def aim(pose, start, end, reference):
    delta = (end-start).normalized()
    # Project the rest lateral axis onto the new bone plane to preserve roll.
    up = reference - delta*reference.dot(delta)
    if up.length < .001:
        up = delta.cross(Vector((0,0,1)))
    right = up.normalized()
    matrix = Matrix((right,delta,right.cross(delta))).transposed().to_4x4()
    matrix.translation = start
    pose.matrix = matrix


def grasp_arm(rig, side, point, weight, pole):
    upper, fore, hand = [rig.pose.bones[prefix+side] for prefix in ("UpperArm_","Forearm_","Hand_")]
    p = upper.head.copy()
    finger = rig.matrix_world.inverted() @ point
    finger = hand.tail.lerp(finger, weight)
    a,b,c = upper.length,fore.length,hand.length
    forward = (finger-p).normalized()
    # Keep a small hand curl; reach with the elbow rather than scaling bones.
    along = (forward + Vector((0,0,-.20))*weight).normalized()
    wrist = finger-c*along
    direction = wrist-p
    d = min(a+b-.00002,max(abs(a-b)+.00002,direction.length))
    line = direction.normalized()
    along_bone = (a*a-b*b+d*d)/(2*d)
    normal = pole-line*pole.dot(line)
    elbow = p + along_bone*line + math.sqrt(max(0,a*a-along_bone**2))*normal.normalized()
    wrist = p+line*d
    for bone,start,end in ((upper,p,elbow),(fore,elbow,wrist),(hand,wrist,wrist+c*along)):
        aim(bone,start,end,bone.bone.matrix_local.to_3x3().col[0])
        bpy.context.view_layer.update()


def author(scene, rig, queen, chair, grips, height):
    shape = seated_drape(queen,height)
    initial = Vector((0,.133,0))
    rest = Vector((0,.070,0))
    active_bones=[b for b in rig.pose.bones if b.name not in ("QueenRoot","SkirtBase","Pelvis")]
    for bone in active_bones:
        bone.rotation_mode="QUATERNION"
    last_rotations = {}
    for frame in range(END+1):
        scene.frame_set(frame)
        for bone in active_bones:
            bone.matrix_basis = Matrix.Identity(4)
        rise = beat(frame,29,40)
        slide = beat(frame,24,34)
        reach = beat(frame,34,GRIP)
        lift = beat(frame,GRIP,61)
        snap = beat(frame,SWING,72)
        recover = beat(frame,72,END)
        approach = initial.lerp(rest,beat(frame,0,24))
        approach.y += .0011*math.sin(frame*.75)*math.sin(math.pi*min(frame,24)/24)**2
        # Horizontal yaw about the queen with the free end pitching down after hit.
        angle = math.radians(24 - 139*snap - 18*recover)
        orbit = Vector((.056*math.cos(angle),.056*math.sin(angle),0))
        pivot = Vector((-.023,.068,0))
        lifted = pivot + orbit
        lifted.z = .033 + .003*snap - .011*recover
        yaw = math.radians(-62 - 140*snap - 15*recover)
        tilt = math.radians(47*reach + 8*lift + 19*snap - 24*recover)
        chair.location = approach.lerp(lifted,lift)
        chair.location.z += .012*reach*(1-lift)
        chair.rotation_euler = (tilt, math.radians(-5*lift + 14*recover),yaw*lift)

        shape.value = 1-rise
        shape.keyframe_insert(data_path="value",frame=frame)
        # Travel is confined to the front and one side of the seat while rising.
        travel = approach + Vector((-.016*reach,-.008 - .044*slide,0))
        travel.y -= .002*reach
        heading = math.pi*reach
        if reach:
            carried_heading = chair.rotation_euler.z + math.pi
            grasp_mid = Vector((0,.089*height,.533*height))
            grip_offset = chair.rotation_euler.to_matrix() @ grasp_mid
            carried = chair.location + grip_offset + Matrix.Rotation(carried_heading,3,"Z") @ Vector((0,.034-.0015*(1-lift)-.003*snap,0))
            carried.z = 0
            travel = travel.lerp(carried,reach)
            heading = carried_heading*reach
        if reach > 0:
            grip_z = chair.location.z + (chair.rotation_euler.to_matrix() @ Vector((0,.089*height,.533*height))).z
            bend = .45*max(0,grip_z-.056)*lift
            travel += Matrix.Rotation(heading,3,"Z") @ Vector((0,-bend,0))
        rig.location = travel
        rig.rotation_euler.z = heading
        rig.keyframe_insert(data_path="location",frame=frame)
        rig.keyframe_insert(data_path="rotation_euler",frame=frame)
        chair.keyframe_insert(data_path="location",frame=frame)
        chair.keyframe_insert(data_path="rotation_euler",frame=frame)
        # Counter-rotate the torso during loading; chest and eyes lag the swing.
        chest_sweep = beat(frame,SWING+2,75)
        head_sweep = beat(frame,SWING+3,76)
        # Shift the shoulder girdle toward the load while the skirt stays planted.
        chest = rig.pose.bones["Chest"]
        chest.location = chest.bone.matrix_local.to_3x3().inverted() @ Vector((0,-.004*lift,.003*lift))
        spine = rig.pose.bones["Spine"]
        spine.location = spine.bone.matrix_local.to_3x3().inverted() @ Vector((0,0,.003*rise+.004*lift))
        spine.rotation_quaternion = Matrix.Rotation(-.26*lift+.07*chest_sweep,3,"X").to_quaternion()
        rig.pose.bones["Chest"].rotation_quaternion = Matrix.Rotation(
            -.20*lift+.36*chest_sweep-.10*recover,3,"Y").to_quaternion()
        rig.pose.bones["Head"].rotation_quaternion = (
            Matrix.Rotation(.13*lift-.07*head_sweep,3,"X") @
            Matrix.Rotation(-.23*lift+.42*head_sweep,3,"Y")).to_quaternion()
        bpy.context.view_layer.update()
        if reach:
            for side,sign in (("L",1),("R",-1)):
                grasp_arm(rig,side,grips[side].matrix_world.translation,reach,
                          Vector((sign*.70,.12,-1)))
        for bone in active_bones:
            quat = bone.rotation_quaternion
            if frame and quat.dot(last_rotations[bone.name]) < 0:
                quat.negate()
            last_rotations[bone.name] = quat.copy()
            bone.keyframe_insert(data_path="rotation_quaternion",frame=frame)
            bone.keyframe_insert(data_path="location",frame=frame)
    for obj in (rig,chair,queen.data.shape_keys):
        for curve in obj.animation_data.action.fcurves:
            for key in curve.keyframe_points:
                key.interpolation="LINEAR"
    scene.frame_set(0)
