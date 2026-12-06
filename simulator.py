import random,csv,statistics
from collections import defaultdict
import json
from pathlib import Path
C=json.loads(Path(__file__).with_name("config.json").read_text())
N,Q=C["nodes"],C["queries"]

def run(scenario,alg):
 r=random.Random(C["seed"]); ids=[f'{x:08x}' for x in r.sample(range(2**32),N)]; graph=[set() for _ in ids]
 for u in range(N):
  for v in [(u+1)%N,(u+7)%N,r.randrange(N),r.randrange(N)]:
   if u!=v: graph[u].add(v);graph[v].add(u)
 active=set(range(N)); work=[(r.randrange(N),r.randrange(N)) for _ in range(Q)]; fail=random.Random(C["failure_seed"]); route={}; last=-1
 def rebuild():
  buckets=defaultdict(list)
  for v in sorted(active):
   for k in range(1,9): buckets[ids[v][:k]].append(v)
  return {u:{(k,d):min(buckets[ids[u][:k]+d],key=lambda v:abs(u-v)) for k in range(8) for d in '0123456789abcdef' if d!=ids[u][k] and ids[u][:k]+d in buckets} for u in active}
 if alg=='Tapestry':route=rebuild()
 for j,(s,target) in enumerate(work):
  t=j*C["duration_s"]/Q; e=int(t//C["epoch_s"])
  if e!=last:
   last=e
   if scenario=='churn' and e>0:active=set(range(N))-set(fail.sample(range(N),C["failed_nodes"]))
   if scenario=='mass' and e==C["mass_epoch"]:active-=set(fail.sample(range(N),C["failed_nodes"]))
   overhead=0
   if alg=='Tapestry' and scenario!='stable' and e%C["repair_epochs"]==0:
    route=rebuild();overhead=2*sum(map(len,route.values()))/(len(active)*C["epoch_s"])
   if alg=='Ping-pong' and scenario!='stable':overhead=2*sum(len(graph[u]) for u in active)/(len(active)*C["epoch_s"])
   state=statistics.mean(map(len,route.values())) if alg=='Tapestry' else statistics.mean(map(len,graph))
   alive=sorted(active)
  if s not in active:s=alive[s%len(alive)]
  if target not in active:target=alive[target%len(alive)]
  u=s;h=m=delay=0;seen={u};stack=[u];rr=random.Random(j+C["seed"])
  while u!=target and delay<C["timeout_ms"]/2:
   if alg=='Tapestry':
    p=next(k for k in range(8) if ids[u][k]!=ids[target][k]);v=route.get(u,{}).get((p,ids[target][p]))
    if v is None or v in seen:break
    m+=1
    if v not in active:delay+=100;break
   else:
    options=sorted(graph[u]-seen)
    if options:
     v=rr.choice(options);seen.add(v);m+=1
     if v not in active:delay+=100;continue
     stack.append(v)
    else:
     stack.pop()
     if not stack:break
     v=stack[-1];m+=1
   delay+=5+abs(u-v)%16;h+=1;seen.add(v);u=v
  ok=int(u==target and 2*delay<=C["timeout_ms"])
  yield [scenario,alg,t,ok,h,2*delay if ok else C["timeout_ms"],m+h if ok else m,overhead,state]
if __name__=='__main__':
 with open('results.csv','w',newline='') as f:
  w=csv.writer(f);w.writerow(['scenario','algorithm','time','success','hops','latency_ms','messages','maintenance','state'])
  for s in ['stable','churn','mass']:
   for a in ['Tapestry','Ping-pong']:
    rows=list(run(s,a));w.writerows(rows);print(s,a,len(rows),statistics.mean(x[3] for x in rows),flush=True)
