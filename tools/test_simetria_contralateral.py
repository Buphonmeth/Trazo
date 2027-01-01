#!/usr/bin/env python3
"""Pruebas sintéticas de las funciones de simetría contralateral y cribado de asimetría."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from trazo_simetria import pair_resolution,pose_check,appearance_resolve

def pose_points():
    p=[[0.0,0.0] for _ in range(23)]
    p[5]=[2,5]; p[6]=[-2,5]; p[11]=[1,1]; p[12]=[-1,1]
    p[7]=[3,3]; p[8]=[-3,3]; p[9]=[4,1]; p[10]=[-4,1]
    p[13]=[1,-2]; p[14]=[-1,-2]; p[15]=[1,-4]; p[16]=[-1,-4]
    return p
def entry(vid,rgb):
    return {"id":"areola_"+vid,"status":"USABLE_APPEARANCE_VARIANT_NOT_APPLIED","values":{"variant_id":vid,"color_stats_center":{"mean_rgb":rgb}}}
def main():
    tests=[]
    r=pair_resolution(.5,None,True,False); tests.append(("relleno_si_falta",r["right"]==.5 and r["right_state"]=="inferido_por_simetria_contralateral" and r["filled_side"]=="right"))
    r=pair_resolution(.50,.55,True,True); tests.append(("compatible_conserva_ambos",r["classification"]=="simetria_compatible" and r["left"]==.50 and r["right"]==.55))
    r=pair_resolution(.3,.8,True,True); tests.append(("asimetria_robusta_no_promedia",r["classification"]=="asimetria_robusta_observada" and r["left"]==.3 and r["right"]==.8))
    r=pair_resolution(None,None,False,False); tests.append(("sin_contralateral_abstiene",r["classification"]=="sin_observacion_contralateral"))
    p=pose_points(); sc=[1.0]*23; inf=[True]*23; sc[8]=0.1; inf[8]=False; r=pose_check(p,sc,inf); tests.append(("pose_simetrica_rellena_espejo",r["symmetry_ok"] is True and len(r["fills"])==1 and r["fills"][0]["index"]==8 and abs(r["fills"][0]["local_xy"][0]-0.75)<1e-6))
    p=pose_points(); p[8]=[-7,2]; p[10]=[-8,0]; sc=[1.0]*23; inf=[True]*23; sc[8]=0.1; inf[8]=False; r=pose_check(p,sc,inf); tests.append(("pose_asimetrica_abstiene",r["symmetry_ok"] is False and len(r["fills"])==0))
    r=appearance_resolve([entry("04_1",[100,100,100])]); tests.append(("apariencia_faltante_usa_contralateral",r["counts"]["rellenos"]==1 and r["pairs"][0]["right_variant"]=="areola_04_1"))
    r=appearance_resolve([entry("04_1",[100,0,0]),entry("04_2",[150,0,0])]); tests.append(("apariencia_distinta_se_reporta",r["counts"]["diferencia_revisar"]==1 and abs(r["pairs"][0]["color_delta_rgb"]-50)<1e-6))
    ok=sum(bool(v) for _,v in tests); print("SIMETRIA_TESTS",ok,"/",len(tests));
    for n,v in tests: print("PASS" if v else "FAIL",n)
    return 0 if ok==len(tests) else 1
if __name__=="__main__": raise SystemExit(main())
