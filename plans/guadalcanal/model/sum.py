import json,glob,sys
import numpy as np
W=[];E=[];fi=[];su=[];r=[];q=[]
for f in sorted(sum((glob.glob(a) for a in sys.argv[1:]),[])):
    j=json.loads(open(f).read().strip().splitlines()[-1]); w,e=j['tickets']; W.append(w);E.append(e); (fi if j['swap']=='1' else su).append(w); (su if j['swap']=='1' else fi).append(e); r.append(j)
    q.append(f"{f[-9:-4]} W{w:>4} E{e:>4} {'W' if w>e else 'E'} | taken {j['taken']} fell/min {j['perMin']} range {j['range'][1]} life {j['life'][1]} shot {j['toFirstShot'][1]} fight {list(j['fight'].values())} stuck {j['stuck'][:2]}")
print('\n'.join(q)); d=np.array(W)-np.array(E); print(f"n {len(W)}  west {np.mean(W):.0f} east {np.mean(E):.0f}  diff {d.mean():+.0f} +- {d.std(ddof=1)/len(d)**.5:.0f}  west wins {(d>0).sum()}  | army A {np.mean(fi):.0f} army B {np.mean(su):.0f} | per min {np.mean([j['perMin'] for j in r]):.1f} range {np.mean([j['range'][1] for j in r]):.0f} life {np.mean([j['life'][1] for j in r]):.0f} first shot {np.mean([j['toFirstShot'][1] for j in r]):.0f} taken {np.mean([j['taken'] for j in r]):.1f} fight", {k:round(np.mean([j['fight'][k] for j in r])) for k in r[0]['fight']})
