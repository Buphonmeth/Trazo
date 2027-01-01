# -*- coding: utf-8 -*-
"""Genera un caso sintético T3 con pose local conocida, cámara conocida y verdad proyectada."""
import bpy,json,math
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
ROOT=Path(__file__).resolve().parent.parent; OUT=ROOT/"docs/references/motor_proporciones/t3_rgb_v2/synthetic_pose_truth_R1/case00"; OUT.mkdir(parents=True,exist_ok=True)
arm=bpy.data.objects["Mujer_Base_MPFB.rig"]; scene=bpy.context.scene
# Rotaciones locales declaradas (radianes). Se aplican a la pose real del rig,respetando su jerarquía.
rot={"upperarm01.L":(0.22,0.0,0.0),"lowerarm01.L":(-0.55,0.0,0.0),"upperarm01.R":(-0.18,0.0,0.0),"lowerarm01.R":(0.35,0.0,0.0),"upperleg01.L":(0.28,0.0,0.0),"lowerleg01.L":(-0.48,0.0,0.0),"upperleg01.R":(-0.20,0.0,0.0),"lowerleg01.R":(0.26,0.0,0.0),"spine02":(0.05,0.0,0.04),"spine03":(0.04,0.0,-0.03)}
for n,(rx,ry,rz) in rot.items():
    pb=arm.pose.bones[n]; pb.rotation_mode="XYZ"; pb.rotation_euler=(rx,ry,rz)
bpy.context.view_layer.update()
# cámara sintética conocida
camd=bpy.data.cameras.new("TRUTH_CAM"); cam=bpy.data.objects.new("TRUTH_CAM",camd); scene.collection.objects.link(cam); scene.camera=cam
W,H=512,768; camd.lens=55.0; camd.sensor_width=36.0; camd.sensor_fit="HORIZONTAL"; cam.location=(0.18,-3.6,0.25); target=Vector((0.0,0.0,0.05)); cam.rotation_euler=(target-Vector(cam.location)).to_track_quat("-Z","Y").to_euler(); bpy.context.view_layer.update()
names={5:"upperarm01.L",7:"lowerarm01.L",9:"wrist.L",11:"upperleg01.L",13:"lowerleg01.L",15:"foot.L",6:"upperarm01.R",8:"lowerarm01.R",10:"wrist.R",12:"upperleg01.R",14:"lowerleg01.R",16:"foot.R"}
px={}
for i,n in names.items():
    w=arm.matrix_world @ arm.pose.bones[n].head; q=world_to_camera_view(scene,cam,w); px[str(i)]={"world_xyz":[float(x) for x in w],"px":[float(q.x*W),float((1.0-q.y)*H)]}
scene.render.engine="CYCLES"; scene.cycles.device="CPU"; scene.cycles.samples=4; scene.cycles.use_denoising=False; scene.render.resolution_x=W; scene.render.resolution_y=H; scene.render.resolution_percentage=100; scene.render.image_settings.file_format="PNG"; scene.render.image_settings.color_mode="RGBA"; scene.render.film_transparent=True; scene.render.filepath=str(OUT/"truth_render.png"); bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/"truth_pose.blend"),copy=True)
truth={"schema":"trazo.synthetic_pose_truth/1","case":"case00","status":"VERDAD_SINTETICA_CONOCIDA_NO_ES_RECUPERACION","source":"assets/models/base_t3/trazo_base_t3_v01_rigged.blend","local_rotation_euler_rad":rot,"camera":{"location":[float(x) for x in cam.location],"rotation_euler":[float(x) for x in cam.rotation_euler],"lens_mm":camd.lens,"sensor_width_mm":camd.sensor_width,"resolution":[W,H],"intrinsics":{"fx":camd.lens/ camd.sensor_width*W,"fy":camd.lens/camd.sensor_width*W,"cx":W/2,"cy":H/2}},"joint_pixels":px,"render":"docs/references/motor_proporciones/t3_rgb_v2/synthetic_pose_truth_R1/case00/truth_render.png","blend":"docs/references/motor_proporciones/t3_rgb_v2/synthetic_pose_truth_R1/case00/truth_pose.blend","limits":["Verdad sintética de una pose controlada;todavía no demuestra que el estimador la recupere.","Rotaciones locales sobre huesos declarados;sin aplicar morphs de forma."]}
(OUT/"TRUTH.json").write_text(json.dumps(truth,ensure_ascii=False,indent=2),encoding="utf-8"); print("SYNTH_TRUTH_DONE",json.dumps({"joints":len(px),"size":[W,H],"camera_lens":camd.lens},ensure_ascii=True),flush=True)
