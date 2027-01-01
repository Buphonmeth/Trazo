"""Trazo — aplica dosis interpolada del delta de vértices entre dos checkpoints.
Uso: blender -b base.blend -P tools/blender_blend_sculpt_delta_dose.py -- target.blend dose out.blend registry.json
Solo modifica vértices del grupo SCULPT_EDITABLE_BREAST y excluye PROTECT_AREOLA/REST.
No modifica los archivos de entrada. Es una prueba geométrica; no aprueba R6.
"""
import bpy, sys, json, hashlib, numpy as np
from pathlib import Path
argv = sys.argv[sys.argv.index('--') + 1:]
target, dose, outpath, registry = argv[0], float(argv[1]), argv[2], argv[3]
obj = bpy.data.objects['Mujer_Base_MPFB']
with bpy.data.libraries.load(target, link=False) as (df, dt):
    dt.objects = ['Mujer_Base_MPFB']
tgt = dt.objects[0]
base_ids = [v.index for v in obj.data.vertices]
if len(base_ids) != len(tgt.data.vertices):
    raise SystemExit('vertex count mismatch')
g_edit = obj.vertex_groups['SCULPT_EDITABLE_BREAST'].index
g_prot = {obj.vertex_groups[n].index for n in ['PROTECT_AREOLA', 'PROTECT_REST']}
def has(v, gi): return any(g.group == gi for g in v.groups)
editable = [v.index for v in obj.data.vertices if has(v, g_edit) and not any(has(v, gi) for gi in g_prot)]
coords = np.array([list(v.co) for v in obj.data.vertices], float)
tcoords = np.array([list(v.co) for v in tgt.data.vertices], float)
delta = tcoords - coords
changed = 0; maxd = 0.0; meanlist = []
for i in editable:
    d = delta[i]
    if np.linalg.norm(d) > 0:
        newco = tuple(coords[i] + dose * d)
        obj.data.vertices[i].co = newco
        if obj.data.shape_keys and len(obj.data.shape_keys.key_blocks):
            obj.data.shape_keys.key_blocks[0].data[i].co = newco
        changed += 1; maxd = max(maxd, float(np.linalg.norm(dose * d))); meanlist.append(float(np.linalg.norm(dose * d)))
obj.data.update()
# verify protected vertices unchanged relative to base coords
after = np.array([list(v.co) for v in obj.data.vertices], float)
prot_ids = [v.index for v in obj.data.vertices if any(has(v, gi) for gi in g_prot)]
max_prot = float(np.abs(after[prot_ids] - coords[prot_ids]).max()) if prot_ids else 0.0
other_ids = [i for i in range(len(coords)) if i not in set(editable)]
max_other = float(np.abs(after[other_ids] - coords[other_ids]).max()) if other_ids else 0.0
Path(outpath).parent.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(Path(outpath).resolve()))
reg = {"schema":"trazo.sculpt_delta_dose/1","base":bpy.data.filepath,"target":target,"dose":dose,"output":outpath,"editable_vertices":len(editable),"changed_editable_vertices":changed,"max_displacement_m":maxd,"mean_changed_displacement_m":float(np.mean(meanlist)) if meanlist else 0.0,"protected_vertices":len(prot_ids),"max_protected_delta_m":max_prot,"max_non_editable_delta_m":max_other,"shape_keys_preserved":bool(obj.data.shape_keys and len(obj.data.shape_keys.key_blocks)==len(tgt.data.shape_keys.key_blocks)),"note":"Interpolación de vértices base; no valida R6 ni modifica areola/protegidos. Requires full R6/R4/R5 measurement."}
Path(registry).parent.mkdir(parents=True, exist_ok=True)
Path(registry).write_text(json.dumps(reg,ensure_ascii=False,indent=2),encoding='utf-8')
print('SCULPT_DELTA_DOSE_OK',json.dumps(reg,ensure_ascii=False))
