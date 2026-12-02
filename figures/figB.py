import pandas as pd, numpy as np, matplotlib.pyplot as plt
from style import *
A=pd.read_parquet('all_preds.parquet'); rng=np.random.default_rng(0)
snd=pd.read_parquet('PRIVATE_own_heldout_senders.parquet  # private: not released')[['id','sender']]
pred=lambda d:d[['p_legitimate','p_spam','p_phishing']].values.argmax(1)
def get(r,s): return A[(A.run==r)&(A.set==s)]
# ---- F07 FPR with 95% CI: PhishFuzzer legit (email bootstrap) and own (sender bootstrap)
def ci_email(fa,B=2000): b=[rng.choice(fa,len(fa)).mean() for _ in range(B)]; return np.percentile(b,[2.5,97.5])
def ci_sender(d,B=2000):
    d=d.merge(snd,on='id'); g=d.groupby('sender')['fa'].agg(['sum','count']); idx=np.arange(len(g)); S=g['sum'].values; N=g['count'].values
    b=[]; 
    for _ in range(B): k=rng.choice(idx,len(idx)); b.append(S[k].sum()/N[k].sum())
    return np.percentile(b,[2.5,97.5])
rows=[]
for r in ['v5','v6','s42','s123','s2026','ens']:
    pf=get(r,'external_phishfuzzer_heldout'); pf=pf[pf.label=='legitimate']; fa=(pred(pf)!=0).astype(float)
    o=get(r,'external_own_heldout').copy(); o['fa']=(pred(o)!=0).astype(float)
    rows.append(dict(run=r,pf=fa.mean(),pf_lo=ci_email(fa)[0],pf_hi=ci_email(fa)[1],own=o.fa.mean(),own_lo=ci_sender(o)[0],own_hi=ci_sender(o)[1]))
R=pd.DataFrame(rows).set_index('run'); R.to_csv('out/fpr_ci.csv'); print(R.round(3))
show=['v5','v6','s42','ens']; lab=['v5\npublic corpora','v6\n+PhishFuzzer','v6own (seed 42)\n+real mail','v6own\nensemble']
fig,ax=plt.subplots(figsize=(C1,2.3)); x=np.arange(4); w=0.36
for k,(col,c,nm) in enumerate([('pf','0.65','PhishFuzzer held-out (synthetic, n=318)'),('own','#0072B2','Real Gmail held-out (n=863, 87 senders)')]):
    v=R.loc[show,col]*100; lo=v-R.loc[show,col+'_lo']*100; hi=R.loc[show,col+'_hi']*100-v
    ax.bar(x+(k-0.5)*w,v,w,color=c,label=nm,yerr=[lo,hi],capsize=2,error_kw=dict(lw=0.7))
    for xi,vi,h in zip(x,v,hi): ax.text(xi+(k-0.5)*w,vi+h+1.5,f'{vi:.1f}',ha='center',fontsize=7)
ax.set_xticks(x,lab,fontsize=7); ax.set_ylabel('Legitimate emails flagged (%)'); ax.set_ylim(0,108); ax.legend(frameon=False,fontsize=7,loc='lower center',bbox_to_anchor=(0.5,1.0),ncol=1)
save(fig,'Fig07_false_alarms_real_vs_synthetic')
# ---- F08 seed variability
from sklearn.metrics import f1_score, roc_auc_score
mets=[('external_phishfuzzer_heldout','mf1','PhishFuzzer\nmacro-F1'),('external_phishfuzzer_heldout','auc','PhishFuzzer\nROC-AUC'),('external_own_heldout','tnr','Real Gmail\n1 − FPR'),
      ('external_nazario_recent','rec','Nazario 23–25\nphish. recall'),('external_iwspa_synthetic','mrec','IWSPA synth.\nmal. recall'),('external_iwspa_adversarial','mf1','IWSPA adv.\nmacro-F1'),('test','mf1','In-dist. test\nmacro-F1')]
def metric(d,m):
    y=d.label.map({'legitimate':0,'spam':1,'phishing':2}).values; p=pred(d)
    if m=='mf1': return f1_score(y,p,average='macro',labels=sorted(set(y)))
    if m=='auc': return roc_auc_score(y!=0,1-d.p_legitimate)
    if m=='tnr': return (p==0).mean()
    if m=='rec': return (p==2).mean()
    if m=='mrec': return (p!=0).mean()
