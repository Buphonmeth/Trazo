"""Política de simetría para modificaciones guiadas por medidas 2D.

Los cuatro pares bilateralos reciben un único objetivo simétrico. No se usan
diferencias izquierda/derecha como dosis independientes. La media geométrica
es más conservadora que la aritmética cuando un lado está inflado por pose.

Esto es una decisión estética/exploratoria del producto, no una afirmación de
que todas las personas sean simétricas ni una validación antropométrica.
"""
from __future__ import annotations
import math

PAIRS = {"upper_arm": ("upper_arm:left", "upper_arm:right"), "lower_arm": ("lower_arm:left", "lower_arm:right"), "upper_leg": ("upper_leg:left", "upper_leg:right"), "lower_leg": ("lower_leg:left", "lower_leg:right")}
POLICY = "PARES_BILATERALES_IGUALES_MEDIA_GEOMETRICA_CONSERVADORA"
PROVENANCE_BOTH = "consenso_bilateral_media_geometrica"
PROVENANCE_ONE = "consenso_bilateral_un_lado_espejado"
RELIABILITY_ONE_ESPEJADO = 0.35


def symmetrize_targets(vals, valid, provenance, reliability):
    """Devuelve copias con objetivos bilateralos iguales y trazabilidad."""
    v = dict(vals); ok = dict(valid); prov = dict(provenance); rel = dict(reliability); pairs = {}
    for name, (lk, rk) in PAIRS.items():
        lv, rv = v[lk], v[rk]; lok, rok = bool(ok[lk]), bool(ok[rk])
        item = {"izquierda_original": lv if lok else None, "derecha_original": rv if rok else None, "valida_izquierda_original": lok, "valida_derecha_original": rok, "procedencia_izquierda_original": prov[lk], "procedencia_derecha_original": prov[rk], "fiabilidad_izquierda_original": float(rel[lk]), "fiabilidad_derecha_original": float(rel[rk])}
        if lok and rok:
            lo, hi = sorted((float(lv), float(rv))); target = math.sqrt(lo * hi); discrepancy = (hi - lo) / hi; factor = max(0.0, 1.0 - discrepancy)
            # Dos prior proporcionales idénticos no son una observación directa.
            if prov[lk] == prov[rk] == "inferido_estandar_proporcional":
                newprov = prov[lk]; newrel = min(float(rel[lk]), float(rel[rk])); policy = "prior_bilateral_ya_simetrico"; factor = 1.0; target = .5 * (lv + rv)
            else:
                newprov = PROVENANCE_BOTH; newrel = min(float(rel[lk]), float(rel[rk])) * factor; policy = "media_geometrica_penalizada_por_discrepancia"
            for k in (lk, rk): v[k] = target; ok[k] = True; prov[k] = newprov; rel[k] = newrel
            item.update({"objetivo_simetrico": target, "factor_conservador": factor, "discrepancia_relativa": discrepancy, "procedencia_salida": newprov, "fiabilidad_salida": newrel, "regla": policy, "media_aritmetica_referencia": .5 * (lv + rv)})
        elif lok or rok:
            k = lk if lok else rk; target = float(v[k]); newrel = float(rel[k]) * RELIABILITY_ONE_ESPEJADO
            for side in (lk, rk): v[side] = target; ok[side] = True; prov[side] = PROVENANCE_ONE; rel[side] = newrel
            item.update({"objetivo_simetrico": target, "factor_conservador": RELIABILITY_ONE_ESPEJADO, "procedencia_salida": PROVENANCE_ONE, "fiabilidad_salida": newrel, "regla": "un_lado_valido_se_espeja_al_otro", "lado_origen": "izquierda" if lok else "derecha"})
        else:
            for k in (lk, rk):
                if not ok[k]:
                    prov[k] = "no_utilizable"; rel[k] = 0.0
            item.update({"objetivo_simetrico": None, "procedencia_salida": "no_utilizable", "regla": "ningun_lado_utilizable"})
        pairs[name] = item
    return v, ok, prov, rel, {"schema": "trazo.politica_bilateral/1", "policy": POLICY, "hard_requirement": True, "pairs": pairs, "notes": ["Cuatro pares bilaterales reciben objetivo idéntico.", "La media geométrica reduce el objetivo cuando los lados difieren; el factor 1-discrepancia reduce además el peso del par.", "Un único lado válido se espeja con fiabilidad .35.", "El modelo R2 sigue prediciendo salidas por lado; los controles de deformación son globales. La geometría final debe comprobarse por reflexión, no sólo por intención."]}


def assert_symmetric_targets(prop):
    """Guardia para aplicar: cada par válido debe tener objetivos iguales."""
    sb = prop.get("simetria_bilateral")
    if not isinstance(sb, dict) or sb.get("policy") != POLICY or sb.get("hard_requirement") is not True:
        raise ValueError("APLICACION_RECHAZADA_SIN_POLITICA_BILATERAL")
    outs = prop.get("salidas", {})
    for name, (lk, rk) in PAIRS.items():
        if lk not in outs or rk not in outs: raise ValueError("APLICACION_RECHAZADA_PAR_BILATERAL_INCOMPLETO")
        a, b = outs[lk], outs[rk]
        if a.get("valida") is not True or b.get("valida") is not True:
            raise ValueError("APLICACION_RECHAZADA_PAR_BILATERAL_SIN_OBJETIVO")
        if a.get("medida") is None or b.get("medida") is None or abs(float(a["medida"]) - float(b["medida"])) > 1e-12:
            raise ValueError("APLICACION_RECHAZADA_OBJETIVOS_ASIMETRICOS")
    controls = prop.get("optimizador", {}).get("controles", [])
    if any(any(s in c.lower() for s in ("left", "right", "_l_", "_r_", "izquierd", "derech")) for c in controls):
        raise ValueError("APLICACION_RECHAZADA_CONTROL_UNILATERAL")
    return True
