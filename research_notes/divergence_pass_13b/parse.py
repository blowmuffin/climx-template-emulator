import re,glob,os,collections
T=['TXx','TNn','SU','TR','FD','ID','WSDI','CSDI','GSL'];R=['Rx5day','CDD','CWD','R95p','R10mm','SDII']
rows=collections.OrderedDict()
for f in sorted(glob.glob('../../cache/log_lcv_*.txt')):
    for l in open(f,errors='ignore'):
        m=re.match(r'(\S+) hold=(\w+) K=(\S+): nNSE=(\S+)',l)
        if not m: continue
        d=dict(re.findall(r'(\w+)=(-?[\d.]+)',l.split('late=')[1]))
        try: t=sum(float(d[x]) for x in T);r=sum(float(d[x]) for x in R)
        except KeyError: continue
        rows.setdefault(os.path.basename(f)[8:-4],{})[(m.group(1),m.group(2),m.group(3))]=(float(m.group(4)),t/15,r/15)
import sys
for f,v in rows.items():
    for (tag,h,K),(n,t,r) in v.items(): print(f"{f:34s}{tag:16s}{h:7s}K={K:4s} n={n:.5f} Tc={t:+.5f} Rc={r:+.5f}")
