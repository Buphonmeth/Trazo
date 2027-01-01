"""Trazo — transferir delta SDF global solo a la región mamaria sobre topología original006.
Uso: blender -b cp006.blend -P tools/blender_transfer_sdf_delta_local.py -- cp007.blend out.blend reg.json keyname
Para cada vértice EVALUADO visible de006 busca el punto más cercano en la superficie SDF007 (BVH),
calcula delta=target-co, aplica ventana suave ROI mamaria y crea Knew=Basis+delta_local.
Fuera de ROI delta=0. Conserva shape keys originales/UV/topología. No R6/R7.
"""
import bpy,sys,json,numpy as np
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
from pathlib import Path
argv=sys.argv[sys.argv.index('--')+1:]; targetpath,outpath,regpath,keyname=argv[:4]; medial_sigma=float(argv[4]) if len(argv)>4 else 0.0; z_focus_sigma=float(argv[5]) if len(argv)>5 else 0.0; z_focus_center=float(argv[6]) if len(argv)>6 else 1.08; x_focus_center=float(argv[7]) if len(argv)>7 else 0.06; z_allow_center=float(argv[8]) if len(argv)>8 else 0.0
source_name=Path(bpy.data.filepath).stem; target_name=Path(targetpath).stem
obj=bpy.data.objects['Mujer_Base_MPFB']; dg=bpy.context.evaluated_depsgraph_get(); oe=obj.evaluated_get(dg); me=oe.to_mesh(); co=np.array([list(obj.matrix_world@v.co) for v in me.vertices],float); oe.to_mesh_clear()
with bpy.data.libraries.load(targetpath,link=False) as (df,dt): dt.objects=['Mujer_Base_MPFB']
tgt=dt.objects[0]; tv=[tuple(tgt.matrix_world@v.co) for v in tgt.data.vertices]; tp=[tuple(p.vertices) for p in tgt.data.polygons]; bvh=BVHTree.FromPolygons(tv,tp,all_triangles=False)
delta=np.zeros_like(co); dists=[]
for i,p in enumerate(co):
 loc,nrm,idx,dist=bvh.find_nearest(tuple(p)); dists.append(dist)
 if loc is not None: delta[i]=np.array(list(loc))-p
def smoothstep(t): t=np.clip(t,0,1); return t*t*(3-2*t)
def window(v,lo,hi,edge): return smoothstep((v-lo)/edge)*smoothstep((hi-v)/edge)
ax=np.abs(co[:,0]); w=window(ax,0.0,.21,.025)*window(co[:,2],0.97,1.27,.040)*window(co[:,1],-.32,-.025,.025)
if medial_sigma>0: w=w*np.exp(-0.5*((ax-x_focus_center)/medial_sigma)**2)
if medial_sigma>0: w=w*smoothstep((ax-0.012)/0.030)  # excluir línea media/esternón: cero en |x|<=12mm
if medial_sigma>0 and z_allow_center>0:
 gate=smoothstep((co[:,2]-z_allow_center)/0.020); w=w*(1-gate*(1-smoothstep((ax-0.012)/0.030)))
if z_focus_sigma>0: w=w*np.exp(-0.5*((co[:,2]-z_focus_center)/z_focus_sigma)**2)
growth_mode=(z_focus_sigma>0 and z_focus_center<1.11)
if growth_mode:
 upper_suppress=1-smoothstep((co[:,2]-1.10)/.050)
 gc=1-np.exp(-0.5*(co[:,0]/.012)**2)
 low_gate=1-smoothstep((co[:,2]-1.10)/.020)
 w=w*upper_suppress*(1-low_gate*(1-gc))
