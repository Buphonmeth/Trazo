# -*- coding: utf-8 -*-
"""Aplica una hipótesis de pose articulada a T3 usando direcciones3D del pointmap07 y renderiza.
Se ejecuta dentro de Blender: blender --background T3.blend --python este.py -- PREP.json OUTDIR
No guarda la fuente; el blend de trabajo va a build. NO aprobado.
"""
import bpy,json,sys,math
from pathlib import Path
from mathutils import Matrix,Vector
from bpy_extras.object_utils import world_to_camera_view
ROOT=Path(__file__).resolve().parent.parent
argv=sys.argv[sys.argv.index("--")+1:]; prep=json.loads(Path(argv[0]).read_text(encoding="utf-8")); OUT=Path(argv[1]); OUT.mkdir(parents=True,exist_ok=True)
arm=bpy.data.objects["Mujer_Base_MPFB.rig"]; scene=bpy.context.scene
s=prep["similarity3D"]["scale"]; R=Matrix(prep["similarity3D"]["R"]); t=Vector(prep["similarity3D"]["t"]); G=Matrix.Translation(t) @ (R.to_4x4() @ Matrix.Scale(s,4))
rest={int(k):Vector(v) for k,v in prep["rest_joint_xyz_t3"].items()}; tgt={int(k):Vector(v) for k,v in prep["target_pointmap_xyz_camera"].items()}
# inverse de G para expresar direcciones objetivo en coordenadas T3 de reposo
Ri=R.transposed(); Pinv={i:(Ri @ (tgt[i]-t))/s for i in tgt}
chains=[("upperarm01.L","lowerarm01.L",5,7,9),("upperarm01.R","lowerarm01.R",6,8,10),("upperleg01.L","lowerleg01.L",11,13,15),("upperleg01.R","lowerleg01.R",12,14,16)]
posed=[]
for upper,lower,a,b,c in chains:
    # rotar el hueso superior alrededor de su cabeza actual
    pbu=arm.pose.bones[upper]; bpy.context.view_layer.update(); headu=pbu.head.copy(); vrest=(rest[b]-rest[a]).normalized(); vdes=(Pinv[b]-Pinv[a]).normalized(); qu=vrest.rotation_difference(vdes); B=pbu.bone.matrix_local.to_3x3(); pbu.matrix=Matrix.Translation(headu) @ (qu.to_matrix() @ B).to_4x4(); bpy.context.view_layer.update()
    # hueso inferior: su cabeza ya se movió con el padre; orientar hacia el tobillo/muñeca objetivo
    pbl=arm.pose.bones[lower]; headl=pbl.head.copy(); vrestl=(rest[c]-rest[b]).normalized(); vdesl=(Pinv[c]-Pinv[b]).normalized(); ql=vrestl.rotation_difference(vdesl); Bl=pbl.bone.matrix_local.to_3x3(); pbl.matrix=Matrix.Translation(headl) @ (ql.to_matrix() @ Bl).to_4x4(); bpy.context.view_layer.update(); posed.append({"upper":upper,"lower":lower,"angle_upper_deg":math.degrees(qu.angle),"angle_lower_deg":math.degrees(ql.angle)})
# transformación global a la armadura; los meshes hijos la siguen
arm.matrix_world=G @ arm.matrix_world; bpy.context.view_layer.update()
# cámara pinhole equivalente a la cámara ajustada del pointmap
camdat=bpy.data.cameras.new("CP2ART_CAM"); cam=bpy.data.objects.new("CP2ART_CAM",camdat); scene.collection.objects.link(cam); scene.camera=cam; camdat.type="PERSP"; camdat.sensor_width=36.0; camdat.sensor_fit="HORIZONTAL"; H,W=prep["reference_shape_hw"] if "reference_shape_hw" in prep else [1920,1081]; camdat.lens=prep["camera"]["fx"]*36.0/W; cam.location=(0,0,0); cam.rotation_euler=(math.pi,0,0); camdat.shift_x=0.0; camdat.shift_y=0.0
target_px={int(k):Vector(v) for k,v in prep["target_px"].items()}
def uv_for(pt):
    q=world_to_camera_view(scene,cam,Vector(pt)); return Vector((q.x*W,(1-q.y)*H))
# calibrar shift con el punto3D objetivo5 proyectado a cámara (el hueso ya está cerca); usar target pointmap directo
cal=Vector(prep["target_pointmap_xyz_camera"]["5"]); des=target_px[5]; 
for axis in ["shift_x","shift_y"]:
    # derivada numérica respecto al shift
    setattr(camdat,axis,0.0); bpy.context.view_layer.update(); p0=uv_for(cal); e0=des-p0; setattr(camdat,axis,0.01); bpy.context.view_layer.update(); p1=uv_for(cal); de=(p1-p0)/0.01; val=float(e0[0 if axis=="shift_x" else 1]/de[0 if axis=="shift_x" else 1]); setattr(camdat,axis,val); bpy.context.view_layer.update()
# predicciones de joints desde los heads de hueso posados y transformados
names={5:"upperarm01.L",7:"lowerarm01.L",9:"wrist.L",11:"upperleg01.L",13:"lowerleg01.L",15:"foot.L",6:"upperarm01.R",8:"lowerarm01.R",10:"wrist.R",12:"upperleg01.R",14:"lowerleg01.R",16:"foot.R"}
pred={}
for idx,n in names.items():
    pb=arm.pose.bones[n]; w=arm.matrix_world @ pb.head; q=world_to_camera_view(scene,cam,w); pred[str(idx)]={"world_xyz_after_G":[float(x) for x in w],"px":[float(q.x*W),float((1-q.y)*H)]}
# render rápido CPU con fondo transparente
scene.render.engine="CYCLES"; scene.cycles.device="CPU"; scene.cycles.samples=4; scene.cycles.use_denoising=False; scene.render.resolution_x=W; scene.render.resolution_y=H; scene.render.resolution_percentage=100; scene.render.image_settings.file_format="PNG"; scene.render.image_settings.color_mode="RGBA"; scene.render.film_transparent=True; scene.render.filepath=str(OUT/"cp2_articulado07_render.png"); bpy.ops.render.render(write_still=True)
# guardar blend de trabajo sólo en build
work=ROOT/"build/t3_cp2_articulado07_work.blend"; bpy.ops.wm.save_as_mainfile(filepath=str(work),copy=True)
out={"schema":"trazo.cp2.articulated_pose_work/1","status":"POSE_DE_TRABAJO_NO_APROBADA","similarity3D_G":{"scale":s,"R":prep["similarity3D"]["R"],"t":list(t)},"bones_rotated":posed,"camera":{"fx":prep["camera"]["fx"],"fy":prep["camera"]["fy"],"cx":prep["camera"]["cx"],"cy":prep["camera"]["cy"],"shift_x":camdat.shift_x,"shift_y":camdat.shift_y},"predicted_pixels":pred,"render":"docs/references/motor_proporciones/t3_rgb_v2/cp2_posefit07_articulado_R1/cp2_articulado07_render.png","work_blend":"build/t3_cp2_articulado07_work.blend","limits":["Pose hipótesis de trabajo;no aprobación CP2 ni morphs.","Sólo se rotaron brazos/piernas y se aplicó similitud global;no se ajustó columna/forma."]}
(OUT/"CP2_BLENDER_POSE.json").write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding="utf-8"); print("CP2ART_BLENDER_DONE",json.dumps({"rotated":len(posed),"shift":[camdat.shift_x,camdat.shift_y]},ensure_ascii=True),flush=True)
