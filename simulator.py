import random
import csv
import statistics
from collections import defaultdict

N, Q, SEED = 1400, 16950, 69
DURATION, PERIOD, TIMEOUT = 600, 20, 2000

def prefix(a,b):
    return next((i for i in range(8) if a[i]!=b[i]),8)

def tables(ids, active):
    buckets = defaultdict(list)
    for v in sorted(active):
        for i in range(8):
            buckets[ids[v][:i+1]].append(v)
    out = {}
    for u in active:
        row = {}
        for i in range(8):
            for d in '0123456789abcdef':
                if d == ids[u][i]:
                    continue
                candidates = buckets.get(ids[u][:i]+d, [])
                if candidates:
                    row[i,d] = min(candidates,key=lambda v: abs(u-v))
        out[u] = row
    return out

def run(scenario, algorithm):
    rng = random.Random(SEED)
    ids = [f'{x:08x}' for x in rng.sample(range(2**32),N)]
    active = set(range(N))
    graph = [set() for _ in range(N)]
    for u in range(N):
        for v in [(u+1)%N, (u+7)%N, rng.randrange(N), rng.randrange(N)]:
            if u!=v:
                graph[u].add(v); graph[v].add(u)
    routing = tables(ids,active) if algorithm=='Tapestry' else None
    workload = [(rng.randrange(N),rng.randrange(N)) for _ in range(Q)]
    failure_rng = random.Random(SEED+1)
    rows=[]
    previous=-1
    maintenance=0
    for j,(source,target) in enumerate(workload):
        t=j*DURATION/Q
        epoch=int(t//PERIOD)
        if epoch!=previous:
            previous=epoch
            if scenario=='churn':
                active=set(range(N))-set(failure_rng.sample(range(N),98))
            elif scenario=='mass' and epoch==15:
                active-=set(failure_rng.sample(range(N),98))
            if algorithm=='Tapestry' and epoch%2==0 and scenario!='stable':
                new=tables(ids,active)
                maintenance=sum(2*len(r) for r in new.values())
                routing=new
            elif algorithm=='Ping-pong' and scenario!='stable':
                maintenance=sum(2*len(graph[u]) for u in active)
            else:
                maintenance=0
        if source not in active:
            source=min(active,key=lambda u: (u-source)%N)
        if target not in active:
            target=min(active,key=lambda u: (int(ids[u],16)^int(ids[target],16)))
        u=source; hops=0; messages=0; latency=0; visited={u}
        search_rng=random.Random(SEED+j)
        if algorithm=='Tapestry':
            while u!=target and hops<32 and latency<TIMEOUT:
                p=prefix(ids[u],ids[target])
                v=routing.get(u,{}).get((p,ids[target][p]))
                if v is None or v in visited: break
                messages+=1
                if v not in active:
                    latency+=100; break
                latency+=5+abs(u-v)%16
                hops+=1; visited.add(v); u=v
        else:
            # Sequential ping/pong exploration of an undirected neighbor graph.
            stack=[u]
            while u!=target and stack and latency<TIMEOUT:
                candidates=sorted(graph[u]-visited)
                if candidates:
                    v=search_rng.choice(candidates); visited.add(v); messages+=1
                    if v not in active:
                        latency+=100; continue
                    stack.append(v)
                else:
                    stack.pop()
                    if not stack: break
                    v=stack[-1]; messages+=1
                latency+=5+abs(u-v)%16; hops+=1; u=v
        success=int(u==target and 2*latency<=TIMEOUT)
        state=(sum(map(len,routing.values()))/len(routing) if algorithm=='Tapestry' else sum(map(len,graph))/N) if j==0 or epoch!=int((j-1)*DURATION/Q//PERIOD) else rows[-1][8]
        rows.append((scenario,algorithm,round(t,3),success,hops,2*latency,messages+hops,state if False else maintenance/(len(active)*PERIOD),state))
    return rows

if __name__=='__main__':
    with open('results.csv','w',newline='') as f:
        w=csv.writer(f)
        w.writerow(['scenario','algorithm','time','success','hops','latency_ms','messages','maintenance_per_node_s','state'])
        for scenario in ['stable','churn','mass']:
            for algorithm in ['Tapestry','Ping-pong']:
                rows=run(scenario,algorithm)
                w.writerows(rows)
                print(scenario,algorithm,len(rows),statistics.mean(r[3] for r in rows),flush=True)
