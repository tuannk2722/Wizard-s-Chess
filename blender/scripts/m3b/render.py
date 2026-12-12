"""Orthographic evidence and disposable GLBs for the local viewer checks."""
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).parent))
from samples import K, LEG, Q, open_blend
from previews import camera_for, configure_render
from survey import triangles, write_json


def shot(out, label, center, direction, span, clip=False, neutral=False):
    scene = configure_render()
    scene.render.resolution_x = scene.render.resolution_y = 800
    scene.display.shading.color_type = 'SINGLE' if neutral else 'MATERIAL'
    scene.display.shading.single_color = (.68,.54,.35)
    scene.display.shading.show_shadows = False
    v = Vector(direction).normalized()
    rot = (-v).to_track_quat('-Z','Y').to_matrix().transposed()
    cam = camera_for(scene,rot,.08,np.array(center)/1000,span/1000,label)
    if clip:
        cam.data.clip_start = .2
    scene.camera = cam
    scene.render.filepath = str(out / "views" / (label+".png"))
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam,do_unlink=True)


def review(out):
    (out / "views").mkdir(exist_ok=True)
    counts = {}
    for name in (Q, K):
        for mode in ("before","after"):
            path = out / "rest" / (name+".blend") if mode=="before" else out / (name+"-sample.blend")
            objects = open_blend(path)
            if name == Q:
                shot(out,"sole-"+mode,(0,0,0),(0,0,-1),44,neutral=mode=="before")
                shot(out,"hem-"+mode,(8,-9,4),(.19,-1,-.18),22,neutral=True)
                shot(out,"side-"+mode,(0,0,26),(1,0,0),60,neutral=True)
            else:
                shot(out,"port-"+mode,(0,0,-1),(0,0,-1),11,neutral=mode=="before")
                shot(out,"lip-"+mode,(0,0,1),(.32,-.76,-1),13,neutral=mode=="before")
        if name == Q:
            shot(out,"side-cut",(8.8,0,26),(1,0,0),60,clip=True)
            shot(out,"hem-cut",(8.8,-6,6),(1,0,0),26,clip=True)
            bpy.data.objects[LEG].hide_render = True
            shot(out,"hollow",(6,0,0),(.14,-.18,-1),35)
            bpy.data.objects[LEG].hide_render = False
            bpy.data.objects[Q].hide_render = True
            shot(out,"shoe",(8,-9,6),(.83,-.67,.38),18)
            shot(out,"limb",(8,0,26),(1,-.32,.15),60)
            bpy.data.objects[Q].hide_render = False
        else:
            shot(out,"port-cut",(0,0,3),(0,-1,0),12,clip=True)
            shot(out,"port-side",(0,0,3),(1,0,0),12,clip=True)
        counts[name] = {o.name:len(triangles(o.data)) for o in objects}
        bpy.ops.export_scene.gltf(filepath=str(out / (name+".glb")), export_format="GLB",
                                  use_visible=True, export_cameras=False, export_animations=False,
                                  export_image_format="NONE", export_texcoords=False)
    write_json(out / "mesh-counts.json",counts)


if __name__ == "__main__":
    review(Path(sys.argv[-1]))
