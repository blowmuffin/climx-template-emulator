import numpy as np, json
m=json.load(open("cache/lite_meta.json"))
a=np.load("cache/lite_ssp370_pr.npy")*1.0   # (86,365,N) mm/day
nd=m["ssp370"]["ndays"]
# continuous series
ser=np.concatenate([a[j,:nd[j]] for j in range(len(nd))],0)
s5=np.full_like(ser,np.nan); c=np.cumsum(np.concatenate([np.zeros((1,ser.shape[1])),ser]),0); s5[4:]=c[5:]-c[:-5]
start=np.cumsum([0]+nd)
cnt=0; tot=0; seam=0
for j in range(len(nd)):
    w=s5[start[j]:start[j+1]]
    k=np.nanargmax(w,0)
    seam+=(k<4).sum(); tot+=k.size
print("share of annual Rx5day maxima whose window ends Jan1-4 (crosses the seam): %.4f (uniform would be %.4f)"%(seam/tot,4/365))
