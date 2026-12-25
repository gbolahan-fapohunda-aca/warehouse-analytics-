import subprocess,sys,os
for i in range(4,13): os.makedirs(f'week-{i:02d}',exist_ok=True)
for d in ('dashboards','models','data/processed'): os.makedirs(d,exist_ok=True)
for f in ['week01','week02','week03','phase2','phase3','phase4']:
    subprocess.run([sys.executable,f'src/{f}.py'],check=True)
