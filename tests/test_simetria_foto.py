#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Evidencia parcial graduada: directo, contralateral, prior proporcional y pesos."""
import json, subprocess, sys, unittest
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from trazo_simetria_foto import infer_contralateral, evaluate_quality, load_proportional_standard
import trazo_simetria as simpl

MEASUREMENT = ROOT / "build/prueba_medir_foto_r2/MEDICION_FOTO_ACTUAL.json"
RTMW = ROOT / "build/prueba_medir_foto/rtmw_foto_actual.npz"


class SymmetryPhotoTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.doc = json.loads(MEASUREMENT.read_text(encoding="utf-8")); cls.widths = cls.doc["widths_by_key"]; cls.valid = cls.doc["valid_by_key"]; cls.reasons = cls.doc["reasons_by_key"]
        cls.rt = np.load(RTMW); cls.pose = simpl.pose_check(cls.rt["xy23"], cls.rt["scores"], cls.rt["in_frame"]); assert cls.pose["symmetry_ok"] is True; cls.prop = load_proportional_standard()

    def infer(self, widths=None, valid=None, pose_ok=True, proportional=None):
        return infer_contralateral(widths or self.widths, valid or self.valid, self.reasons, pose_ok, proportional=proportional)

    def test_real_direct_all_observed(self):
        inf = self.infer(); self.assertEqual(inf["counts"], {"observadas_directas": 8, "inferidas_contralateral": 0, "inferidas_estandar_proporcional": 0, "no_utilizables": 0}); self.assertTrue(all(v == "observado_directo" for v in inf["measurement_state_by_key"].values())); self.assertTrue(all(v == 1.0 for v in inf["measurement_reliability_by_key"].values())); self.assertEqual(inf["usable_widths_by_key"], self.widths); q = evaluate_quality(inf, {"valid_ge_06": 23, "selected_mean_score": .86}, self.pose); self.assertEqual(q["estado"], "LIMITADA"); self.assertEqual(q["pares_asimetria_robusta"], ["upper_arm", "lower_arm"])

    def test_one_missing_symmetric_is_inferred_lower_weight(self):
        valid = dict(self.valid); valid["upper_leg:left"] = False; inf = self.infer(valid=valid); k = "upper_leg:left"; self.assertEqual(inf["measurement_state_by_key"][k], "inferido_por_simetria_contralateral"); self.assertEqual(inf["measurement_reliability_by_key"][k], .35); self.assertFalse(inf["direct_valid_by_key"][k]); self.assertAlmostEqual(inf["inferred_widths_by_key"][k], self.widths["upper_leg:right"]); self.assertEqual(inf["counts"]["observadas_directas"], 7); self.assertEqual(inf["counts"]["inferidas_contralateral"], 1); q = evaluate_quality(inf, {"valid_ge_06": 23}, self.pose); self.assertEqual(q["estado"], "LIMITADA"); self.assertIn("no observados", q["mensaje"])

    def test_asymmetric_pose_does_not_veto_but_warns(self):
        pts = self.rt["xy23"].copy(); pts[16, 0] += 800.0; bad = simpl.pose_check(pts, self.rt["scores"], self.rt["in_frame"]); self.assertFalse(bad["symmetry_ok"]); valid = dict(self.valid); valid["lower_leg:left"] = False; inf = self.infer(valid=valid, pose_ok=False); k = "lower_leg:left"; self.assertEqual(inf["measurement_state_by_key"][k], "inferido_por_simetria_contralateral"); self.assertTrue(inf["usable_by_key"][k]); self.assertEqual(inf["counts"]["inferidas_contralateral"], 1); q = evaluate_quality(inf, {"valid_ge_06": 23}, bad); self.assertEqual(q["estado"], "LIMITADA"); self.assertFalse(q["pose_simetrica"]); self.assertIn("pose no simétrica", q["resumen_ui"]); self.assertIn("menor confianza", q["mensaje"])

    def test_both_missing_use_labeled_proportional_prior(self):
        valid = dict(self.valid); valid["upper_arm:left"] = False; valid["upper_arm:right"] = False; inf = self.infer(valid=valid, proportional=self.prop); self.assertEqual(inf["pairs"]["upper_arm"]["classification"], "inferido_estandar_proporcional"); self.assertEqual(inf["counts"]["observadas_directas"], 6); self.assertEqual(inf["counts"]["inferidas_estandar_proporcional"], 2); self.assertEqual(inf["counts"]["inferidas_contralateral"], 0); 
        for k in ("upper_arm:left", "upper_arm:right"):
            self.assertEqual(inf["measurement_state_by_key"][k], "inferido_estandar_proporcional"); self.assertEqual(inf["measurement_reliability_by_key"][k], .15); self.assertFalse(inf["direct_valid_by_key"][k]); self.assertAlmostEqual(inf["usable_widths_by_key"][k], self.prop["upper_arm"]["r_mediana"])
        q = evaluate_quality(inf, {"valid_ge_06": 23}, self.pose); self.assertEqual(q["estado"], "LIMITADA"); self.assertEqual(q["inferidas_estandar_proporcional"], 2); self.assertIn("estándar proporcional", q["mensaje"])

    def test_both_missing_without_prior_stay_unusable(self):
        valid = dict(self.valid); valid["upper_arm:left"] = False; valid["upper_arm:right"] = False; inf = self.infer(valid=valid, proportional={}); self.assertEqual(inf["pairs"]["upper_arm"]["classification"], "sin_observacion_ni_prior_proporcional"); self.assertEqual(inf["counts"]["inferidas_estandar_proporcional"], 0); self.assertFalse(inf["usable_by_key"]["upper_arm:left"])

    def test_pure_prior_without_direct_evidence_does_not_propose(self):
        valid = {k: False for k in self.valid}; inf = self.infer(valid=valid, proportional=self.prop); self.assertEqual(inf["counts"]["observadas_directas"], 0); self.assertEqual(inf["counts"]["inferidas_estandar_proporcional"], 8); q = evaluate_quality(inf, {"valid_ge_06": 23}, self.pose); self.assertEqual(q["estado"], "INSUFICIENTE")

    def test_robust_asymmetry_is_preserved_not_averaged(self):
        widths = dict(self.widths); widths["upper_leg:left"] = .60; widths["upper_leg:right"] = .40; inf = self.infer(widths=widths); self.assertEqual(inf["pairs"]["upper_leg"]["classification"], "asimetria_robusta_observada"); self.assertEqual(inf["usable_widths_by_key"]["upper_leg:left"], .60); self.assertEqual(inf["usable_widths_by_key"]["upper_leg:right"], .40); self.assertIn("upper_leg", evaluate_quality(inf, {"valid_ge_06": 23}, self.pose)["pares_asimetria_robusta"])

    def test_translator_effective_weights_for_contralateral_and_prior(self):
        valid = dict(self.valid); valid["upper_leg:left"] = False; valid["upper_arm:left"] = False; valid["upper_arm:right"] = False; inf = self.infer(valid=valid, proportional=self.prop); doc = {"schema": "trazo.test.symmetry_inferred/1", "widths_by_key": inf["usable_widths_by_key"], "valid_by_key": inf["usable_by_key"], "measurement_state_by_key": inf["measurement_state_by_key"], "measurement_reliability_by_key": inf["measurement_reliability_by_key"]}; outdir = ROOT / "build/prueba_simetria_calidad"; outdir.mkdir(parents=True, exist_ok=True); mp = outdir / "medida_inyectada_inferidos.json"; op = outdir / "plan_prueba_inferidos.json"; mp.write_text(json.dumps(doc, ensure_ascii=False, indent=2), encoding="utf-8"); r = subprocess.run([sys.executable, str(ROOT / "tools/trazo_medidas_a_modelo.py"), "traducir", "--medidas", str(mp), "--salida", str(op), "--forzar"], cwd=str(ROOT), capture_output=True, text=True, encoding="utf-8", errors="replace"); self.assertEqual(r.returncode, 0, r.stdout + r.stderr); p = json.loads(op.read_text(encoding="utf-8")); s = p["salidas"]["upper_leg:left"]; self.assertEqual(s["procedencia_medida"], "inferido_por_simetria_contralateral"); self.assertAlmostEqual(s["fiabilidad_medida"], .35, places=9); self.assertAlmostEqual(s["peso_control"], s["confianza_modelo"] * .35, places=9); a = p["salidas"]["upper_arm:left"]; self.assertEqual(a["procedencia_medida"], "inferido_estandar_proporcional"); self.assertAlmostEqual(a["fiabilidad_medida"], .15, places=9); self.assertAlmostEqual(a["peso_control"], a["confianza_modelo"] * .15, places=9); self.assertEqual(p["resumen"]["medidas_observadas_directas"], 5); self.assertEqual(p["resumen"]["medidas_inferidas_contralateral"], 1); self.assertEqual(p["resumen"]["medidas_inferidas_estandar_proporcional"], 2); self.assertEqual(p["optimizador"]["fiabilidad_por_procedencia"]["inferido_estandar_proporcional"], .15)


if __name__ == "__main__":
    unittest.main(verbosity=2)
