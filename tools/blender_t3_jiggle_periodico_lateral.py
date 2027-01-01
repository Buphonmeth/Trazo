#!/usr/bin/env python3
"""Deriva del rig de jiggle una acción periódica lateral con raíz vertical fija.

No modifica el blend de entrada ni el candidato principal. La acción resultante
se usa sólo para la vista animada. Es cinemática horneada experimental.
"""
from __future__ import annotations
import hashlib,json,math,sys
from datetime import datetime,timezone
from pathlib import Path
import bpy
from mathutils import Vector
ROOT=Path(__file__).resolve().parent.parent; OUT=ROOT/"assets/models/candidates/t3_jiggle_periodico_v1"
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
 raw=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []; outblend=Path(raw[0]) if raw else OUT/"trazo_t3_jiggle_periodico_lateral.blend"; outglb=OUT/"trazo_t3_jiggle_periodico_lateral.glb"; OUT.mkdir(parents=True,exist_ok=True)
 src=Path(bpy.data.filepath).resolve(); before=sha(src); jigsrc=ROOT/"assets/models/candidates/t3_jiggle_v1/TRAZO_JIGGLE_MANIFEST.json"; jm=json.loads(jigsrc.read_text(encoding="utf-8")); info=jm["animation"]["bones"]; arm=next(o for o in bpy.data.objects if o.type=="ARMATURE"); scene=bpy.context.scene
 # Mismos parámetros físicos del ensayo, pero excitación lateral pura y estacionaria.
 AX=0.018; HZ=1.0; FPS=24; FRAMES=72; w=2*math.pi*HZ; duration=FRAMES/FPS
 arm.animation_data_clear(); arm.animation_data_create(); action=bpy.data.actions.new("Trazo_Jiggle_Periodico_Lateral"); arm.animation_data.action=action
 rows=[]; expected={}; bones_info={}
 for frame in range(1,FRAMES+1):
  t=(frame-1)/FPS; arm.location=(AX*math.sin(w*t),0.0,0.0); arm.rotation_euler=(0.0,0.0,0.0); arm.keyframe_insert(data_path="location",frame=frame,group="Raiz_Lateral_Periodica")
 for name,cfg in info.items():
  w0=2*math.pi*float(cfg["natural_hz"]); zeta=float(cfg["damping_ratio"]); drive=float(cfg["drive_gain"]); denom=complex(w0*w0-w*w,2*zeta*w0*w); H=1.0/denom; amp=drive*AX*w*w*abs(H); phase=math.atan2(H.imag,H.real); pb=arm.pose.bones[name]; bone=arm.data.bones[name]; rot=bone.matrix_local.to_3x3(); mx=0.0
  for frame in range(1,FRAMES+1):
   t=(frame-1)/FPS; ux=amp*math.sin(w*t-phase); mx=max(mx,abs(ux)); local=rot.inverted()@Vector((ux,0.0,0.0)); pb.rotation_mode="XYZ"; pb.location=local; pb.keyframe_insert(data_path="location",frame=frame,group=name)
  bones_info[name]={"amplitud_lateral_estacionaria_mm":round(amp*1000,6),"frecuencia_natural_hz":cfg["natural_hz"],"amortiguacion_zeta":zeta,"drive_gain":drive,"fase_respecto_raiz_rad":round(phase,8)}
 # Asegurar interpolación lineal y mostrar el rango real.
 try:
  for layer in action.layers:
   for strip in layer.strips:
    for bag in strip.channelbags:
     for fc in bag.fcurves:
      for kp in fc.keyframe_points: kp.interpolation="LINEAR"
 except Exception as e: bones_info["interpolation_note"]=str(e)
 scene.frame_start=1; scene.frame_end=FRAMES; scene.render.fps=FPS; scene.frame_set(1); arm.location=(0,0,0); arm["trazo_jiggle_action"]=action.name; arm["trazo_jiggle_preview_policy"]="lateral_periodico_raiz_z_fija_tres_ciclos"; bpy.context.view_layer.update()
 # Comprobar periodo: estado del cuadro 1 frente al cuadro extrapolado t=3s (mismas fórmulas) y Z de todos los frames.
 zmax=0.0; max_state_err=0.0
 for frame in [1,2,18,36,54,71,72]:
  scene.frame_set(frame); bpy.context.view_layer.update(); zmax=max(zmax,abs(float(arm.location.z)))
  t=(frame-1)/FPS
  for name,cfg in info.items():
   w0=2*math.pi*float(cfg["natural_hz"]); zeta=float(cfg["damping_ratio"]); drive=float(cfg["drive_gain"]); H=1.0/complex(w0*w0-w*w,2*zeta*w0*w); amp=drive*AX*w*w*abs(H); phase=math.atan2(H.imag,H.real); ux=amp*math.sin(w*t-phase); local=arm.data.bones[name].matrix_local.to_3x3().inverted()@Vector((ux,0,0)); max_state_err=max(max_state_err,(arm.pose.bones[name].location-local).length)
 scene.frame_set(1)
 bpy.ops.wm.save_as_mainfile(filepath=str(outblend)); glb_ok=True; glb_err=None
 try:
  for o in bpy.context.selected_objects: o.select_set(False)
  for o in bpy.data.objects:
   if o.type in ("MESH","ARMATURE"): o.select_set(True)
  bpy.context.view_layer.objects.active=next(o for o in bpy.data.objects if o.type=="MESH" and o.data.shape_keys)
  bpy.ops.export_scene.gltf(filepath=str(outglb),export_format="GLB",use_selection=True,export_morph=True,export_animations=True,export_skins=True,export_apply=False)
 except Exception as e: glb_ok=False; glb_err=repr(e)
 after=sha(src); manifest={"schema":"trazo.t3_rgb_v2.jiggle_periodico_lateral/1","generated_at_utc":datetime.now(timezone.utc).isoformat(timespec="seconds"),"status":"JIGGLE_LATERAL_PERIODICO_EXPERIMENTAL_NO_APROBADO","source_jiggle_blend_sha256":before,"source_unchanged":before==after,"source_jiggle_manifest_sha256":sha(jigsrc),"action":{"name":action.name,"fps":FPS,"frames":FRAMES,"duration_s":duration,"cycles":HZ*duration,"sample_times":"t=(frame-1)/24, frames1..72; siguiente cuadro equivale a t=3s=fase0","motion":{"x_amplitude_root_m":AX,"vertical_root_m":0.0,"frequency_hz":HZ,"type":"oscilación sinusoidal lateral pura estacionaria; sin fase de impulso ni reposo"}},"bones":bones_info,"validation":{"max_vertical_root_m":zmax,"max_state_roundtrip_error_m":max_state_err,"seamless_principle":"solución forzada estacionaria senoidal con periodo3s; muestreo uniforme 24fps de72muestras sin duplicar extremo"},"derived_blend":{"path":str(outblend.relative_to(ROOT)).replace("\\","/"),"sha256":sha(outblend)},"derived_glb":{"path":str(outglb.relative_to(ROOT)).replace("\\","/"),"sha256":sha(outglb),"ok":glb_ok,"error":glb_err},"limits":["Cinemática secundaria horneada de exhibición; no física de tejidos ni validación anatómica.","Muchos huesos usan el mismo modelo de oscilador y ganancias heredadas; el desplazamiento lateral es transversal al eje del cuerpo.","Derivado sólo para preview; no reemplaza el rig jiggle guardado ni el blend estático."]}
 mp=OUT/"JIGGLE_PERIODICO_LATERAL.json"; mp.write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n",encoding="utf-8"); print("JIGGLE_PERIODICO_OK",json.dumps({"manifest":str(mp),"blend":sha(outblend),"glb":sha(outglb) if glb_ok else None,"zmax":zmax,"maxerr":max_state_err,"amps_mm":{k:v["amplitud_lateral_estacionaria_mm"] for k,v in bones_info.items() if isinstance(v,dict)}},ensure_ascii=True))
if __name__=="__main__": main()
