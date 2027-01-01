import bpy,numpy as np,json,sys,time
from pathlib import Path
out=Path(sys.argv[sys.argv.index("--")+1]); obj=max([o for o in bpy.data.objects if o.type=="MESH"],key=lambda o:len(o.data.vertices)); kb=obj.data.shape_keys.key_blocks
controls=["measure-bust-circ-incr","breast-point-decr","breast-volume-vert-down","breast-trans-down","breast-dist-decr"]
orig={k.name:float(k.value) for k in kb}
zs=np.round(np.arange(.98,1.4001,.002),4)
def contour():
 dg=bpy.context.evaluated_depsgraph_get(); dg.update(); eo=obj.evaluated_get(dg); me=eo.to_mesh(); n=len(me.vertices); a=np.empty(n*3,np.float32); me.vertices.foreach_get("co",a); eo.to_mesh_clear(); v=a.reshape(-1,3).astype(float); # obj local==world likely armature scale1
 xyz=np.empty((n,3),float); mw=np.asarray(eo.matrix_world); xyz=v@mw[:3,:3].T+mw[:3,3]
 # torso central x restriction excludes arms
 m=np.abs(xyz[:,0])<.24; vv=xyz[m]; out=[]
 for zc in zs:
  q=vv[np.abs(vv[:,2]-zc)<=.004]
  out.append(float(-q[:,1].min()) if len(q) else None)
 return out
samples=[]
def add(label,dose):
 t=time.time(); c=contour(); samples.append({"label":label,"dose":dose,"contour_anterior_yneg_m":c,"seconds":round(time.time()-t,3)}); print("SAMPLE",label,dose,"zmaxd",round(max((v for v in c if v is not None),default=0),5),flush=True)
print("DEFAULTS",json.dumps({k:orig[k] for k in controls}),flush=True); add("baseline",None)
for key in controls:
 for dose in [0.0,.25,.5,.75,1.0]:
  for k,b in kb.items(): b.value=orig[k]
  kb[key].value=dose; bpy.context.view_layer.update(); add(key,dose)
for k,b in kb.items(): b.value=orig[k]
out.write_text(json.dumps({"schema":"trazo.t3_perfil_lateral_raw/1","source_z_grid_m":zs.tolist(),"defaults":{k:orig[k] for k in controls},"samples":samples},ensure_ascii=False),encoding="utf-8"); print("WROTE",out)
