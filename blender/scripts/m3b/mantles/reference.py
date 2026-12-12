from pathlib import Path
import sys,bpy
sys.path.insert(0,str(Path(__file__).parent))
from capture import pairs
from scene import shot
from previews import render_views
out=Path(sys.argv[-1])
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(out.parents[2].with_name(out.parents[2].name+' Assets')/'assets/king/king.glb'))
render_views([obj for obj in bpy.context.scene.objects if obj.type=='MESH'],out/'reference',['front','left'])
