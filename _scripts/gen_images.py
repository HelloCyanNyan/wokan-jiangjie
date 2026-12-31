import json, subprocess, os, sys, time
base=os.path.dirname(os.path.abspath(__file__))
proj=os.path.dirname(base)
items=json.load(open(os.path.join(base,'images.json')))
for it in items:
    out=os.path.join(proj,it['out'])
    if os.path.exists(out) and os.path.getsize(out)>30000:
        print('SKIP', it['out'], flush=True); continue
    cmd=['python3','/skills/文生图/scripts/gen_image.py',it['prompt'],'--size',it['size'],'-o',out]
    t=time.time()
    r=subprocess.run(cmd,capture_output=True,text=True)
    print(it['out'], 'rc',r.returncode, r.stdout.strip()[-160:], r.stderr.strip()[-160:], '%.1fs'%(time.time()-t), flush=True)