fig,ax=plt.subplots(figsize=(C2,2.2)); vals={}
for i,(s,m,nm) in enumerate(mets):
    sv=[metric(get(r,s),m) for r in ['s42','s123','s2026']]; e=metric(get('ens',s),m); vals[nm]=sv+[e]
    ax.scatter([i-0.12]*3,sv,s=16,color=[MC['s42'],MC['s123'],MC['s2026']],zorder=3)
    ax.errorbar(i-0.12,np.mean(sv),yerr=np.std(sv,ddof=1),fmt='_',color='k',ms=10,capsize=3,lw=0.8)
    ax.scatter(i+0.14,e,marker='D',s=20,color=MC['ens'],zorder=3)
ax.set_xticks(range(len(mets)),[m[2] for m in mets],fontsize=7); ax.set_ylabel('Score'); ax.set_ylim(0.55,1.01); ax.grid(axis='y',lw=0.3,alpha=0.5)
from matplotlib.lines import Line2D
hs=[Line2D([],[],marker='o',ls='',color=MC[k],label=ML[k]) for k in ['s42','s123','s2026']]+[Line2D([],[],marker='_',ls='',color='k',ms=10,label='Mean ± sd'),Line2D([],[],marker='D',ls='',color=MC['ens'],label='Ensemble')]
ax.legend(handles=hs,ncol=5,frameon=False,loc='lower center',bbox_to_anchor=(0.5,1.0),fontsize=7)
save(fig,'Fig08_seed_variability'); pd.DataFrame(vals,index=['s42','s123','s2026','ens']).T.to_csv('out/seed_metrics.csv')
# ---- F11 p(legit) distributions for real legitimate mail + PhishFuzzer legit
fig,ax=plt.subplots(1,2,figsize=(C2,2.1),sharey=True)
for a,s,t,ttl in [(ax[0],'external_own_heldout','a','Real Gmail held-out (863 legitimate)'),(ax[1],'external_phishfuzzer_heldout','b','PhishFuzzer held-out (318 legitimate)')]:
    data=[]; 
    for r in ['v5','v6','s42','ens']:
        d=get(r,s); d=d[d.label=='legitimate']; data.append(d.p_legitimate.values)
    parts=a.violinplot(data,showmedians=False,showextrema=False,widths=0.8,bw_method=0.15)
    for pc,r in zip(parts['bodies'],['v5','v6','v6own','ens']): pc.set_facecolor(MC[r]); pc.set_alpha(0.55); pc.set_edgecolor(MC[r])
    for i,dd in enumerate(data): a.scatter(i+1,np.median(dd),color='k',s=10,zorder=3)
    nm=['v5','v6','v6own\n(seed 42)','v6own\nensemble']; a.axhline(0.5,ls=':',c='0.5',lw=0.7); a.set_xticks([1,2,3,4],[f'{n}\nmedian {np.median(dd):.2f}' for n,dd in zip(nm,data)]); a.set_title(f'({t}) {ttl}',loc='left')
ax[0].set_ylabel('Predicted p(legitimate)'); ax[0].text(0.55,0.53,'decision boundary',fontsize=7,color='0.4')
fig.tight_layout(); save(fig,'Fig11_confidence_on_legitimate')
# ---- F12 calibration (ensemble vs v5), predicted-class confidence
def rel(d,B=10):
    P=d[['p_legitimate','p_spam','p_phishing']].values; y=d.label.map({'legitimate':0,'spam':1,'phishing':2}).values
    conf=P.max(1); acc=(P.argmax(1)==y); bins=np.linspace(0,1,B+1); idx=np.clip(np.digitize(conf,bins)-1,0,B-1)
    ece=sum(abs(acc[idx==b].mean()-conf[idx==b].mean())*(idx==b).mean() for b in range(B) if (idx==b).any())
    xs=[conf[idx==b].mean() for b in range(B) if (idx==b).sum()>=5]; ys=[acc[idx==b].mean() for b in range(B) if (idx==b).sum()>=5]; return xs,ys,ece
