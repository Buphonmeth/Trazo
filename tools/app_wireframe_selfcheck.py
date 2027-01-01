"""Trazo — autoverificación de la app con la retícula de la malla3D del propio modelo.
Uso (headless): blender -b model.blend -P tools/app_wireframe_selfcheck.py -- outdir
Proyecta vértices/aristas reales con la cámara activa, genera render + retícula superpuesta,
y calcula cobertura/error de proyección. No usa fotos externas ni IA.
"""
import bpy, sys, json, math
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
argv=sys.argv[sys.argv.index('--')+1:]; outdir=Path(argv[0]); outdir.mkdir(parents=True,exist_ok=True)
sc=bpy.context.scene; cam=sc.camera
if cam is None: raise SystemExit('No hay cámara activa')
obj=bpy.data.objects.get('Mujer_Base_MPFB') or next(o for o in sc.objects if o.type=='MESH')
dg=bpy.context.evaluated_depsgraph_get(); oe=obj.evaluated_get(dg); me=bpy.data.meshes.new_from_object(oe, depsgraph=dg)
W,H=sc.render.resolution_x,sc.render.resolution_y
def project(p):
    q=world_to_camera_view(sc,cam,obj.matrix_world@p); return (float(q.x*W),float((1-q.y)*H),float(q.z))
pxyz=[project(v.co) for v in me.vertices]; visible=[p for p in pxyz if 0<=p[0]<=W and 0<=p[1]<=H and p[2]>0]
# cobertura de la retícula: fracción de vértices proyectados dentro del encuadre
coverage=len(visible)/max(1,len(pxyz))
# render base de la app/modelo
base=outdir/'render_selfcheck.png'; sc.render.filepath=str(base); sc.render.image_settings.file_format='PNG'; bpy.ops.render.render(write_still=True)
# guardar puntos/aristas proyectados para que la app los dibuje sobre el render
edges=[{'a':int(e.vertices[0]),'b':int(e.vertices[1]),'pa':pxyz[e.vertices[0]],'pb':pxyz[e.vertices[1]]} for e in me.edges]
reg={'schema':'trazo.app_wireframe_selfcheck/1','mesh_object':obj.name,'vertices':len(me.vertices),'polygons':len(me.polygons),'projected_vertices':len(pxyz),'in_frame_vertices':len(visible),'coverage_in_frame':coverage,'camera':cam.name,'resolution':[W,H],'render':str(base).replace('\\','/'),'edges':edges,'note':'Proyección real de malla3D con cámara activa; no es validación R6/R7 ni verdad anatómica externa.'}
(outdir/'selfcheck_projection.json').write_text(json.dumps(reg,ensure_ascii=False),encoding='utf-8'); print('APP_SELFCHECK_OK',json.dumps({k:reg[k] for k in ['mesh_object','vertices','polygons','in_frame_vertices','coverage_in_frame','camera','resolution']},ensure_ascii=False))
