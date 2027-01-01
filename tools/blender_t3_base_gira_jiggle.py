#!/usr/bin/env python3
"""Renderiza una muestra experimental: base giratoria 360° + acción jiggle horneada.

No guarda el blend ni modifica el rig estático. Uso:
blender -b trazo_t3_jiggle_candidate.blend --python tools/blender_t3_base_gira_jiggle.py -- --out-dir <dir> --frames 36 --fps 12
"""
from __future__ import annotations
import argparse, hashlib, json, math, sys
from pathlib import Path
from datetime import datetime, timezone
import bpy
from mathutils import Vector
ROOT=Path(__file__).resolve().parent.parent

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def mat(name,color,metallic=0.0,rough=.45):
 m=bpy.data.materials.new(name); m.use_nodes=True; bs=m.node_tree.nodes.get("Principled BSDF"); bs.inputs["Base Color"].default_value=(*color,1); bs.inputs["Metallic"].default_value=metallic; bs.inputs["Roughness"].default_value=rough; return m

def main():
 raw=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []; ap=argparse.ArgumentParser(); ap.add_argument("--out-dir",required=True); ap.add_argument("--frames",type=int,default=36); ap.add_argument("--fps",type=int,default=12); ap.add_argument("--samples",type=int,default=4); ap.add_argument("--width",type=int,default=480); ap.add_argument("--height",type=int,default=640); a=ap.parse_args(raw)
 out=Path(a.out_dir); out=out if out.is_absolute() else ROOT/out; out.mkdir(parents=True,exist_ok=True)
 blend=Path(bpy.data.filepath).resolve(); before=sha(blend); scene=bpy.context.scene; arm=next((o for o in bpy.data.objects if o.type=="ARMATURE"),None); cam=bpy.data.objects.get("Camara")
 if arm is None or cam is None: raise SystemExit("RIG_O_CAMARA_AUSENTES")
 act=arm.animation_data.action if arm.animation_data else None
 if act is None or act.name not in ("Trazo_Jiggle_Ligero_Demo","Trazo_Jiggle_Periodico_Lateral"): raise SystemExit("ACCION_JIGGLE_INESPERADA")
 start,end=int(scene.frame_start),int(scene.frame_end)
 periodic=act.name=="Trazo_Jiggle_Periodico_Lateral"
 # Defensa en memoria: cejas, pestañas y ojos deben girar con la armadura.
 body=bpy.data.objects.get("Mujer_Base_MPFB"); acc_attached=[]
 for o in list(bpy.data.objects):
  if o.type!="MESH" or o is body: continue
  mw=o.matrix_world.copy(); amods=[m for m in o.modifiers if m.type=="ARMATURE"]
  if not amods:
   m=o.modifiers.new("Armature","ARMATURE"); m.object=arm; amods=[m]
  for m in amods: m.object=arm
  if o.parent is not arm:
   o.parent=arm; o.parent_type="OBJECT"; o.matrix_parent_inverse=arm.matrix_world.inverted(); o.matrix_world=mw
  acc_attached.append(o.name)
 # Plataforma y marcadores sólo en memoria. Giran con el mismo ángulo que el rig.
 bpy.ops.mesh.primitive_cylinder_add(vertices=96,radius=.58,depth=.06,location=(0,0,-.035)); base=bpy.context.object; base.name="Trazo_Base_Giratoria"; base.data.materials.append(mat("Trazo_Base_Pizarra",(.035,.055,.075),.35,.32))
 bpy.ops.mesh.primitive_torus_add(major_segments=96,minor_segments=12,major_radius=.545,minor_radius=.011,location=(0,0,-.004)); ring=bpy.context.object; ring.name="Trazo_Base_Aro_Dorado"; ring.data.materials.append(mat("Trazo_Oro_Aro",(.72,.46,.12),.75,.25))
 markers=[]; gold=mat("Trazo_Marcador_Oro",(.9,.58,.16),.65,.25); ivory=mat("Trazo_Marcador_Marfil",(.82,.78,.66),.2,.35)
 for i in range(12):
  th=2*math.pi*i/12; bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=8,radius=.027 if i%3==0 else .017,location=(.535*math.sin(th),-.535*math.cos(th),-.001)); ob=bpy.context.object; ob.name=f"Trazo_Marca_{i:02d}"; ob.data.materials.append(gold if i%2==0 else ivory); markers.append(ob)
 spin=[base,ring]+markers; originals={o.name:o.rotation_euler.z for o in spin}
 orig_arm_rot=arm.rotation_euler.z; orig_loc=cam.location.copy(); orig_rot=cam.rotation_euler.copy()
 scene.camera=cam; cam.location=Vector((0,-5.092,.779)); cam.rotation_euler=(Vector((0,0,.779))-cam.location).to_track_quat("-Z","Y").to_euler(); scene.render.engine="CYCLES"; scene.cycles.device="CPU"; scene.cycles.samples=a.samples; scene.cycles.use_denoising=True; scene.render.resolution_x=a.width; scene.render.resolution_y=a.height; scene.render.resolution_percentage=100; scene.render.image_settings.file_format="PNG"; scene.render.film_transparent=False
 frames=[]
 for i in range(a.frames):
  frac=i/a.frames; theta=2*math.pi*frac; af=int(round(start+i*((end+1-start) if periodic else (end-start))/a.frames)); scene.frame_set(af); arm.rotation_euler.z=orig_arm_rot+theta
  for o in spin: o.rotation_euler.z=originals[o.name]+theta
  bpy.context.view_layer.update(); p=out/f"frame_{i:03d}.png"; scene.render.filepath=str(p); bpy.ops.render.render(write_still=True); frames.append({"index":i,"file":p.name,"sha256":sha(p),"bytes":p.stat().st_size,"base_angle_deg":round(math.degrees(theta),3),"action_frame":af})
 if sha(blend)!=before: raise SystemExit("BLEND_CAMBIADO_EN_RENDER")
 periodic = act.name == "Trazo_Jiggle_Periodico_Lateral"
 manifest={"schema":"trazo.t3_base_gira_jiggle_preview/2","generated_at_utc":datetime.now(timezone.utc).isoformat(timespec="seconds"),"status":"PREVIEW_BASE_GIRATORIA_JIGGLE_LATERAL_PERIODICO_EXPERIMENTAL_NO_APROBADO" if periodic else "PREVIEW_EXPERIMENTAL_BASE_GIRATORIA_CON_JIGGLE_HORNEADO","source_blend":{"sha256":before,"unchanged":True},"action":{"name":act.name,"frame_start":start,"frame_end":end,"sample_mapping":"action_frame=round(start+i/frames*(end-start))","source_fps":int(scene.render.fps),"periodic":periodic,"drive_cycles":3 if periodic else None,"stimulus":"lateral X pura ±18mm a 1Hz; raíz Z fija=0; sin impulso/seguimiento de reposo" if periodic else "ensayo original lateral+vertical con impulso y decaimiento"},"animation":{"frames":a.frames,"playback_fps":a.fps,"duration_s":a.frames/a.fps,"rotation":"360 grados por ciclo; velocidad angular uniforme=120°/s; rig y plataforma giran alrededor de Z","loop":True,"seamless_periodic":periodic,"uniform_source_step_frames":2 if periodic else None,"width":a.width,"height":a.height,"samples":a.samples},"platform":{"temporary_in_memory_only":True,"name":"Trazo_Base_Giratoria","parts":len(spin),"description":"cilindro pizarra + aro y 12 marcadores metálicos; en el render se ve girar la base con el personaje"},"facial_accessories_attached":acc_attached,"frames":frames,"limits":["Vista previa experimental de cinemática secundaria horneada; no soft body físico, no validación anatómica ni estética.","Acción periódica lateral de 72 cuadros a24fps; los36 fotogramas a12fps toman exactamente un cuadro fuente de cada dos, tres ciclos completos. Raíz Z fija en0: sin balanceo vertical. La continuidad posición/velocidad es del modelo oscilatorio horneado, no una grabación física.","Plataforma sólo en memoria del render; no se agregó a la T3 fuente ni al blend guardado.","Es una secuencia PNG reproducida por la app; no es un visor 3D interactivo continuo."] if periodic else ["Vista previa experimental de cinemática secundaria horneada; no soft body físico, no validación anatómica ni estética.","La acción de jiggle de 84 cuadros se muestrea en la animación de 36 fotogramas y se acelera a 12 fps para un bucle de 3s.","Plataforma sólo en memoria del render; no se agregó a la T3 fuente ni al blend guardado.","Es una secuencia PNG reproducida por la app; no es un visor 3D interactivo continuo."]}
 mf=out/"SPIN_JIGGLE_MANIFEST.json"; mf.write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n",encoding="utf-8"); print("SPIN_JIGGLE_OK",json.dumps({"frames":len(frames),"manifest":str(mf),"manifest_sha256":sha(mf),"source":before,"first":frames[0]["sha256"],"last":frames[-1]["sha256"]},ensure_ascii=True))
if __name__=="__main__": main()
