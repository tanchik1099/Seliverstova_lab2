import pandas as pd
import matplotlib.pyplot as plt
x=pd.read_csv('results.csv');x['window']=(x.time//20)*20
names={'stable':'Стабильная','churn':'Динамическая','mass':'Массовый отказ'}
metrics={'hops':'Число хопов','latency_ms':'Задержка, мс','messages':'Сообщения на поиск','state':'Записи на узел','maintenance':'Служебные сообщения / узел / с','success':'Доля успешных поисков, %'}
for m,label in metrics.items():
 z=x[x.success==1].copy() if m in ['hops','latency_ms','messages'] else x.copy()
 if m=='success':z[m]*=100
 v=z.groupby(['scenario','algorithm'])[m].mean().unstack().reindex(names).rename(index=names)
 ax=v.plot.bar(rot=0,figsize=(8,3));ax.set(xlabel='',ylabel=label);plt.tight_layout();plt.savefig(m+'.png',dpi=150);plt.close()
 ax=z.groupby(['window','scenario','algorithm'])[m].mean().unstack(['scenario','algorithm']).rename(columns=names,level=0).plot(figsize=(8,3));ax.set(xlabel='Время, с',ylabel=label);ax.legend(fontsize=7,ncol=2);plt.tight_layout();plt.savefig(m+'_time.png',dpi=150);plt.close()
for s,label in names.items():
 fig,ax=plt.subplots(figsize=(8,2.4));ax.boxplot([x[(x.scenario==s)&(x.algorithm==a)&(x.success==1)].hops for a in ['Tapestry','Ping-pong']],labels=['Tapestry','Ping-pong']);ax.set_ylabel('Число хопов');ax.set_title(label);fig.tight_layout();fig.savefig('box_'+s+'.png',dpi=150);plt.close(fig)
rec=[]
for s in ['churn','mass']:
 for a in ['Tapestry','Ping-pong']:
  w=x[(x.scenario==s)&(x.algorithm==a)].groupby('window').success.mean();start=20 if s=='churn' else 300;base=w.loc[w.index<start].mean();after=w.loc[start:];r=next((int(k-start) for k,v in after.items() if v>=base-.05),None);rec.append((s,a,base,r))
  plt.plot(w.index,w*100,label=a);plt.axhline((base-.05)*100,linestyle=':',alpha=.5)
  if a=='Ping-pong':
   plt.axvline(start,linestyle='--');plt.xlabel('Время, с');plt.ylabel('Успех, %');plt.legend();plt.tight_layout();plt.savefig('recovery_'+s+'.png',dpi=150);plt.close()
pd.DataFrame(rec,columns=['scenario','algorithm','baseline','recovery_s']).to_csv('recovery.csv',index=False)
