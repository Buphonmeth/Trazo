"""Propuesta exploratoria: una medida mamaria -> una dosis de control.

Canales separados de libro mayor, NO efectos ortogonales: los morphs nativos se
solapan. No hay calibración lateral validada; las reglas son heurísticas
provisionales y reversibles. Salida JSON; no modifica por sí solo el estado.
"""
import argparse, hashlib, json
from pathlib import Path


def clamp(x, lo, hi): return max(lo, min(hi, x))
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def doses(meas):
    g, f = meas["geometria_lateral_px"], meas["forma_adimensional"]
    target = meas["tamano_frontal_ya_conectado"]["bust_width_normalizada"]
    # Curva OFAT frontal ya existente: anchura normalizada en dosis nativa 0 y 1.
    w0, w1 = 0.656555559747421, 0.7548687714097428
    d_size = clamp((target - w0) / (w1 - w0), 0.0, 1.0)
    # Referencia neutral geométrica T3 aproximada (silueta y-z, brazos excluidos).
    neutral_proj, default_point = 0.101, 0.40
    proj = f["proyeccion_maxima_sobre_largo_torsal"]
    # point-decr positivo mueve la superficie hacia atrás; para relieve superior
    # a la referencia se usa el mínimo nativo (sin reducción adicional).
    d_point = 0.0 if proj > neutral_proj else clamp(default_point * (1.0 - proj / neutral_proj), 0.0, 1.0)
    default_vol = 0.3666667
    low = f["fraccion_area_polo_inferior"]
    # Predominio inferior discreto: exceso sobre mitad escalado a dosis moderada.
    d_vol = round(clamp(default_vol + (low - 0.5) * 1.27, 0.0, 1.0), 3)
    return {"tamano_busto_frontal": d_size, "proyeccion_anterior": d_point, "volumen_polo_inferior": d_vol}, {"neutral_proj_estimada": neutral_proj, "point_default": default_point, "width_dose0": w0, "width_dose1": w1, "volume_default": default_vol, "volume_excess_per_dose": 1.27}


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--measure", required=True); ap.add_argument("--out", required=True); a = ap.parse_args()
    m = json.loads(Path(a.measure).read_text(encoding="utf-8")); ds, params = doses(m); f = m["forma_adimensional"]; low = f["fraccion_area_polo_inferior"]
    out = {"schema": "trazo.dosis_mamarias_independientes_foto/1", "fecha": "2026-12-26", "status": "PROPUESTA_EXPLORATORIA_HERISTICA_NO_CALIBRADA_LATERALMENTE", "measure_sha256": sha(a.measure),
           "fuente": {"foto": "frontal+lateral aportadas por usuario", "medida": str(Path(a.measure)).replace("\\", "/")}, "parametros_regla": params,
           "canales": [
               {"id": "C1_TAMANO_FRONTAL", "entrada": m["tamano_frontal_ya_conectado"]["bust_width_normalizada"], "unidad_entrada": "ancho frontal normalizado (saturado al máximo calibrado)", "control": "measure-bust-circ-incr", "dosis": round(ds["tamano_busto_frontal"], 3), "justificacion": "curva OFAT frontal d0=.65656 d1=.75487; objetivo .775776 supera d1→se satura dosis1.0. Ya estaba .999236.", "calidad": "calibrada sólo en sintético T3; objetivo real grande saturado fiabilidad.60"},
               {"id": "C2_PROYECCION_LATERAL", "entrada": f["proyeccion_maxima_sobre_largo_torsal"], "unidad_entrada": "proyección máxima anterior / largo torsal", "control": "breast-point-decr", "dosis": round(ds["proyeccion_anterior"], 3), "justificacion": "T3 neutral aproximada .101;medido .13436 excede→dosis mínima nativa0 para no reducir más el relieve. El valor manual1.92 extrapolaba hacia menor proyección.", "calidad": "heurística provisional;referencia neutral geométrica,no render/calibración OFAT lateral"},
               {"id": "C3_POLO_INFERIOR", "entrada": {"fraccion_area": low, "razon_longitudes": f["razon_polo_inferior_sobre_superior"], "posicion_apice": f["posicion_apice_en_relieve"]}, "unidad_entrada": "fracción de área de proyección en polo inferior", "control": "breast-volume-vert-down", "dosis": ds["volumen_polo_inferior"], "justificacion": "neutro T3 .36667 + exceso de área inferior sobre.5 ×1.27→.435. Predominio discreto,no máximo.", "calidad": "regla provisional sin curva lateral OFAT;no usar como dosis clínica"}],
           "conservados_sin_dosis_mamaria": {"trazo_breast_scale_v1": "ajuste manual; expansión radial de tamaño, no se reasigna como proyección pura", "breast-trans-down": "ajuste manual; no medido aún de forma independiente", "breast-dist-decr": "límite seguro0..1 y valor manual0.0; no relacionado con perfil sagital"},
           "como_actualizar_con_mas_fotos": ["Cada foto produce/actualiza SOLO los canales medidos; no reenviar a la vez los tres si la foto no aporta esa vista", "Frontal: actualizar C1;repetir fotos frontales permite medir dispersión y media robusta del ancho,sin tocar C2/C3", "Lateral: actualizar C2 y C3;varias laterales permiten mediana y rango de proyección/área,sin tocar C1", "Guardar ledger por foto con hash,valor,dosis y versión de regla;una nueva medición reemplaza su canal,no se acumula indefinidamente", "Llevar a estado sólo con backup;una calibración lateral OFAT/real debe sustituir las reglas heurísticas antes de afirmar precisión"],
           "advertencias": ["Dosis independientes significa una fuente y un control contables por canal;los morphs mamarios se solapan físicamente y no son ortogonales.", "No es validación médica ni precisión3D. No se afirma mejora medida del modelo hasta re-renderizar lateral y comparar.", "La saturación frontal se conserva:la foto grande no justifica extrapolar el morph nativo más allá de1."]}
    Path(a.out).write_text(json.dumps(out, ensure_ascii=False, indent=2)+"\n", encoding="utf-8"); print("OUT", a.out, "SHA", sha(a.out)); print("DOSIS", ds)


if __name__ == "__main__": main()
