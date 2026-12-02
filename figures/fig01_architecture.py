import matplotlib as mpl, matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Circle
mpl.rcParams.update({'font.family':'sans-serif','font.sans-serif':['Liberation Sans','Arial','DejaVu Sans'],'pdf.fonttype':42,'ps.fonttype':42,'svg.fonttype':'none'})
W,H=7.48,3.00
fig=plt.figure(figsize=(W,H)); ax=fig.add_axes([0,0,1,1]); ax.set_xlim(0,W); ax.set_ylim(0,H); ax.axis('off')
INK='#222222'; GREY='#555555'
# Okabe-Ito based light fills + matching edge
ST=[('#E8F1FA','#0072B2'),('#E9F5EF','#009E73'),('#E9F5EF','#009E73'),('#F1ECF7','#7B4FA0'),('#FCEDE6','#D55E00')]
gap,x0=0.18,0.06; bw=(W-2*x0-4*gap)/5; top,bh=H-0.06,1.30
cols=[x0+i*(bw+gap) for i in range(5)]
boxes=[]
def rbox(x,y,w,h,fc,ec,ls='-',lw=0.9):
    p=FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0,rounding_size=0.06',fc=fc,ec=ec,lw=lw,ls=ls); ax.add_patch(p); return p
def write(x,y,lines,size=6.45,w=None,**kw):
    t=ax.text(x,y,'\n'.join(lines),ha='center',va='top',fontsize=size,color=INK,linespacing=1.42,**kw); boxes.append((t,w,x)); return t
def head(i,x,y,title):
    c=ST[i][1]; ax.add_patch(Circle((x+0.16,y-0.17),0.095,fc=c,ec='none')); ax.text(x+0.16,y-0.172,str(i+1),ha='center',va='center',fontsize=6.8,color='white',fontweight='bold')
    ax.text(x+0.30,y-0.17,title,ha='left',va='center',fontsize=8.4,fontweight='bold',color=INK)
    ax.plot([x+0.08,x+bw-0.08],[y-0.33,y-0.33],color=c,lw=0.6)
S=[('Data acquisition',['Public corpora (7)','PhishFuzzer (LLM)','Own Gmail\u2020']),
   ('Preprocessing',['Decoding','Type tokens','Fingerprint removal']),
   ('Leakage control',['Near-duplicate removal','Grouped splits','Train \u2248 test guard']),
   ('Classification',['DeBERTa-v3-base','3 seeds','Probability ensemble']),
   ('Evaluation',['6 held-out sets','incl. real Gmail','(unseen senders)'])]
for i,(t,lines) in enumerate(S):
    x=cols[i]; rbox(x,top-bh,bw,bh,*ST[i]); head(i,x,top,t); write(x+bw/2,top-0.52,lines,size=8.2,w=bw)
# arrows between stages
ym=top-bh/2
for i in range(4):
    ax.add_patch(FancyArrowPatch((cols[i]+bw+0.02,ym),(cols[i+1]-0.02,ym),arrowstyle='-|>',mutation_scale=8,lw=1.0,color=GREY))
# ---- bottom row
by,bh2=0.06,0.98
# privacy boundary under col 1
rbox(cols[0],by,bw,bh2,'#FFF7E6','#E69F00',ls=(0,(3,2)),lw=0.9)
ax.text(cols[0]+bw/2,by+bh2-0.12,'On-device step†',ha='center',va='top',fontsize=8.0,fontweight='bold',color=INK)
write(cols[0]+bw/2,by+bh2-0.36,['PII masking','Raw mail stays local'],size=7.8,w=bw)
ax.add_patch(FancyArrowPatch((cols[0]+bw/2,by+bh2+0.02),(cols[0]+bw/2,top-bh-0.02),arrowstyle='-|>',mutation_scale=8,lw=1.0,color='#E69F00'))
ax.text(cols[0]+bw/2+0.06,(by+bh2+top-bh)/2,'masked text',ha='left',va='center',fontsize=7.0,color='#8A5A00',style='italic')
# ablation band under cols 2-4
ax0=cols[1]; aw=cols[3]+bw-cols[1]
rbox(ax0,by,aw,bh2,'#F4F4F4','#888888',lw=0.8)
ax.text(ax0+aw/2,by+bh2-0.12,'Training-data ablation',ha='center',va='top',fontsize=8.0,fontweight='bold',color=INK)
vx=[ax0+0.22, ax0+aw/2-0.62, ax0+aw-1.46]; vw=1.24
V=[('v5','Public corpora'),('v6','+ PhishFuzzer'),('v6own','+ real Gmail\u2020')]
for k,(nm,d) in enumerate(V):
    xx=ax0+0.12+k*(aw-0.24)/3+0.06; ww=(aw-0.24)/3-0.12
    rbox(xx,by+0.12,ww,0.50,'white','#7B4FA0' if k==2 else '#999999',lw=0.8)
    ax.text(xx+ww/2,by+0.55,nm,ha='center',va='top',fontsize=8.0,fontweight='bold',color='#7B4FA0' if k==2 else INK)
    write(xx+ww/2,by+0.36,[d],size=7.6,w=ww)
    if k<2: ax.add_patch(FancyArrowPatch((xx+ww+0.01,by+0.37),(xx+ww+0.11,by+0.37),arrowstyle='-|>',mutation_scale=6,lw=0.8,color=GREY))
for j in (1,2,3):
    xc=cols[j]+bw/2
    ax.add_patch(FancyArrowPatch((xc,by+bh2+0.02),(xc,top-bh-0.02),arrowstyle='-|>',mutation_scale=7,lw=0.9,color='#7B4FA0',ls=(0,(3,2))))
ax.text(cols[2]+bw/2,(by+bh2+top-bh)/2,'each version passes through steps 2\u20134',ha='center',va='center',fontsize=7.0,color='#5A3A78',style='italic',bbox=dict(fc='white',ec='none',pad=1.5))
# metrics under col 5
rbox(cols[4],by,bw,bh2,'#FCEDE6','#D55E00',lw=0.9)
ax.text(cols[4]+bw/2,by+bh2-0.12,'Measures',ha='center',va='top',fontsize=8.0,fontweight='bold',color=INK)
write(cols[4]+bw/2,by+bh2-0.36,['F1, FPR, AUC','95% CIs'],size=7.8,w=bw)
ax.add_patch(FancyArrowPatch((cols[4]+bw/2,top-bh-0.02),(cols[4]+bw/2,by+bh2+0.02),arrowstyle='-|>',mutation_scale=8,lw=1.0,color='#D55E00'))
# ---- overflow check
fig.canvas.draw(); r=fig.canvas.get_renderer(); bad=0
for t,w,x in boxes:
    bb=t.get_window_extent(r).transformed(ax.transData.inverted())
    if w and bb.width>w-0.08: print('OVERFLOW',repr(t.get_text()[:40]),round(bb.width,3),'>',w-0.08); bad+=1
print('overflow checks failed:',bad)
for ext,kw in [('pdf',{}),('eps',{}),('svg',{}),('png',{'dpi':600}),('tiff',{'dpi':1000,'pil_kwargs':{'compression':'tiff_lzw'}})]:
    fig.savefig(f'Figure_1_architecture_simple.{ext}',**kw)
print('saved')
