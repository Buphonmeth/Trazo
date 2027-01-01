"""Trazo — perfil 3D del surco medial mediante ray-casting frontal.
Uso: blender -b file.blend -P tools/blender_cleft_profile_metrics.py -- out.json
Mide en la malla EVALUADA: y_front(x,z), profundidad centro-flanco, curvatura en x=0
(segunda derivada), y separación de los mínimos (picos frontales) izquierda/derecha.
No modifica mallas; es medición geométrica, no sustituye R1–R7.
"""
import bpy, sys, json
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
out = sys.argv[sys.argv.index('--') + 1]
obj = bpy.data.objects['Mujer_Base_MPFB']; dg = bpy.context.evaluated_depsgraph_get(); oe = obj.evaluated_get(dg); me = oe.to_mesh(); me.calc_loop_triangles()
co = np.array([list(obj.matrix_world @ v.co) for v in me.vertices], float)
tris = np.array([tuple(t.vertices) for t in me.loop_triangles], int)
# Blender BVH usa coordenadas locales si se pasa co world? obj.matrix_world identity in T3; use world coords consistently with ray world.
bvh = BVHTree.FromPolygons([tuple(p) for p in co], [tuple(int(i) for i in t) for t in tris], all_triangles=True)
xvals = np.arange(-0.18, 0.18001, 0.001)
zvals = np.arange(1.045, 1.2501, 0.005)
profiles = []
for z in zvals:
    ys = np.full(len(xvals), np.nan)
    for i, x in enumerate(xvals):
        loc, nor, idx, dist = bvh.ray_cast(Vector((float(x), -1.0, float(z))), Vector((0, 1, 0)))
        if loc is not None: ys[i] = loc.y
    if np.isnan(ys).sum() > len(ys) // 2: continue
    center = ys[np.argmin(np.abs(xvals - 0.0))]
    lm = (xvals >= 0.015) & (xvals <= 0.06); rm = (xvals <= -0.015) & (xvals >= -0.06)
    if not lm.any() or not rm.any() or np.isnan(ys[lm]).all() or np.isnan(ys[rm]).all(): continue
    flank_l = np.nanmin(ys[lm]); flank_r = np.nanmin(ys[rm]); flank = (flank_l + flank_r) / 2
    # curvatura por diferencias finitas a 1mm en x=0
    i0 = int(np.argmin(np.abs(xvals)))
    if i0 >= 2 and i0 + 2 < len(xvals) and not np.isnan(ys[i0 - 1:i0 + 2]).any():
        curv = float((ys[i0 + 1] - 2 * ys[i0] + ys[i0 - 1]) / (0.001 ** 2))
    else: curv = None
    apleft = xvals[(xvals > 0.012) & (xvals < 0.18)]; appright = xvals[(xvals < -0.012) & (xvals > -0.18)]
    yapl = ys[(xvals > 0.012) & (xvals < 0.18)]; yapr = ys[(xvals < -0.012) & (xvals > -0.18)]
    iapl = np.nanargmin(yapl) if not np.isnan(yapl).all() else None
    iapr = np.nanargmin(yapr) if not np.isnan(yapr).all() else None
    profiles.append({'z_m': float(z), 'center_y_m': float(center), 'flank_l_y_m': float(flank_l), 'flank_r_y_m': float(flank_r), 'flank_mean_y_m': float(flank), 'depth_center_vs_flank_m': float(center - flank), 'curvature_yxx_at_center_1_per_m': curv, 'apex_x_left_m': float(apleft[iapl]) if iapl is not None else None, 'apex_x_right_m': float(appright[iapr]) if iapr is not None else None, 'apex_separation_m': float(apleft[iapl] - appright[iapr]) if iapl is not None and iapr is not None else None})
oe.to_mesh_clear()
if not profiles: raise SystemExit('NO_PROFILES')
def st(key):
    a = np.array([p[key] for p in profiles if p[key] is not None], float); return {'median': float(np.median(a)), 'mean': float(np.mean(a)), 'p05': float(np.percentile(a, 5)), 'p95': float(np.percentile(a, 95)), 'min': float(a.min()), 'max': float(a.max()), 'n': int(len(a))} if len(a) else None
res = {'schema': 'trazo.cleft_3d_profile/1', 'source_blend': bpy.data.filepath, 'z_range_m': [float(zvals[0]), float(zvals[-1])], 'z_rows': len(profiles), 'metrics': {k: st(k) for k in ['depth_center_vs_flank_m', 'curvature_yxx_at_center_1_per_m', 'apex_separation_m', 'center_y_m', 'flank_mean_y_m']}, 'profiles': profiles, 'method': 'ray_cast frontal sobre malla evaluada world; x muestral -0.18:0.18 paso1mm; z1.045:1.25 paso5mm; centro x=0; flancos x±0.015..0.06 (punto más anterior); picos frontales mínimo y en cada lado', 'limits': ['Medida geométrica3D, no es R6 ni validación anatómica; la relación con el proxy de gris es diagnóstico.', 'La línea media x=0 y el eje y asumen pose/cámara T3; no generalizar sin transformación.']}
open(out, 'w', encoding='utf-8').write(json.dumps(res, ensure_ascii=False, indent=2)); print('CLEFT_PROFILE_OK', json.dumps({'file': out, 'rows': len(profiles), 'depth_median_mm': res['metrics']['depth_center_vs_flank_m']['median'] * 1000, 'curvature_median': res['metrics']['curvature_yxx_at_center_1_per_m']['median'], 'apex_sep_median_mm': res['metrics']['apex_separation_m']['median'] * 1000}, ensure_ascii=False))
