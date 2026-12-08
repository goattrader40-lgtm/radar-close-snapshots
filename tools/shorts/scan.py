import sys, gzip, json; sys.path.insert(0,'tools/shorts'); from detect import *
from collections import defaultdict
D=json.load(gzip.open('tools/shorts/data_5m.json.gz'))
P2=dict(P)
for a in sys.argv[2:]:
    k,v=a.split('='); P2[k]=type(P[k])(v) if not isinstance(P[k],bool) else v=='1'
rows=[]
for s,m in D['m5'].items():
    daily=D['daily'].get(s,[])
    byday=defaultdict(list)
    for r in m: byday[r[0]].append(r)
    for date,bars in byday.items():
        if date < '2026-11-09': continue
        prev=[d for d in daily if d[0]<date]
        if len(prev)<20: continue
        l20=prev[-20:]
        adr=sum(d[2]/d[3]-1 for d in l20)/20*100
        dv=sum(d[4]*d[5] for d in l20)/20/1e6
        if adr<5 or dv<50: continue
        pd=prev[-1]; ctx=dict(po=pd[1],ph=pd[2],pc=pd[4],adr=adr)
        c=[];pv=vv=0
        for _,tm,o,h,l,cl,v in bars:
            pv+=(h+l+cl)/3*v; vv+=v
            hh,mm=tm.split(':'); c.append(dict(tm=f"{int(hh)}:{mm}",o=o,h=h,l=l,c=cl,v=v,vw=pv/vv if vv else cl))
        for g in detect(c,ctx,P2):
            day_o=c[0]['o']
            rows.append(dict(date=date,sym=s,**g,**outcome(c,g),adr=round(adr,1),dv=round(dv),gap=round((day_o/pd[4]-1)*100,1),pdo=pd[1],pdh=pd[2],pdc=pd[4]))
rows.sort(key=lambda r:(r['kind'],r['date'],r['tm']))
json.dump(rows,open(sys.argv[1],'w'),indent=0)
for k in ('SQUEEZE','FLAG'):
    rr=[r for r in rows if r['kind']==k]; w=sum(r['worked'] for r in rr)
    print(k,len(rr),'worked',w)
    for r in rr: print(' ',r['date'],r['sym'],r['tm'],r['entry'],'vw',r['vwap'],r['levels'],'exit',r['exit'],r['exit_tm'],r['pnl_pct'],'%','bestR',r['best_r'],'W' if r['worked'] else 'F')
