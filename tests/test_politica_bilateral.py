#!/usr/bin/env python3
import sys, unittest, math, copy
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
from trazo_politica_bilateral import symmetrize_targets, assert_symmetric_targets, POLICY
keys = ["upper_arm:left","upper_arm:right","lower_arm:left","lower_arm:right","upper_leg:left","upper_leg:right","lower_leg:left","lower_leg:right"]
class Bilateral(unittest.TestCase):
    def make(self):
        v = {k:1.0 for k in keys}; ok={k:True for k in keys}; p={k:"observado_directo" for k in keys}; r={k:1.0 for k in keys}; return v,ok,p,r
    def test_both_average_and_penalty(self):
        v,ok,p,r=self.make(); v["upper_arm:left"]=.733; v["upper_arm:right"]=.402; a,b,c,d,info=symmetrize_targets(v,ok,p,r); t=math.sqrt(.733*.402); self.assertAlmostEqual(a["upper_arm:left"],t); self.assertEqual(a["upper_arm:left"],a["upper_arm:right"]); self.assertAlmostEqual(d["upper_arm:left"],1-(.733-.402)/.733); self.assertEqual(c["upper_arm:right"],"consenso_bilateral_media_geometrica"); self.assertLess(t,(.733+.402)/2)
    def test_one_side_mirrored(self):
        v,ok,p,r=self.make(); ok["lower_leg:right"]=False; a,b,c,d,info=symmetrize_targets(v,ok,p,r); self.assertTrue(b["lower_leg:right"]); self.assertEqual(a["lower_leg:right"],a["lower_leg:left"]); self.assertEqual(c["lower_leg:right"],"consenso_bilateral_un_lado_espejado"); self.assertAlmostEqual(d["lower_leg:left"],.35); self.assertEqual(info["pairs"]["lower_leg"]["lado_origen"],"izquierda")
    def test_prior_stays_low(self):
        v,ok,p,r=self.make(); p={k:"inferido_estandar_proporcional" for k in keys}; r={k:.15 for k in keys}; a,b,c,d,info=symmetrize_targets(v,ok,p,r); self.assertEqual(c["upper_arm:left"],"inferido_estandar_proporcional"); self.assertAlmostEqual(d["upper_arm:left"],.15); self.assertEqual(info["pairs"]["upper_arm"]["regla"],"prior_bilateral_ya_simetrico")
    def test_both_invalid_remains_invalid(self):
        v,ok,p,r=self.make(); ok["upper_leg:left"]=False; ok["upper_leg:right"]=False; a,b,c,d,i=symmetrize_targets(v,ok,p,r); self.assertFalse(b["upper_leg:left"]); self.assertFalse(b["upper_leg:right"])
    def test_guard_accepts_equal_and_rejects_asym(self):
        v,ok,p,r=self.make(); a,b,c,d,info=symmetrize_targets(v,ok,p,r); out={k:{"valida":True,"medida":b[k] and a[k]} for k in keys}; prop={"simetria_bilateral":info,"salidas":out,"optimizador":{"controles":["measure-thigh-circ-incr","measure-calf-circ-decr"]}}; self.assertTrue(assert_symmetric_targets(prop)); bad=copy.deepcopy(prop); bad["salidas"]["upper_arm:right"]["medida"]=.5; self.assertRaises(ValueError,assert_symmetric_targets,bad); bad2=copy.deepcopy(prop); del bad2["simetria_bilateral"]; self.assertRaises(ValueError,assert_symmetric_targets,bad2); bad3=copy.deepcopy(prop); bad3["optimizador"]["controles"]=["arm-left"]; self.assertRaises(ValueError,assert_symmetric_targets,bad3)
if __name__=="__main__": unittest.main(verbosity=1)
