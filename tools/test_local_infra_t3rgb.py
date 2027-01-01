#!/usr/bin/env python3
"""Pruebas de regresión locales (stdlib) del lanzador y del generador de informe T3-RGB."""
import hashlib,importlib.util,json,subprocess,sys,tempfile,time,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
def load(name,path):
    spec=importlib.util.spec_from_file_location(name,path); mod=importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); return mod
sweep=load("trazo_local_sweep",ROOT/"tools/trazo_local_sweep.py"); informe=load("trazo_rgb_informe_local",ROOT/"tools/trazo_rgb_informe_local.py")
def cfg_for(work,worker,metrics="val_score"):
    return {"schema":"trazo.local_sweep.config/1","id":"unit","description":"prueba","command":[sys.executable,str(worker),"--x","{x}","--y","{x}","--seed","{seed}","--metrics","{metrics_path}"],"parameters":{"x":[1],"seed":[7]},"working_dir":str(work),"timeout_s":10,"budget_s":30,"max_trials":2,"ranking":{"metric":metrics,"direction":"lower"},"acceptance":{"metric":"val_score","op":"<=","threshold":2}}
class InfraTests(unittest.TestCase):
    def test_ranking_test_rejected(self):
        c=cfg_for(ROOT,ROOT/"tools/trazo_local_sweep_selftest_worker.py"); c["ranking"]["metric"]="test_score"
        with self.assertRaises(ValueError): sweep.validate_config(c)
    def test_completed_reuse_then_tamper_and_config_mismatch_rejected(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td); c=cfg_for(p,ROOT/"tools/trazo_local_sweep_selftest_worker.py"); params={"x":2,"seed":7}; dl=time.monotonic()+20
            r,reused=sweep.run_trial(p,c,params,1,dl,"sha_cfg_A"); self.assertFalse(reused); self.assertEqual(r["status"],"completed")
            r2,reused=sweep.run_trial(p,c,params,1,time.monotonic()+20,"sha_cfg_A"); self.assertTrue(reused); self.assertEqual(r2["trial_id"],r["trial_id"])
            with self.assertRaises(RuntimeError): sweep.run_trial(p,c,params,1,time.monotonic()+20,"sha_cfg_B")
            mp=p/"trials"/r["trial_id"]/"metrics.json"; mp.write_text(mp.read_text(encoding="utf-8")+" ",encoding="utf-8")
            with self.assertRaises(RuntimeError): sweep.run_trial(p,c,params,1,time.monotonic()+20,"sha_cfg_A")
    def test_test_metric_in_normal_trial_is_protocol_violation(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td); w=p/"leak_worker.py"; w.write_text("import json,os; p=os.environ['TRAZO_SWEEP_METRICS']; open(p,'w').write(json.dumps({'val_score':1.0,'test_score':0.1}))",encoding="utf-8"); c=cfg_for(p,w)
            r,_=sweep.run_trial(p,c,{"x":1,"seed":7},1,time.monotonic()+20,"sha_cfg_A"); self.assertEqual(r["status"],"protocol_violation"); self.assertIn("test_score",r["error"])
    def test_resume_dir_config_mismatch_rejected(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td); cp=p/"config.json"; c=cfg_for(p,ROOT/"tools/trazo_local_sweep_selftest_worker.py"); cp.write_text(json.dumps(c),encoding="utf-8"); (p/"run_meta.json").write_text(json.dumps({"run_id":"x","config_sha256":"deadbeef","planned_count":1}),encoding="utf-8")
            r=subprocess.run([sys.executable,str(ROOT/"tools/trazo_local_sweep.py"),"run","--config",str(cp),"--resume-dir",str(p)],capture_output=True,text=True); self.assertNotEqual(r.returncode,0); self.assertIn("RESUME_RECHAZADO",r.stdout+r.stderr)
    def test_report_consistency_detects_inconsistent_validation(self):
        good={"checks":{"a":True,"b":True},"checks_passed":2,"checks_total":2,"result":"PASA"}; self.assertTrue(informe.validation_consistent(good))
        bad=dict(good,checks_passed=1); self.assertFalse(informe.validation_consistent(bad))
        bad2=dict(good,result="FALLA"); self.assertFalse(informe.validation_consistent(bad2))
    def test_selftest_worker_is_deterministic(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td); outs=[]
            for i in range(2):
                m=p/f"m{i}.json"; r=subprocess.run([sys.executable,str(ROOT/"tools/trazo_local_sweep_selftest_worker.py"),"--x","2","--y","2","--seed","7","--metrics",str(m)],capture_output=True,text=True); self.assertEqual(r.returncode,0); outs.append(json.loads(m.read_text(encoding="utf-8")))
            self.assertEqual(outs[0],outs[1]); self.assertNotIn("test_score",outs[0])
if __name__=="__main__": unittest.main(verbosity=2)
