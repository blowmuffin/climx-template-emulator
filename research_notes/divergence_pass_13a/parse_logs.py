import re,glob,os
rows=[]
for f in sorted(glob.glob("cache/log_lcv_*.txt"),key=os.path.getmtime):
    t=open(f,errors="ignore").read()
    d={}
    for m in re.finditer(r"hold=(ssp\d+) K=(\d+): nNSE=([-\d.]+) late=([-\d.]+)",t):
        d[m.group(1)]=(m.group(2),float(m.group(3)),float(m.group(4)))
    if not d: continue
    s=" ".join(f"{h[3:]}:{v[1]:.5f}/{v[2]:.5f}" for h,v in sorted(d.items()))
    print(os.path.basename(f)[8:-4].ljust(34),"K="+list(d.values())[0][0],s)
