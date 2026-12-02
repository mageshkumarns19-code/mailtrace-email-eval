import json, numpy as np, matplotlib.pyplot as plt
from style import *
J=json.load(open('out/ablation_ci.json')); show=['v5','v6','s42','ens']
lab=['v5\npublic corpora','v6\n+PhishFuzzer','v6own (seed 42)\n+real mail','v6own\nensemble']
fig,ax=plt.subplots(figsize=(C1,2.3)); x=np.arange(4); w=0.36
for k,(key,c,nm) in enumerate([('PF FPR','0.65','PhishFuzzer held-out (synthetic, n=318)'),('Gmail FPR','#0072B2','Real Gmail held-out (n=863, 87 senders)')]):
    v=np.array([J[r][key][0] for r in show])*100; lo=np.array([J[r][key][1] for r in show])*100; hi=np.array([J[r][key][2] for r in show])*100
    ax.bar(x+(k-0.5)*w,v,w,color=c,label=nm,yerr=[v-lo,hi-v],capsize=2,error_kw=dict(lw=0.7))
    for xi,vi,h in zip(x,v,hi): ax.text(xi+(k-0.5)*w,h+1.5,f'{vi:.1f}',ha='center',fontsize=7)
ax.set_xticks(x,lab,fontsize=7); ax.set_ylabel('Legitimate emails flagged (%)'); ax.set_ylim(0,108)
ax.legend(frameon=False,fontsize=7,loc='lower center',bbox_to_anchor=(0.5,1.0))
save(fig,'Fig07_false_alarms_real_vs_synthetic')
