# -*- coding: utf-8 -*-
"""Operador experimental de anchos T3 evaluados. blender -b muestra.blend -P este.py -- --out out.json"""
import bpy,sys,json,math,hashlib
from pathlib import Path
import numpy as np
argv=sys.argv[sys.argv.index("--")+1:]; out=Path(argv[argv.index("--out")+1]).resolve()
blend_out=Path(argv[argv.index("--blend-out")+1]).resolve() if "--blend-out" in argv else None
PART_NAMES={"upperarm":"upper_arm","lowerarm":"lower_arm","upperleg":"upper_leg","lowerleg":"lower_leg"}
arm=bpy.data.objects["Mujer_Base_MPFB.rig"]; ob=bpy.data.objects["Mujer_Base_MPFB"]; [setattr(m,"show_viewport",False) for m in ob.modifiers if m.type!="ARMATURE"]; dg=bpy.context.evaluated_depsgraph_get(); ev=ob.evaluated_get(dg); me=ev.to_mesh(); P=np.array([tuple(ev.matrix_world@v.co) for v in me.vertices],float); ev.to_mesh_clear()
def wt(prefix,side):
 idx=[g.index for g in ob.vertex_groups if prefix in g.name and g.name.upper().endswith("."+side)]
 out=[]
 for v in ob.data.vertices:
  if any(g.group in idx and g.weight>0.35 for g in v.groups): out.append(v.index)
 return out
def head(n): return np.array(tuple((arm.matrix_world@arm.data.bones[n].head_local)),float)
def measure(prefix,side,prox,dist):
 a=head(prox+"."+side); b=head(dist+"."+side); ids=wt(prefix,side)
 if len(ids)<8:return {"status":"FALTANTE_SIN_VERTICES","n":len(ids)}
 d=b-a; L=np.linalg.norm(d); u=d/max(L,1e-9); rel=P[ids]-a; t=rel@u/L; lo=float(np.percentile(t,35)); hi=float(np.percentile(t,65)); mask=(t>=lo)&(t<=hi); sel=rel[mask]; sel_ids=[int(ids[k]) for k in np.nonzero(mask)[0]];
 if len(sel)<8:return {"status":"FALTANTE_SECCION","n":len(sel)}
 sel=sel-(sel@u)[:,None]*u; cov=np.cov(sel[:,:2].T); w,V=np.linalg.eigh(cov); ax=V[:,-1]; ext=sel[:,:2]@ax; width=float(ext.max()-ext.min())
 return {"status":"PROXY_MALLA_EVALUADA_NO_EQUIVALENTE_BODY2","width_m":width,"n_vertices":int(len(sel)),"axis_xyz":[float(x) for x in u],"vertex_ids":sel_ids,"vertex_group":"med_"+PART_NAMES[prefix]+"_"+side}
def torso_sqrt_area():
 ids=[]
 for v in ob.data.vertices:
  wsum=0.0
  for g in v.groups:
   nm=ob.vertex_groups[g.group].name.lower()
   if any(k in nm for k in ["spine","pelvis","chest","breast"]): wsum+=g.weight
  if wsum>0.45: ids.append(v.index)
 if len(ids)<20:return None,len(ids),ids
 q=P[ids]; area=float((q[:,0].max()-q[:,0].min())*(q[:,2].max()-q[:,2].min())); return math.sqrt(max(area,1e-12)),len(ids),ids
anchor,nanc,torso_ids=torso_sqrt_area(); obs={}
co=np.empty(len(ob.data.vertices)*3,dtype='<f4'); ob.data.vertices.foreach_get("co",co); h=hashlib.sha256(np.ascontiguousarray(co).tobytes())
for poly in ob.data.polygons: h.update(np.asarray(poly.vertices,dtype='<i4').tobytes())
geometry_sha256=h.hexdigest()
for pref,side,prox,dist,key in [("upperarm","L","upperarm01","lowerarm01","upper_arm:left"),("upperarm","R","upperarm01","lowerarm01","upper_arm:right"),("lowerarm","L","lowerarm01","wrist","lower_arm:left"),("lowerarm","R","lowerarm01","wrist","lower_arm:right"),("upperleg","L","upperleg01","lowerleg01","upper_leg:left"),("upperleg","R","upperleg01","lowerleg01","upper_leg:right"),("lowerleg","L","lowerleg01","foot","lower_leg:left"),("lowerleg","R","lowerleg01","foot","lower_leg:right")]:
 r=measure(pref,side,prox,dist);
 if anchor and "width_m" in r: r["width_norm_sqrt_torso_area_m"]=r["width_m"]/anchor
 obs[key]=r
groups=[{"name":r["vertex_group"],"n_vertices":int(len(r["vertex_ids"]))} for r in obs.values() if "vertex_ids" in r]
groups.append({"name":"med_torso_anchor","n_vertices":int(len(torso_ids))})
result={"schema":"trazo.forward_T3.measure_operator_proxy/1","status":"PROXY_GEOMETRICO_NO_VALIDADO","blend":bpy.data.filepath,"geometry_fingerprint_sha256":geometry_sha256,"source_vertices":len(P),"anchor":{"sqrt_torso_area_m":anchor,"n_vertices":nanc,"vertex_ids":torso_ids,"vertex_group":"med_torso_anchor","definition":"bbox XZ de vértices con peso spine/pelvis/chest/breast;provisional"},"observations":obs,"groups":groups,"limits":["No equivale todavía a new_mid_width_norm_by_sqrt_torso_area de BODY2;requiere test de equivalencia.","Medición máxima Feret en sección central de vértices con peso al hueso;provisional.","No validado;no usar para construir J final hasta pasar controles."]}
if blend_out is not None:
 missing=[k for k,r in obs.items() if not r.get("vertex_ids") or anchor is None or not torso_ids]
 if missing: raise RuntimeError("No se guarda la copia: faltan secciones o ancla: "+", ".join(missing or ["torso_anchor"]))
 for r in obs.values():
  vg=ob.vertex_groups.get(r["vertex_group"]) or ob.vertex_groups.new(name=r["vertex_group"])
  vg.add(r["vertex_ids"],1.0,"REPLACE")
 vg=ob.vertex_groups.get("med_torso_anchor") or ob.vertex_groups.new(name="med_torso_anchor")
 vg.add(torso_ids,1.0,"REPLACE")
 result["blend_out"]=str(blend_out)
 blend_out.parent.mkdir(parents=True,exist_ok=True)
 bpy.ops.wm.save_as_mainfile(filepath=str(blend_out),copy=True)
 print("FORWARD_MEASURE_BLEND_OK",blend_out,"groups",len(groups))
out.parent.mkdir(parents=True,exist_ok=True)
out.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8"); print("FORWARD_MEASURE_PROXY_OK",out)
