import pandas as pd, numpy as np, matplotlib.pyplot as plt
from sklearn.metrics import roc_curve, auc, precision_recall_curve, average_precision_score, confusion_matrix
from style import *
U='data/training_history'  # copy the training_history.csv files here
A=pd.read_parquet('all_preds.parquet'); CL=['legitimate','spam','phishing']
P=lambda d:d[['p_legitimate','p_spam','p_phishing']].values
# ---- F02 training curves (validation, per epoch)
H={'v5':f'{U}/02_train_deberta-V3_Results/deberta_seed42','v6':f'{U}/02_train_deberta-V6_Results/deberta_v6_seed42',
   's42':f'{U}/02_train_deberta-V6_Results/deberta_v6own_seed42','s123':f'{U}/02_train_deberta-V7_Results/deberta_v6own_seed123','s2026':f'{U}/02_train_deberta-V8_Results/deberta_v6own_seed2026'}
fig,ax=plt.subplots(1,3,figsize=(C2,2.1))
for k,p in H.items():
    h=pd.read_csv(f'{p}/training_history.csv')
    for a,c,yl in zip(ax,['eval_loss','eval_macro_f1','eval_accuracy'],['Validation loss','Validation macro-F1','Validation accuracy']):
        a.plot(h.epoch,h[c],marker='o',ms=3,color=MC[k],label=ML[k],ls='--' if k in('v5','v6') else '-'); a.set_xlabel('Epoch'); a.set_ylabel(yl); a.set_xticks(range(1,6))
for a,t in zip(ax,'abc'): a.set_title(f'({t})',loc='left')
h_,l_=ax[0].get_legend_handles_labels(); fig.legend(h_,l_,loc='upper center',ncol=5,frameon=False,bbox_to_anchor=(0.5,1.07))
fig.tight_layout(); save(fig,'Fig02_training_curves')
# ---- F03 confusion matrices (ensemble), row-normalised with counts
sets=['test','external_phishfuzzer_heldout','external_iwspa_adversarial']
fig,ax=plt.subplots(1,3,figsize=(C2,2.35))
for a,s,t in zip(ax,sets,'abc'):
    d=A[(A.run=='ens')&(A.set==s)]; y=d.label.map({c:i for i,c in enumerate(CL)}).values; p=P(d).argmax(1)
    labs=[i for i in range(3) if (y==i).any()]
    cm=confusion_matrix(y,p,labels=[0,1,2])[labs]; cmn=cm/cm.sum(1,keepdims=True)
    a.imshow(cmn,cmap='Blues',vmin=0,vmax=1)
    for i in range(cm.shape[0]):
        for j in range(3): a.text(j,i,f'{cmn[i,j]*100:.1f}%\n({cm[i,j]:,})',ha='center',va='center',fontsize=7,color='white' if cmn[i,j]>0.55 else 'black')
    a.set_xticks(range(3),['Legit.','Spam','Phish.']); a.set_yticks(range(len(labs)),[['Legit.','Spam','Phish.'][i] for i in labs])
    a.set_xlabel('Predicted'); a.set_title(f'({t}) {SETN[s]} (n={len(d):,})',loc='left',fontsize=7.5)
    for sp in a.spines.values(): sp.set_visible(False)
ax[0].set_ylabel('True')
fig.tight_layout(); save(fig,'Fig03_confusion_matrices')
# ---- F04 ROC + F06 PR (malicious vs legit; phishing vs rest)
own=lambda r: pd.concat([A[(A.run==r)&(A.set=='external_own_heldout')],A[(A.run==r)&(A.set=='external_nazario_recent')]])
panels=[('test','In-distribution test'),('external_phishfuzzer_heldout','PhishFuzzer held-out'),('external_iwspa_adversarial','IWSPA-AP adversarial'),('mix','Real Gmail legit. + Nazario 2023–25 phish.')]
for kind in ['roc','pr']:
    fig,ax=plt.subplots(1,4,figsize=(C2,2.55))
    for a,(s,ttl),t in zip(ax,panels,'abcd'):
        vals=[]
        for r in ['v5','v6','s42','ens']:
            k=r if r!='s42' else 'v6own'
            d=own(r) if s=='mix' else A[(A.run==r)&(A.set==s)]
            if kind=='roc':
                y=(d.label!='legitimate').astype(int); sc=1-d.p_legitimate
                f,tp,_=roc_curve(y,sc); a.plot(f,tp,color=MC[k],label=ML[k]); vals.append(auc(f,tp))
            else:
                y=(d.label=='phishing').astype(int); sc=d.p_phishing
                pr,rc,_=precision_recall_curve(y,sc); a.plot(rc,pr,color=MC[k],label=ML[k]); vals.append(average_precision_score(y,sc))
        if kind=='roc': a.plot([0,1],[0,1],ls=':',c='0.6',lw=0.8); a.set_xlabel('False positive rate')
        else: a.axhline(y.mean(),ls=':',c='0.6',lw=0.8); a.set_xlabel('Recall (phishing)')
        a.set_title(f'({t}) {ttl}',loc='left',fontsize=7.5); a.set_xlim(-0.01,1.01); a.set_ylim(-0.01,1.02)
        m='AUC' if kind=='roc' else 'AP'
        a.text(0.0,-0.42,f"{m}: v5 {vals[0]:.3f} \u00b7 v6 {vals[1]:.3f}\nv6own {vals[2]:.3f} \u00b7 ens. {vals[3]:.3f}",transform=a.transAxes,fontsize=7,va='top',linespacing=1.4)
    ax[0].set_ylabel('True positive rate' if kind=='roc' else 'Precision (phishing)')
    h,l=ax[0].get_legend_handles_labels(); fig.legend(h,l,ncol=4,frameon=False,loc='upper center',bbox_to_anchor=(0.5,1.07))
    fig.tight_layout(); save(fig,'Fig04_roc_curves' if kind=='roc' else 'Fig06_precision_recall')