dl=delta*w[:,None]
# mapear vértices visibles a índices de la malla original con shape keys
mods=list(obj.modifiers); states=[m.show_viewport for m in mods]
for m in mods: m.show_viewport=False
bpy.context.view_layer.update(); dgfull=bpy.context.evaluated_depsgraph_get(); oef=obj.evaluated_get(dgfull); mef=oef.to_mesh(); full_co=np.array([list(obj.matrix_world@v.co) for v in mef.vertices],float); oef.to_mesh_clear()
for m,s in zip(mods,states): m.show_viewport=s
bpy.context.view_layer.update()
kd=KDTree(len(full_co))
for i,p in enumerate(full_co): kd.insert((float(p[0]),float(p[1]),float(p[2])),i)
kd.balance(); delta_full=np.zeros_like(full_co); maxmap=0
for i,p in enumerate(co):
 _,j,d=kd.find(tuple(p)); maxmap=max(maxmap,float(d)); delta_full[j]=dl[i]
fair_count=0; fair_iters=0
if growth_mode:
 adj=[[] for _ in range(len(full_co))]
 for e in obj.data.edges:
  a,b=e.vertices; adj[a].append(b); adj[b].append(a)
 band=(np.abs(full_co[:,0])<=.040)&(full_co[:,2]>=1.02)&(full_co[:,2]<=1.10)&(full_co[:,1]<-.02)
 fair_count=int(band.sum()); fair_iters=3
 for _ in range(fair_iters):
  nd=delta_full.copy()
  for i in np.where(band)[0]:
   ns=[j for j in adj[i] if band[j]]
   if ns: nd[i]=delta_full[i]+.12*(delta_full[ns].mean(axis=0)-delta_full[i])
  delta_full=nd
kb=obj.shape_key_add(name=keyname,from_mix=False); basis=obj.data.shape_keys.key_blocks[0]
for i in range(len(obj.data.vertices)):
 kb.data[i].co=tuple(np.array(list(basis.data[i].co),float)+delta_full[i])
kb.value=1.0; kb.slider_min=0; kb.slider_max=1.5; obj.active_shape_key_index=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(outpath).resolve()))
moved=np.linalg.norm(dl,axis=1)>1e-10
reg={'schema':'trazo.local_sdf_delta_shapekey/1','source':source_name,'sdf_target':target_name,'method':'BVH nearest-surface delta SDF→malla original; ventana ROI mamaria smoothstep; foco bilateral en |x|=.06; techo z1.27 excluye esternón alto; nueva shape key relativa a Basis','roi':{'abs_x_max_m':.21,'y_max_m':-.025,'z_min_m':1.03,'z_max_m':1.27,'smooth_edge_m':.025},'center_allowed_below_z_m':z_allow_center,'x_focus_center_abs_m':x_focus_center,'z_focus_sigma_m':z_focus_sigma,'z_focus_center_m':z_focus_center,'upper_suppression_applied':bool(growth_mode),'upper_suppression_zero_above_z_m':1.15 if growth_mode else None,'central_attenuation_applied':bool(growth_mode),'fairing_U_applied':bool(growth_mode),'fairing_roi_absx_max_m':.040,'fairing_z_range_m':[1.02,1.10],'fairing_iterations':fair_iters,'fairing_lambda':.12 if growth_mode else None,'fairing_vertices':fair_count,'medial_focus_sigma_m':medial_sigma,'midline_exclusion_zero_until_absx_m':.012,'midline_exclusion_ramp_to_absx_m':.042,'visible_vertices':len(co),'affected_vertices':int(moved.sum()),'outside_roi_delta_nonzero':int((np.linalg.norm(delta,axis=1)[w==0]>0).sum()),'max_visible_to_original_map_distance_m':maxmap,'local_max_delta_m':float(np.linalg.norm(dl,axis=1).max()),'local_mean_delta_m':float(np.linalg.norm(dl[moved],axis=1).mean()) if moved.any() else 0,'new_shape_key':keyname,'shape_keys':len(obj.data.shape_keys.key_blocks),'uv_layers':len(obj.data.uv_layers),'note':'Dilatación SDF transferida localmente a topología original; originales conservados; prototipo no validado.'}; Path(regpath).write_text(json.dumps(reg,ensure_ascii=False,indent=2),encoding='utf-8'); print('LOCAL_SDF_TRANSFER_OK',json.dumps(reg,ensure_ascii=False))
