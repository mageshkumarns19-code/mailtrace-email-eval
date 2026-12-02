import matplotlib as mpl, matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
mpl.rcParams.update({'font.family':'sans-serif','font.sans-serif':['Liberation Sans','DejaVu Sans'],'pdf.fonttype':42,'ps.fonttype':42})
W,H=7.48,3.55; fig=plt.figure(figsize=(W,H)); ax=fig.add_axes([0,0,1,1]); ax.set_xlim(0,W); ax.set_ylim(0,H); ax.axis('off')
INK='#222'; G='#555'; checks=[]
def box(x,y,w,h,fc,ec,title,lines=(),ts=7.6,bs=7.0,ls='-'):
    ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0,rounding_size=0.05',fc=fc,ec=ec,lw=0.9,ls=ls))
    t=ax.text(x+w/2,y+h-0.09,title,ha='center',va='top',fontsize=ts,fontweight='bold',color=INK); checks.append((t,w))
    if lines: t2=ax.text(x+w/2,y+h-0.30,'\n'.join(lines),ha='center',va='top',fontsize=bs,color=INK,linespacing=1.35); checks.append((t2,w))
def arr(a,b,c=G,ls='-',lw=1.0): ax.add_patch(FancyArrowPatch(a,b,arrowstyle='-|>',mutation_scale=8,lw=lw,color=c,ls=ls))
def lab(x,y,t): ax.text(x,y,t,fontsize=7.6,fontweight='bold',va='top',color=INK)
BL=('#E8F1FA','#0072B2'); GR=('#E9F5EF','#009E73'); PU=('#F1ECF7','#7B4FA0'); OR=('#FCEDE6','#D55E00'); YE=('#FFF7E6','#E69F00')
gap=0.17; w=(W-0.12-4*gap)/5; xs=[0.06+i*(w+gap) for i in range(5)]
# Row 1 (left -> right): input encoding
lab(0.06,H-0.04,'(a) Input encoding'); y1=2.52; h1=0.80
R1=[('Cleaned email',['[SUBJECT] + [BODY]','(Algorithm 1)']),('Character trim',['first 6,000 + last','2,000 characters']),
    ('Tokenisation',['SentencePiece,','128K vocabulary']),('Head + tail window',['first 384 + last 126','tokens, + [CLS], [SEP]']),('Embedding layer',['512 × 768','token embeddings'])]
for i,(t,l) in enumerate(R1):
    box(xs[i],y1,w,h1,*BL,t,l)
    if i<4: arr((xs[i]+w+0.01,y1+h1/2),(xs[i+1]-0.01,y1+h1/2))
# Row 2 (right -> left): encoder and head
lab(0.06,y1-0.06,'(b) DeBERTa-v3-base encoder and classification head'); y2=1.22; h2=0.98
ew=2*w+gap; ex=xs[3]
ax.add_patch(FancyBboxPatch((ex,y2),ew,h2,boxstyle='round,pad=0,rounding_size=0.05',fc=PU[0],ec=PU[1],lw=0.9))
t=ax.text(ex+ew/2,y2+h2-0.09,'Encoder × 12 layers (768 hidden, 12 heads)',ha='center',va='top',fontsize=7.4,fontweight='bold',color=INK); checks.append((t,ew))
sub=[('Disentangled\nattention',['content and','relative position']),('Add & norm',['residual,','layer norm']),('Feed-forward',['3,072 units,','GELU'])]
sw=(ew-0.2-0.16)/3
for k,(tt,l) in enumerate(sub):
    xx=ex+0.10+k*(sw+0.08); ax.add_patch(FancyBboxPatch((xx,y2+0.08),sw,0.62,boxstyle='round,pad=0,rounding_size=0.04',fc='white',ec=PU[1],lw=0.7))
    a=ax.text(xx+sw/2,y2+0.64,tt,ha='center',va='top',fontsize=6.6,fontweight='bold',color=INK,linespacing=1.1); checks.append((a,sw))
    b=ax.text(xx+sw/2,y2+0.37 if '\n' in tt else y2+0.48,'\n'.join(l),ha='center',va='top',fontsize=6.4,color=INK,linespacing=1.25); checks.append((b,sw))
    if k<2: arr((xx+sw+0.003,y2+0.39),(xx+sw+0.077,y2+0.39),c=PU[1],lw=0.7)
arr((xs[4]+w/2,y1-0.01),(xs[4]+w/2,y2+h2+0.01))
box(xs[2],y2,w,h2,*PU,'[CLS] vector',['final hidden state,','768 dimensions'])
box(xs[1],y2,w,h2,*PU,'Classification head',['pooler (dense,','GELU), dropout,','linear 768 → 3'])
box(xs[0],y2,w,h2,*PU,'Softmax',['p(legitimate)','p(spam)','p(phishing)'])
for i in (3,2,1): arr((xs[i]-0.01,y2+h2/2),(xs[i-1]+w+0.01,y2+h2/2))
# Row 3: training / explanation / inference
lab(xs[0]+w/2+0.12,y2-0.06,'(c) Training, ensemble inference and explanation'); y3=0.06; h3=0.70
box(xs[0],y3,2*w+gap,h3,*OR,'Seed ensemble (Algorithm 3)',['average p over seeds 42, 123, 2026;','predicted class = argmax, Eq. (2)'],bs=6.8)
box(xs[2],y3,w,h3,*YE,'Integrated Gradients',['token attribution on','embeddings, Eq. (3)'],bs=6.6)
box(xs[3],y3,2*w+gap,h3,*GR,'Training (one model per seed)',['class-weighted cross-entropy, Eq. (1);','AdamW, 5 epochs, mixed precision'],bs=6.8)
arr((xs[0]+w/2,y2-0.01),(xs[0]+w/2,y3+h3+0.01),c=OR[1])
arr((xs[3]+ew/2,y3+h3+0.01),(xs[3]+ew/2,y2-0.01),c=GR[1],ls=(0,(3,2)))
ax.text(xs[3]+ew/2+0.06,(y2+y3+h3)/2,'parameter updates',fontsize=6.6,color='#2D6A4F',style='italic',va='center')
arr((xs[2]+w/2,y2-0.01),(xs[2]+w/2,y3+h3+0.01),c=YE[1],ls=(0,(3,2)))
fig.canvas.draw(); r=fig.canvas.get_renderer(); bad=0
for t,wd in checks:
    bb=t.get_window_extent(r).transformed(ax.transData.inverted())
    if bb.width>wd-0.06: print('OVERFLOW',repr(t.get_text()),round(bb.width,2),wd); bad+=1
print('overflow:',bad)
for ext,kw in [('pdf',{}),('eps',{}),('png',{'dpi':300}),('tiff',{'dpi':1000,'pil_kwargs':{'compression':'tiff_lzw'}})]: fig.savefig(f'Figure_3.{ext}',**kw)
