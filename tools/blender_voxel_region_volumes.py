"""Trazo — volúmenes por región por voxelización de la malla 3D cerrada.
Uso: blender -b cp008.blend -P tools/blender_voxel_region_volumes.py -- out.json [step_m]
Cuenta vóxeles cuyo centro cae dentro (paridad de raycasts +X). Partición exhaustiva por z,
con busto izquierdo/derecho y brazos separados por coordenadas. Estimación discreta; no R6/R7.
"""
import bpy,sys,json,time
import numpy as np
from mathutils.bvhtree import BVHTree
argv=sys.argv[sys.argv.index('--')+1:]; out=argv[0]; step=float(argv[1]) if len(argv)>1 else .012
obj=bpy.data.objects['Mujer_Base_MPFB']; dg=bpy.context.evaluated_depsgraph_get(); oe=obj.evaluated_get(dg); me=oe.to_mesh(); M=obj.matrix_world
verts=[tuple(M@v.co) for v in me.vertices]; polys=[tuple(p.vertices) for p in me.polygons]; bvh=BVHTree.FromPolygons(verts,polys,all_triangles=False); co=np.array(verts); lo=co.min(axis=0); hi=co.max(axis=0)
xs=np.arange(lo[0]+step*.5,hi[0],step); ys=np.arange(lo[1]+step*.5,hi[1],step); zs=np.arange(lo[2]+step*.5,hi[2],step); dir=(1.0,0.0,0.0); cell=step**3; regions={}; inside=0
def region(x,y,z):
 if z<.09: return 'pies'
 if z<.48: return 'pantorrillas_tobillos'
 if z<.74: return 'muslos'
 if z<.90: return 'cadera_gluteos'
 if z<1.02: return 'abdomen_cintura'
 if z<1.32:
  if abs(x)<.18 and y<-.02: return 'busto_derecho_xneg' if x<0 else 'busto_izquierdo_xpos'
  if abs(x)>.18: return 'brazos_manos'
  return 'torso_superior_resto'
 if z<1.43:
  if abs(x)>.18: return 'brazos_manos'
  return 'cuello_hombros'
 return 'cabeza'
t=time.time()
for i,x in enumerate(xs):
 for y in ys:
  for z in zs:
   cur=(float(x),float(y),float(z)); n=0
   while True:
    loc,nrm,idx,d=bvh.ray_cast(cur,dir,20.0)
    if loc is None: break
    n+=1; cur=(float(loc.x)+1e-5,float(loc.y),float(loc.z))
   if n%2==1:
    inside+=1; r=region(float(x),float(y),float(z)); regions[r]=regions.get(r,0.0)+cell
vol=inside*cell; regs={k:{'volume_m3':v,'volume_L':v*1000.0,'share_percent':100*v/vol if vol else 0} for k,v in sorted(regions.items())}
reg={'schema':'trazo.voxel_region_volumes/1','source':'checkpoint_008','method':'paridad raycast +X por centro de vóxel; partición exhaustiva por z/x/y; volumen vóxel=step^3','step_m':step,'grid_shape':[len(xs),len(ys),len(zs)],'inside_voxels':inside,'voxelized_volume_m3':vol,'voxelized_volume_L':vol*1000.0,'regions':regs,'sum_regions_equals_total':abs(sum(v['volume_m3'] for v in regs.values())-vol)<1e-9,'elapsed_s':time.time()-t,'note':'Estimación discreta de volumen por región; NO es volumen anatómico exacto ni validación R6/R7. El busto incluye tejido torácico en la ROI z1.02–1.32|x|<.18,y<-.02.'}; __import__('pathlib').Path(out).write_text(json.dumps(reg,ensure_ascii=False,indent=2),encoding='utf-8'); print('VOXEL_REGIONS_OK',json.dumps(reg,ensure_ascii=False))
