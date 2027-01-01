import subprocess, sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
blender=Path(r'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe')
model=root/'build/sculpt_sessions/s01/checkpoint_014.blend'
script=root/'tools/app_wireframe_selfcheck.py'
out=root/'docs/media/sculpt_sessions/s01/app_selfcheck_integrated'
if not model.exists() or not blender.exists(): print('SELFCHECK_INPUT_MISSING'); sys.exit(2)
out.mkdir(parents=True,exist_ok=True)
r=subprocess.run([str(blender),'-b',str(model),'-P',str(script),'--',str(out)],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding='utf-8',errors='replace')
(root/'build/app_selfcheck_integrated.log').write_text(r.stdout,encoding='utf-8')
print('APP_SELFCHECK_INTEGRATED_OK' if r.returncode==0 and (out/'selfcheck_projection.json').exists() else 'APP_SELFCHECK_INTEGRATED_FAILED')
sys.exit(0 if r.returncode==0 else r.returncode)
