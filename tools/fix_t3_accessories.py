import bpy,os,json,hashlib
from mathutils import Vector
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); BLEND=os.path.join(R,"assets/models/base_t3/trazo_base_t3_v01_rigged.blend"); GLB=os.path.join(R,"assets/models/base_t3/trazo_base_t3_v01.glb"); REP=os.path.join(R,"docs/references/t3_body_integrator.json")
bpy.ops.wm.open_mainfile(filepath=BLEND); bpy.ops.preferences.addon_enable(module="bl_ext.user_default.mpfb")
from bl_ext.user_default.mpfb.services.humanservice import HumanService
UD=os.path.join(os.environ["APPDATA"],"Blender Foundation","Blender","5.3","extensions",".user","user_default","mpfb","data")
body=bpy.data.objects.get("Mujer_Base_MPFB"); rig=bpy.data.objects.get("Mujer_Base_MPFB.rig")
removed=[]
for nm in ("Mujer_Base_MPFB.eyebrow001","Mujer_Base_MPFB.eyelashes01","Mujer_Base_MPFB.high-poly"):
 o=bpy.data.objects.get(nm)
 if o: removed.append(nm); bpy.data.objects.remove(o,do_unlink=True)
added={}
for rel,kind in (("eyes/high-poly/high-poly.mhclo","Eyes"),("eyelashes/eyelashes01/eyelashes01.mhclo","Eyelashes"),("eyebrows/eyebrow001/eyebrow001.mhclo","Eyebrows")):
 ob=HumanService.add_mhclo_asset(os.path.join(UD,*rel.split("/")),body,asset_type=kind,subdiv_levels=1); bpy.context.view_layer.update(); zs=[(ob.matrix_world@Vector(c)).z for c in ob.bound_box]; added[kind]={"name":ob.name,"z":[round(min(zs),3),round(max(zs),3)]}; print("FIX_ADD",kind,added[kind],flush=True)
bpy.context.view_layer.update(); bpy.ops.wm.save_as_mainfile(filepath=BLEND); print("FIX_SAVED",flush=True)
bpy.ops.object.select_all(action="DESELECT")
for o in bpy.data.objects:
 if o.type in ("MESH","ARMATURE") and (o in (body,rig) or o.parent in (body,rig)):
  o.select_set(True)
bpy.context.view_layer.objects.active=rig
bpy.ops.export_scene.gltf(filepath=GLB,export_format="GLB",use_selection=True,export_apply=False,export_morph=True,export_morph_normal=True,export_animations=False,export_skins=True,export_cameras=False,export_lights=False); print("FIX_EXPORT",os.path.getsize(GLB),flush=True)
# reimport
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=GLB); mm=[o for o in bpy.data.objects if o.type=="MESH"]; re={"meshes":len(mm),"arms":len([o for o in bpy.data.objects if o.type=="ARMATURE"]),"materials":len([m for m in bpy.data.materials if m.users>0]),"images":len([im for im in bpy.data.images if im.size[0]>0]),"shape_keys":sum(len(o.data.shape_keys.key_blocks) for o in mm if o.data.shape_keys),"mesh_names":[o.name for o in mm]}; print("FIX_REIMPORT",json.dumps(re),flush=True)
# actualizar reporte T3 (sin invalidar los 7 casos)
r=json.load(open(REP,encoding="utf-8")); h=hashlib.sha256(open(GLB,"rb").read()).hexdigest(); r["glb_size"]=os.path.getsize(GLB); r["glb_sha256"]=h; r["reimport"]=re; r["accessory_fix_verified"]={"removed":removed,"added":added,"cause":"Al añadir rig el cuerpo cambia de escala/posición y los accesorios hijos antiguos mantienen Z≈1.44 (cuello); reconstruidos tras rig quedan Z≈1.56–1.59."}; r["cases"]["C8_accessories_on_face_after_glb"]=all(1.5<=v["z"][0]<=1.65 for v in added.values()); r["success_percent"]=round(100*sum(1 for v in r["cases"].values() if v)/len(r["cases"]),1); open(REP,"w",encoding="utf-8").write(json.dumps(r,ensure_ascii=False,indent=2)); print("FIX_REPORT",r["success_percent"],flush=True)
