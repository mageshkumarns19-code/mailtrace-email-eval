import json, numpy as np, matplotlib.pyplot as plt, textwrap
from matplotlib import cm, colors
from style import *
R=json.load(open('ig.json')); cmap=plt.get_cmap('RdBu_r')
fig=plt.figure(figsize=(C2,4.4)); ax=fig.add_axes([0,0,1,1]); ax.axis('off'); y=0.98
for r in R:
    W=[(w,a) for w,a in r['words'] if w not in ('[CLS]','[SEP]')]; mx=np.percentile([abs(a) for _,a in W],97) or 1
    p=r['probs']; pred=['legitimate','spam','phishing'][int(np.argmax(p))]
    ax.text(0.01,y,f"({r['tag']}) {r['desc']} — model {r['model']}: predicted {pred} (p_legit {p[0]:.2f}, p_spam {p[1]:.2f}, p_phish {p[2]:.2f})",fontsize=7,fontweight='bold',va='top',transform=ax.transAxes)
    y-=0.035; x=0.01
    rend=fig.canvas.get_renderer()
    for w,a in W[:95]:
        w=w.replace('[SUBJECT]','SUBJECT:').replace('[BODY]','| BODY:').replace('$','\\$')
        t=ax.text(x,y,w,fontsize=7,va='top',transform=ax.transAxes,bbox=dict(boxstyle='square,pad=0.12',fc=cmap(float(np.clip(0.5+0.5*a/mx,0,1))),ec='none'))
        bb=t.get_window_extent(renderer=rend).transformed(ax.transAxes.inverted()); x+=bb.width+0.006
        if x>0.96: t.remove(); y-=0.031; x=0.01; t=ax.text(x,y,w,fontsize=7,va='top',transform=ax.transAxes,bbox=dict(boxstyle='square,pad=0.12',fc=cmap(float(np.clip(0.5+0.5*a/mx,0,1))),ec='none')); bb=t.get_window_extent(renderer=rend).transformed(ax.transAxes.inverted()); x+=bb.width+0.006
    y-=0.06
cax=fig.add_axes([0.3,y-0.005,0.4,0.012]); cb=fig.colorbar(cm.ScalarMappable(norm=colors.Normalize(-1,1),cmap=cmap),cax=cax,orientation='horizontal')
cb.set_ticks([-1,0,1],labels=['towards legitimate','neutral','towards phishing']); cb.ax.tick_params(labelsize=6)
from matplotlib.transforms import Bbox
bb=Bbox([[0,(y-0.06)*4.4],[C2,4.4]])
fig.savefig('out/Fig05_token_attribution.png',bbox_inches=bb); fig.savefig('out/Fig05_token_attribution.pdf',bbox_inches=bb); print('saved')
