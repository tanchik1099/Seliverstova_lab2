import pandas as pd
import matplotlib.pyplot as plt
x=pd.read_csv('results.csv'); x['window']=(x.time//20)*20
metrics=['hops','latency_ms','messages','state','maintenance','success']; y=x[x.success==1]
for m in metrics:
 z=y if m in metrics[:3] else x
 z.groupby(['scenario','algorithm'])[m].mean().unstack().plot.bar(rot=0);plt.ylabel(m);plt.tight_layout();plt.savefig(m+'.png',dpi=150);plt.close()
for m in metrics:
 z=y if m in metrics[:3] else x
 z.groupby(['window','scenario','algorithm'])[m].mean().unstack(['scenario','algorithm']).plot(figsize=(9,4));plt.ylabel(m);plt.tight_layout();plt.savefig(m+'_time.png',dpi=150);plt.close()
y.groupby(['scenario','algorithm'])[['hops','latency_ms','messages']].agg(['mean','std']).to_csv('summary.csv')
for a in x.algorithm.unique():
 z=x[(x.scenario=='mass')&(x.algorithm==a)].groupby('window').success.mean();print(a,z.loc[260:400].to_dict())
