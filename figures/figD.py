import pandas as pd, numpy as np, matplotlib.pyplot as plt
from sklearn.decomposition import PCA; from sklearn.manifold import TSNE; from sklearn.neighbors import NearestNeighbors
from style import *
M=pd.read_parquet('emb_meta.parquet')
G={'Legitimate, 1999–2008 corpora':('#9ECAE9','o'),'Legitimate, real Gmail (unseen senders)':('#08306B','o'),'Legitimate, PhishFuzzer (unseen groups)':('#2CA9B7','o'),
   'Spam, public corpora':('0.6','s'),'Phishing, older corpora':('#FDB863','^'),'Phishing, recent (phishing_pot)':('#E66101','^'),'Phishing, Nazario 2023–25 (unseen)':('#8C2D04','^')}
fig,ax=plt.subplots(1,2,figsize=(C2,3.1)); stats={}
for a,k,t in zip(ax,['v5','v6own'],'ab'):
    E=np.load(f'emb_{k}.npy')[:,:768]; Z=TSNE(2,perplexity=30,init='pca',random_state=0).fit_transform(PCA(50,random_state=0).fit_transform(E))
    for g,(c,mk) in G.items():
        i=M.group==g; a.scatter(Z[i,0],Z[i,1],s=4,c=c,marker=mk,lw=0,alpha=0.85,label=g)
    nn=NearestNeighbors(n_neighbors=11).fit(E); _,I=nn.kneighbors(E); lab=M.label.values
    for g in ['Legitimate, real Gmail (unseen senders)','Legitimate, PhishFuzzer (unseen groups)']:
        idx=np.where(M.group==g)[0]; stats[(k,g)]=np.mean([(lab[I[j,1:]]!='legitimate').mean() for j in idx])
    a.set_title(f"({t}) {'v5 (public corpora only)' if k=='v5' else 'v6own (+PhishFuzzer + real mail)'}",loc='left'); a.set_xticks([]); a.set_yticks([])
    for sp in a.spines.values(): sp.set_visible(True); sp.set_linewidth(0.4); sp.set_color('0.7')
h,l=ax[0].get_legend_handles_labels(); fig.legend(h,l,ncol=4,frameon=False,loc='lower center',bbox_to_anchor=(0.5,-0.08),markerscale=3,fontsize=7,columnspacing=0.8,handletextpad=0.2)
fig.tight_layout(); save(fig,'Fig14_embedding_tsne'); print({f'{k}|{g[:25]}':round(v,3) for (k,g),v in stats.items()})
