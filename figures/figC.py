import pandas as pd, numpy as np, matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from style import *
CC={'legitimate':'#0072B2','spam':'0.62','phishing':'#D55E00'}
# ---- F09 era x class
tr=pd.read_parquet('data/prepared_v6own/train.parquet  # rebuild with notebooks 01 and 01b')
tr['src']=tr.source.replace({'phishfuzzer_seen_variant':'PhishFuzzer','phishfuzzer_unseen_seed':'PhishFuzzer','phishfuzzer_unseen_variant':'PhishFuzzer'})
ct=pd.crosstab(tr.src,tr.label)
era={'ling':(2000,2000.9,'Ling-Spam'),'enron':(1999,2005,'Enron'),'spamassassin':(2002,2005,'SpamAssassin'),'nigerian_fraud':(1998,2007,'Nigerian Fraud'),
     'ceas_08':(2008,2008.9,'CEAS 2008'),'nazario':(2005,2022,'Nazario (train part)'),'phishing_pot':(2022,2025,'phishing_pot'),'PhishFuzzer':(2025,2025.9,'PhishFuzzer (LLM)'),'own_mail':(2020,2026,'Own Gmail')}
order=['nigerian_fraud','enron','ling','spamassassin','ceas_08','nazario','phishing_pot','PhishFuzzer','own_mail']
fig,ax=plt.subplots(1,2,figsize=(C2,2.5),gridspec_kw=dict(width_ratios=[1.35,1]),sharey=True)
for i,k in enumerate(order):
    a0,a1,nm=era[k]; labs=[c for c in ['legitimate','spam','phishing'] if ct.loc[k].get(c,0)>0]; h=0.7/len(labs)
    for j,c in enumerate(labs): ax[0].barh(i-0.35+h*(j+0.5),a1-a0,left=a0,height=h*0.92,color=CC[c])
    if k in('PhishFuzzer','own_mail'): ax[0].text(a0-0.4,i,'added in v6/v6own' if k=='PhishFuzzer' else 'added in v6own',ha='right',va='center',fontsize=7,color='0.35',style='italic')
    left=0
    for c in ['legitimate','spam','phishing']:
        v=ct.loc[k].get(c,0); ax[1].barh(i,v,left=left,color=CC[c],height=0.6); left+=v
    ax[1].text(left+250,i,f'{left:,}',va='center',fontsize=7)
ax[0].set_yticks(range(len(order)),[era[k][2] for k in order]); ax[0].invert_yaxis(); ax[0].set_xlim(1996,2027); ax[0].set_xlabel('Collection period (approx.)')
ax[0].axvspan(2019.5,2027,color='0.93',zorder=0); ax[0].text(2023.2,-0.75,'modern era',ha='center',fontsize=7,color='0.4')
ax[0].set_title('(a) When each source was collected, by class',loc='left'); ax[1].set_title('(b) Training emails in v6own',loc='left'); ax[1].set_xlabel('Emails'); ax[1].set_xlim(0,24000)
from matplotlib.patches import Patch
fig.legend(handles=[Patch(color=CC[c],label=c.capitalize()) for c in CC],ncol=3,frameon=False,loc='upper center',bbox_to_anchor=(0.5,1.06))
fig.tight_layout(); save(fig,'Fig09_data_era_by_class')
# ---- F10 preprocessing funnel
st=[('Loaded (Kaggle CSV + phishing_pot)',39595,37994,17761),('Cleaned, filtered, gambling relabelled',39393,39186,14896),('Exact duplicates removed',38708,32944,12075),
    ('Near-duplicates removed (MinHash ≥ 0.9)',37676,27543,9733),('English only',37438,26829,7260)]
fig,ax=plt.subplots(figsize=(C1,2.2))
for i,(nm,l,s,p) in enumerate(st):
    tot=l+s+p; left=0
    for v,c in zip([l,s,p],['legitimate','spam','phishing']): ax.barh(i,v,left=left,color=CC[c],height=0.62); left+=v
    ax.text(tot+800,i,f'{tot:,}',va='center',fontsize=7)
    if i: ax.text(tot+800,i-0.5,f'−{(st[i-1][1]+st[i-1][2]+st[i-1][3])-tot:,}',va='center',fontsize=7,color='0.45')
