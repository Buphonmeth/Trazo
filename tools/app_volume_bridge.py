import subprocess,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]; blender=Path(r'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'); model=root/'build/sculpt_sessions/s01/checkpoint_014.blend'; script=root/'tools/blender_voxel_region_volumes.py'; out=root/'docs/references/mesh_anthropometry/checkpoint_014_voxel_region_volumes.json'
if not model.exists() or not blender.exists(): print('VOLUME_INPUT_MISSING'); sys.exit(2)
r=subprocess.run([str(blender),'-b',str(model),'-P',str(script),'--',str(out),'0.012'],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding='utf-8',errors='replace'); (root/'build/app_volume_integrated.log').write_text(r.stdout,encoding='utf-8'); print('APP_VOLUME_INTEGRATED_OK' if r.returncode==0 and out.exists() else 'APP_VOLUME_INTEGRATED_FAILED'); sys.exit(0 if r.returncode==0 else r.returncode)