fig,ax=plt.subplots(1,3,figsize=(C2,2.55),sharey=True)
for a,s,t in zip(ax,['test','external_phishfuzzer_heldout','external_iwspa_adversarial'],'abc'):
    a.plot([0,1],[0,1],ls=':',c='0.6',lw=0.8); E=[]
    for r in ['v5','v6','s42','ens']:
        k=r if r!='s42' else 'v6own'; xs,ys,e=rel(get(r,s)); a.plot(xs,ys,marker='o',ms=2.5,color=MC[k],label=ML[k]); E.append(e)
    a.set_xlabel('Confidence'); a.set_title(f'({t}) {SETN[s]}',loc='left'); a.set_xlim(0.3,1.01)
    a.text(0.0,-0.36,f"ECE: v5 {E[0]:.3f} \u00b7 v6 {E[1]:.3f}\nv6own {E[2]:.3f} \u00b7 ens. {E[3]:.3f}",transform=a.transAxes,fontsize=7,va='top',linespacing=1.4)
ax[0].set_ylabel('Accuracy'); h,l=ax[0].get_legend_handles_labels(); fig.legend(h,l,ncol=4,frameon=False,loc='upper center',bbox_to_anchor=(0.5,1.07))
fig.tight_layout(); save(fig,'Fig12_calibration')
# ---- F13 threshold trade-off
fig,ax=plt.subplots(figsize=(C1,2.4))
ths=np.r_[0.02,0.05,np.arange(0.1,0.96,0.05),0.98,0.99]
for r in ['v5','v6','s42','ens']:
    o=get(r,'external_own_heldout'); n=get(r,'external_nazario_recent')
    fx=[((1-o.p_legitimate)>t).mean()*100 for t in ths]; ry=[((1-n.p_legitimate)>t).mean()*100 for t in ths]
    c=MC[r if r!='s42' else 'v6own']; ax.plot(fx,ry,color=c,marker='.',ms=3,label=ML[r if r!='s42' else 'v6own'])
    i=list(np.round(ths,2)).index(0.5); ax.scatter(fx[i],ry[i],s=30,facecolor='white',edgecolor=c,zorder=4,lw=1.2)
ax.set_xscale('symlog',linthresh=1); ax.set_xticks([0,1,2,5,10,20,50,100],['0','1','2','5','10','20','50','100'])
ax.set_xlabel('Real Gmail legitimate emails flagged (%)'); ax.set_ylabel('Nazario 2023–25 phishing caught (%)')
ax.legend(frameon=False,fontsize=7,loc='lower right'); ax.text(0.08,75,'○ = default threshold 0.5',fontsize=7,color='0.35'); ax.set_ylim(50,101); ax.grid(lw=0.3,alpha=0.5)
save(fig,'Fig13_threshold_tradeoff')
# ---- F15 per-sender FPR
fig,ax=plt.subplots(1,2,figsize=(C2,2.2),gridspec_kw=dict(width_ratios=[1.3,1]))
D={}
for r in ['v5','v6','s42','ens']:
    o=get(r,'external_own_heldout').merge(snd,on='id'); o['fa']=pred(o)!=0; D[r]=o.groupby('sender').fa.agg(['mean','count'])
for r in ['v5','v6','s42','ens']:
    v=np.sort(D[r]['mean'].values*100); ax[0].step(np.r_[0,v],np.r_[0,np.arange(1,len(v)+1)/len(v)]*100,where='post',color=MC[r if r!='s42' else 'v6own'],label=ML[r if r!='s42' else 'v6own'])
ax[0].set_xlabel('False-alarm rate of a sender (%)'); ax[0].set_ylabel('Senders at or below this rate (%)'); ax[0].legend(frameon=False,fontsize=7,loc='center left',bbox_to_anchor=(0.18,0.58)); ax[0].set_title('(a) Cumulative distribution over 87 unseen senders',loc='left')
e=D['ens'].sort_values('count',ascending=False).head(20)
ax[1].bar(range(len(e)),e['count'],color='0.82',label='Emails from sender'); ax[1].bar(range(len(e)),e['count']*e['mean'],color=MC['ens'],label='Flagged by ensemble')
ax[1].set_xticks(range(len(e)),[f'S{i+1}' for i in range(len(e))],rotation=90,fontsize=7); ax[1].set_ylabel('Emails'); ax[1].legend(frameon=False,fontsize=7); ax[1].set_title('(b) 20 largest senders (anonymised)',loc='left')
fig.tight_layout(); save(fig,'Fig15_per_sender_false_alarms')
print({r:(D[r]['mean']>0).sum() for r in D}, {r:round(D[r]['mean'].mean(),3) for r in D})