ax.set_yticks(range(len(st)),[s[0] for s in st],fontsize=7); ax.invert_yaxis(); ax.set_xlim(0,112000); ax.set_xlabel('Emails')
ax.legend(handles=[Patch(color=CC[c],label=c.capitalize()) for c in CC],frameon=False,fontsize=7,loc='lower center',ncol=3,bbox_to_anchor=(0.4,1.0))
save(fig,'Fig10_preprocessing_funnel')
# ---- F01 architecture
fig,ax=plt.subplots(figsize=(C2,3.0)); ax.set_xlim(0,100); ax.set_ylim(0,42); ax.axis('off')
def box(x,y,w,h,title,lines,fc,ec='0.35'):
    ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.4,rounding_size=1.2',fc=fc,ec=ec,lw=0.7))
    ax.text(x+w/2,y+h-1.6,title,ha='center',va='top',fontsize=7,fontweight='bold')
    ax.text(x+w/2,y+h-4.6,'\n'.join(lines),ha='center',va='top',fontsize=7,linespacing=1.35)
def arr(x0,y0,x1,y1,ls='-'): ax.add_patch(FancyArrowPatch((x0,y0),(x1,y1),arrowstyle='-|>',mutation_scale=7,lw=0.8,color='0.3',ls=ls))
box(0.5,24,17,17,'Data sources',['Public corpora (7):','CEAS, Enron, SpamAssassin,','Ling-Spam, Nazario,','Nigerian Fraud, phishing_pot','','PhishFuzzer (LLM variants)','Own Gmail (consented)'],'#EAF2FA')
box(0.5,1,17,19,'On-device step',['Own mail processed locally','• Gmail labels → class','• PII masking (names, phone,','  PAN, Aadhaar, URLs)','• sender hash as group id','Raw mail never uploaded'],'#FFF4E5')
box(21,24,18,17,'Preprocessing',['MIME/QP decoding, HTML → text','Type tokens: <URL>, <EMAIL>,','<MONEY>, <YEAR>, …','Fingerprint removal','Gambling ads → spam','English filter'],'#EEF6EE')
box(21,1,18,19,'Leakage control',['Exact + MinHash (J≥0.9) dedup','Seed-group split (PhishFuzzer)','Sender-grouped split (own mail)','Guard: drop train ≈ test','Frozen 10,730-row test set','Source-fingerprint probe'],'#EEF6EE')
box(43,13,22,28,'Classifier',['DeBERTa-v3-base (184M)','Input: subject + body','Head 384 + tail 126 tokens','','Class-weighted cross-entropy','AdamW 2e-5, 5 epochs, fp16','2× T4, batch 16','','Softmax → legit / spam / phishing'],'#F3EEF8')
box(43,1,22,9,'Seed ensemble',['Seeds 42, 123, 2026','Average class probabilities'],'#F3EEF8')
box(69,13,30.5,28,'Evaluation (never trained on)',['In-distribution test (10,730)','PhishFuzzer held-out groups (4,055)','Real Gmail, 87 unseen senders (863)','Nazario 2023–25 phishing (1,054)','IWSPA-AP synthetic (4,420)','IWSPA-AP adversarial (269)','','Macro-F1 · FPR · recall · ROC-AUC · AP','ECE · per-sender FPR · bootstrap CIs'],'#FDECEC')
box(69,1,30.5,9,'Data versions (ablation)',['v5: public corpora  →  v6: + PhishFuzzer','→  v6own: + real Gmail'],'#F5F5F5')
arr(17.9,32,20.6,32); arr(9,20.4,9,23.6); arr(30,23.6,30,20.4); arr(39.4,10,42.6,24); arr(54,12.6,54,10.4); arr(65.4,27,68.6,27); arr(65.4,8.5,68.6,15)
ax.text(10.2,21.2,'masked text only',fontsize=7,color='0.4',ha='left')
save(fig,'Fig01_architecture')
