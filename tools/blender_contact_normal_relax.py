"""Trazo — relajación de contacto por normales de superficie entre mamas L/R.
Uso: blender -b cp.blend -P tools/blender_contact_normal_relax.py -- out.blend reg.json [step_m] [max_iter]
Detecta triángulos L↔R no adyacentes que se intersectan y empuja cada triángulo hacia fuera
de su propio lado a lo largo de su normal de superficie (orientada al contacto), simétricamente.
"""
import bpy, sys, json
import numpy as np
from mathutils.bvhtree import BVHTree
argv=sys.argv[sys.argv.index('--')+1:]; outpath,regpath=argv[0],argv[1]; step=float(argv[2]) if len(argv)>2 else .0005; maxiter=int(argv[3]) if len(argv)>3 else 80
obj=bpy.data.objects['Mujer_Base_MPFB']; me=obj.data; me.calc_loop_triangles(); co=np.array([list(v.co) for v in me.vertices],float); tris=np.array([tuple(t.vertices) for t in me.loop_triangles],int); cen=co[tris].mean(axis=1); zone=(cen[:,2]>1.03)&(cen[:,2]<1.32)&(np.abs(cen[:,0])<.18); left=np.where(zone&(cen[:,0]>1e-5))[0].tolist(); right=np.where(zone&(cen[:,0]<-1e-5))[0].tolist()
def face_normal(t):
 a,b,c=co[tris[t]]; n=np.cross(b-a,c-a); l=np.linalg.norm(n); return n/l if l>1e-15 else np.zeros(3)
def pairs_at():
 vl=[tuple(map(float,p)) for p in co]
 BL=BVHTree.FromPolygons(vl,[tuple(int(i) for i in tris[j]) for j in left],all_triangles=True); BR=BVHTree.FromPolygons(vl,[tuple(int(i) for i in tris[j]) for j in right],all_triangles=True); raw=BL.overlap(BR); real=[]
 for a,b in raw:
  ia,ib=left[a],right[b]
  if set(map(int,tris[ia]))&set(map(int,tris[ib])): continue
  real.append((ia,ib))
 return raw,real
raw0,pairs0=pairs_at(); log=[]; reason='MAXITER'; moved=set()
for it in range(1,maxiter+1):
 raw,pairs=pairs_at(); log.append({'iter':it,'nonadjacent_pairs':len(pairs)})
 if not pairs: reason='ZERO_NONADJACENT_PAIRS'; break
 # desplazamiento acumulado por vértice (evita contar doble al compartir)
 disp={}
 for ia,ib in pairs:
  nl=face_normal(ia); nr=face_normal(ib)
  # asegurar normal hacia fuera del lado correspondiente (hacia la línea media)
  if nl[0]>0: nl=-nl
  if nr[0]<0: nr=-nr
  for vi in tris[ia]: disp[int(vi)]=disp.get(int(vi),np.zeros(3))+nl
  for vi in tris[ib]: disp[int(vi)]=disp.get(int(vi),np.zeros(3))+nr
 for vi,d in disp.items():
  norm=np.linalg.norm(d)
  if norm<1e-12: continue
  co[vi]=co[vi]+step*d/norm; moved.add(vi)
raw1,pairs1=pairs_at()
for i,p in enumerate(co): me.vertices[i].co=tuple(p)
me.update(); bpy.ops.wm.save_as_mainfile(filepath=str(__import__('pathlib').Path(outpath).resolve()))
reg={'schema':'trazo.contact_normal_relax/1','iterations':len(log),'reason':reason,'raw_pairs_initial':len(raw0),'nonadjacent_pairs_initial':len(pairs0),'raw_pairs_final':len(raw1),'nonadjacent_pairs_final':len(pairs1),'step_m':step,'moved_vertices':len(moved),'log':log,'note':'Empuje simétrico por normal de superficie orientada al contacto; no toca grupos protegidos(no hay en malla horneada). No valida R6.'}
__import__('pathlib').Path(regpath).write_text(json.dumps(reg,ensure_ascii=False,indent=2),encoding='utf-8'); print('CONTACT_NORMAL_OK',json.dumps({k:reg[k] for k in ['iterations','reason','raw_pairs_initial','nonadjacent_pairs_initial','raw_pairs_final','nonadjacent_pairs_final','step_m','moved_vertices']},ensure_ascii=False))
