import bpy, os
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT,"assets","blender","mpfb_base_curve10.blend"))
body=bpy.data.objects["Mujer_Base_MPFB"]; me=body.data; scene=bpy.context.scene; cam=scene.camera
if "ProjUV" in me.uv_layers: me.uv_layers.remove(me.uv_layers["ProjUV"])
proj=me.uv_layers.new(name="ProjUV")
for l in me.loops:
    co=body.matrix_world @ me.vertices[l.vertex_index].co; p=world_to_camera_view(scene,cam,co); proj.data[l.index].uv=(p.x,p.y)
me.uv_layers["UVMap"].active_render=True
orig_path=os.path.join(os.environ["APPDATA"],"Blender Foundation","Blender","5.3","extensions",".user","user_default","mpfb","data","skins","young_caucasian_female","young_lightskinned_female_diffuse.png")
mat=bpy.data.materials.new("Test_Wide"); mat.use_nodes=True; nt=mat.node_tree; nt.nodes.clear(); out=nt.nodes.new("ShaderNodeOutputMaterial"); bs=nt.nodes.new("ShaderNodeBsdfPrincipled")
uv1=nt.nodes.new("ShaderNodeUVMap"); uv1.uv_map="UVMap"; oi=nt.nodes.new("ShaderNodeTexImage"); oi.image=bpy.data.images.load(orig_path); nt.links.new(uv1.outputs["UV"],oi.inputs["Vector"])
uv2=nt.nodes.new("ShaderNodeUVMap"); uv2.uv_map="ProjUV"; di=nt.nodes.new("ShaderNodeTexImage"); di.image=bpy.data.images.load(os.path.join(ROOT,"assets","textures","detalles_piel_ref04_torso_rgba.png")); nt.links.new(uv2.outputs["UV"],di.inputs["Vector"])
mix=nt.nodes.new("ShaderNodeMixRGB"); nt.links.new(di.outputs["Alpha"],mix.inputs[0]); nt.links.new(oi.outputs["Color"],mix.inputs[1]); nt.links.new(di.outputs["Color"],mix.inputs[2]); nt.links.new(mix.outputs[0],bs.inputs["Base Color"]); nt.links.new(bs.outputs["BSDF"],out.inputs["Surface"]); bs.inputs["Roughness"].default_value=.55
me.materials.clear(); me.materials.append(mat)
scene.cycles.samples=20; scene.cycles.device="CPU"; scene.cycles.use_denoising=True; scene.render.filepath=os.path.join(ROOT,"docs","media","3d","mpfb_piel_torso_test.png"); bpy.ops.render.render(write_still=True)

