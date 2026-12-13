import re,collections
rows=collections.defaultdict(dict)
for l in open('table.txt'):
    m=re.match(r'(\S+)\s+(\S+?)\s*(ssp\d+) K=(\S+)\s+n=(\S+) Tc=(\S+) Rc=(\S+)',l)
    if m: rows[m.group(1)][m.group(3)]=(float(m.group(5)),float(m.group(6)),float(m.group(7)))
def cmp(ref,names):
    for g in names:
        out=[]
        for h in ('ssp370','ssp126','ssp585'):
            if h in rows[g] and h in rows[ref]:
                a,b=rows[g][h],rows[ref][h]; out.append(f"{h[3:]}: dT={a[1]-b[1]:+.5f} dR={a[2]-b[2]:+.5f}")
        print(f"{g:34s}"+' | '.join(out))
ref='1213_ref18post'
cmp(ref,[g for g in rows if g.startswith('1212_sw') or g.startswith('1213_') or g.startswith('1212_a3') or g.startswith('1212_amp') or g=='1212_asym'])
print('---older')
cmp('1210_v13_off',['1210_v13_cpr05','1210_v13_cpr10','1210_v13_csd05','1210_v13_qmonth','1210_v13_cpr05ctl'])
cmp('1211_v14_off',[g for g in rows if g.startswith('1211_v14') or g.startswith('1211_v15')])
cmp('1211_v15_off',[g for g in rows if g.startswith('1211_v15')])
cmp('1210_ref',[g for g in rows if g.startswith('1210_q') or g.startswith('1210_r_') or g.startswith('1210_prc')])
cmp('1211_k200_ref',['1211_k200_cprconst','1211_r_200_q10','1211_r_all_q10'])
