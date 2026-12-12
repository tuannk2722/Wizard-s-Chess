"""Load the tailored indexed buffers into the original Blender scene copies."""
from pathlib import Path
import sys

import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
from source import NAMES, PROP, open_blend, read_json, write_json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from render import shot
from prepare import marker


def material(name,rgb):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*rgb,1)
    mat.use_backface_culling = False
    return mat


def load_buffers(out,name,kind,mats,uvname):
    data = np.load(out/f"{name}-{kind}.npz")
    v,f = data["v"],data["f"]
    label = name+"."+kind
    mesh = bpy.data.meshes.new(label)
    mesh.vertices.add(len(v))
    mesh.vertices.foreach_set("co",(v*.001).ravel())
    mesh.loops.add(f.size)
    mesh.loops.foreach_set("vertex_index",f.ravel())
    mesh.polygons.add(len(f))
    mesh.polygons.foreach_set("loop_start",np.arange(0,f.size,3,dtype=np.int32))
    mesh.update(calc_edges=True)
    for mat in mats:
        mesh.materials.append(mat)
    mesh.polygons.foreach_set("material_index",data["group"])
    mesh.polygons.foreach_set("use_smooth",np.ones(len(f),bool))
    if data["uv"].size:
        layer = mesh.uv_layers.new(name=uvname,do_init=False)
        layer.uv.foreach_set("vector",data["uv"].ravel())
    ids = mesh.attributes.new("Original_triangle","INT","FACE")
    ids.data.foreach_set("value",data["src"])
    obj = bpy.data.objects.new(label,mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.vertex_groups.new(name="Waist").add(data["waist"].tolist(),1,'REPLACE')
    if kind=="fabric":
        obj.vertex_groups.new(name="Hem").add(data["edge"].tolist(),1,'REPLACE')
        obj["construction"]="Open cloth surface / two-sided / waist and hem boundaries"
    return obj


def configure(name,center,span):
    scene = bpy.context.scene
    scene.name = "M3B R2 - "+name
    scene["stage"]="M3B R2 / rest geometry, evaluation only"
    scene.display.shading.color_type = "MATERIAL"
    scene.render.filepath = "//review.png"
    for area in bpy.context.screen.areas:
        if area.type=="VIEW_3D":
            view = area.spaces.active
            view.clip_start=.00001
            view.shading.color_type="MATERIAL"
            view.overlay.show_overlays=False
            view.region_3d.view_location=Vector(center)*.001
            view.region_3d.view_distance=span*.0016
            view.region_3d.view_rotation=Vector((-.3,1,.73)).to_track_quat('-Z','Y')
            view.region_3d.view_perspective="ORTHO"


def save(out,name):
    bpy.context.preferences.filepaths.save_version=0
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=str(out/(name+".blend")),compress=True)


def dress(out,name):
    obj, = open_blend(out.parent/"m3b"/"rest"/(name+".blend"))
    mesh = obj.data
    material0 = mesh.materials[0] if mesh.materials else material("Outer | "+name,(.66,.53,.37))
    uvname = mesh.uv_layers.active.name if mesh.uv_layers else "UVMap"
    mats = [material0,material("Inner clothing",(.10,.29,.32)),
            material("Boots",(.35,.14,.064)),material("Returned hem",(.60,.46,.30))]
    body = load_buffers(out,name,"figure",mats,uvname)
    garment = load_buffers(out,name,"fabric",mats,uvname)
    bpy.data.objects.remove(obj,do_unlink=True)
    stance = read_json(out/(name+"-stance.json"))
    for idx,side in (("1","L"),("-1","R")):
        for part in ("ankle","knee"):
            marker("R2."+side+"."+part,stance[idx][part])
    h = float(np.load(out/(name+"-fabric.npz"))["v"][:,2].max())
    configure(name,(0,0,h*.42),h*1.22)
    save(out,name)
    shot(out,name+"-base",(0,1,0),(0,0,-1),47 if h>55 else 39)
    shot(out,name+"-dressed",(0,1,h*.49),(0,-1,0),h*1.13,neutral=True)
    garment.hide_render=True
    shot(out,name+"-front",(0,1,h*.49),(0,-1,0),h*1.13)
    shot(out,name+"-side",(0,1,h*.49),(1,0,0),h*1.13)
    garment.hide_render=False


if __name__=="__main__":
    out = Path(sys.argv[-1])
    (out/"views").mkdir(exist_ok=True)
    for name in NAMES:
        dress(out,name)
