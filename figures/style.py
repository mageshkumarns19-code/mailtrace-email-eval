import matplotlib as mpl, matplotlib.pyplot as plt
mpl.rcParams.update({'font.family':'serif','font.serif':['STIXGeneral','DejaVu Serif'],'mathtext.fontset':'stix',
 'font.size':8,'axes.titlesize':8.5,'axes.labelsize':8,'xtick.labelsize':7.5,'ytick.labelsize':7.5,'legend.fontsize':7.2,
 'axes.spines.top':False,'axes.spines.right':False,'axes.linewidth':0.6,'xtick.major.width':0.6,'ytick.major.width':0.6,
 'lines.linewidth':1.3,'savefig.dpi':600,'figure.dpi':150,'savefig.bbox':'tight','savefig.pad_inches':0.02,'pdf.fonttype':42})
C1,C2=3.543,7.480  # Elsevier: 90 mm single column, 190 mm full page
MC={'v5':'#D55E00','v6':'#E69F00','v6own':'#0072B2','ens':'#009E73','s42':'#56B4E9','s123':'#0072B2','s2026':'#003F6B'}
ML={'v5':'v5 (public corpora)','v6':'v6 (+PhishFuzzer)','v6own':'v6own (+real mail)','ens':'v6own ensemble','s42':'v6own seed 42','s123':'v6own seed 123','s2026':'v6own seed 2026'}
SETN={'test':'In-distribution test','external_phishfuzzer_heldout':'PhishFuzzer held-out','external_own_heldout':'Real Gmail held-out',
 'external_nazario_recent':'Nazario 2023–25','external_iwspa_synthetic':'IWSPA-AP synthetic','external_iwspa_adversarial':'IWSPA-AP adversarial'}
TW={'Fig07_false_alarms_real_vs_synthetic':90,'Fig13_threshold_tradeoff':90,'Fig10_preprocessing_funnel':140}
def save(fig,name):
    import warnings; warnings.filterwarnings('ignore')
    target=TW.get(name,190)/25.4
    for _ in range(6):
        fig.canvas.draw(); bb=fig.get_tightbbox(fig.canvas.get_renderer()); w=bb.width+0.04
        sc=target/w
        if abs(sc-1)<0.002: break
        W,H=fig.get_size_inches(); fig.set_size_inches(W*sc,H)
        try: fig.tight_layout()
        except Exception: pass
    fig.savefig(f'out/{name}.png',dpi=300); fig.savefig(f'out/{name}.pdf'); plt.close(fig); print('saved',name,round(w*25.4,1),'mm')
