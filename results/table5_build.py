import json, numpy as np
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.section import WD_ORIENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
J=json.load(open('ablation_ci.json'))
pct={'PF FPR','Nazario phish. recall','IWSPA-syn mal. recall','IWSPA-adv FPR','Gmail FPR','Gmail per-sender FPR'}
lower={'PF FPR','IWSPA-adv FPR','Gmail FPR','Gmail per-sender FPR'}
rows=[('In-distribution test\n(n = 10,730)','Macro-F1','Test macro-F1'),
      ('PhishFuzzer held-out\n(n = 4,055)','Macro-F1','PF macro-F1'),('','Legitimate FPR (%) \u2193','PF FPR'),('','ROC-AUC','PF ROC-AUC'),
      ('Real Gmail held-out\n(n = 863; 87 senders)','Legitimate FPR (%) \u2193','Gmail FPR'),('','Per-sender FPR (%) \u2193','Gmail per-sender FPR'),
      ('Nazario 2023\u201325\n(n = 1,054)','Phishing recall (%)','Nazario phish. recall'),
      ('IWSPA-AP synthetic\n(n = 4,420)','Malicious recall (%)','IWSPA-syn mal. recall'),
      ('IWSPA-AP adversarial\n(n = 269)','Macro-F1','IWSPA-adv macro-F1'),('','Legitimate FPR (%) \u2193','IWSPA-adv FPR')]
def f(k,x): return f'{x*100:.1f}' if k in pct else f'{x:.3f}'
def cell(k,r):
    x,lo,hi=J[r][k]
    return f(k,x)+('' if np.isnan(lo) else f' [{f(k,lo)}, {f(k,hi)}]')
def seed(k):
    v=np.array([J[s][k][0] for s in ['s42','s123','s2026']]); m=100 if k in pct else 1; d=1 if k in pct else 3
    return f'{v.mean()*m:.{d}f} \u00b1 {v.std(ddof=1)*m:.{d}f}', v.mean()
table=[]
for grp,met,k in rows:
    vals={'v5':J['v5'][k][0],'v6':J['v6'][k][0],'seed':seed(k)[1],'ens':J['ens'][k][0]}
    best=(min if k in lower else max)(vals,key=vals.get)
    table.append((grp,met,cell(k,'v5'),cell(k,'v6'),seed(k)[0],cell(k,'ens'),best))
hdr=['Test set','Metric','v5\n(public corpora)','v6\n(+ PhishFuzzer)','v6own, 3 seeds\n(mean \u00b1 sd)','v6own\nensemble']
cap=('Table 5. Effect of training data on detection performance. Values are point estimates with 95% bootstrap confidence intervals '
     '(1,000 resamples) in brackets; v6own seeds are summarised as mean \u00b1 standard deviation over seeds 42, 123 and 2026. Bold marks the best value in each row.')
notes=['FPR, false-positive rate (legitimate emails predicted as spam or phishing); ROC-AUC, area under the receiver operating characteristic curve for malicious versus legitimate; \u2193, lower is better.',
       'For real Gmail, senders rather than emails were resampled, because emails from one sender are not independent; per-sender FPR is the mean of each sender\u2019s false-alarm rate (no interval computed).',
       'Nazario 2023\u201325 and IWSPA-AP synthetic contain only malicious emails, so only recall is defined; the higher v5 recall on these sets reflects its tendency to flag almost all modern mail (see the legitimate FPR rows).']
# ---------- Word
d=Document(); s=d.sections[0]; s.orientation=WD_ORIENT.LANDSCAPE; s.page_width,s.page_height=s.page_height,s.page_width
for m in ('left_margin','right_margin','top_margin','bottom_margin'): setattr(s,m,Cm(2))
st=d.styles['Normal']; st.font.name='Times New Roman'; st.font.size=Pt(9); st.element.rPr.rFonts.set(qn('w:eastAsia'),'Times New Roman')
p=d.add_paragraph(); r=p.add_run('Table 5. '); r.bold=True; p.add_run(cap[len('Table 5. '):])
t=d.add_table(rows=1+len(table),cols=6); t.autofit=False
widths=[Cm(4.6),Cm(4.2),Cm(4.2),Cm(4.2),Cm(3.8),Cm(4.2)]
tblPr=t._tbl.tblPr; b=OxmlElement('w:tblBorders')
for side,val,sz in [('top','single','12'),('bottom','single','12'),('left','nil','0'),('right','nil','0'),('insideH','nil','0'),('insideV','nil','0')]:
    e=OxmlElement(f'w:{side}'); e.set(qn('w:val'),val); e.set(qn('w:sz'),sz); e.set(qn('w:space'),'0'); e.set(qn('w:color'),'000000'); b.append(e)
tblPr.append(b)
def setc(c,text,bold=False,align=WD_ALIGN_PARAGRAPH.CENTER,bottom=False):
    c.text=''; par=c.paragraphs[0]; par.alignment=align
    for i,line in enumerate(text.split('\n')):
        if i: par.add_run().add_break()
        rr=par.add_run(line); rr.bold=bold
    if bottom:
        tcPr=c._tc.get_or_add_tcPr(); bb=OxmlElement('w:tcBorders'); e=OxmlElement('w:bottom'); e.set(qn('w:val'),'single'); e.set(qn('w:sz'),'6'); e.set(qn('w:space'),'0'); e.set(qn('w:color'),'000000'); bb.append(e); tcPr.append(bb)
for j,h in enumerate(hdr): setc(t.rows[0].cells[j],h,bold=True,align=WD_ALIGN_PARAGRAPH.LEFT if j<2 else WD_ALIGN_PARAGRAPH.CENTER,bottom=True)
keys=['v5','v6','seed','ens']
for i,row in enumerate(table,1):
    for j in range(6):
        setc(t.rows[i].cells[j],row[j],bold=(j>=2 and keys[j-2]==row[6]),align=WD_ALIGN_PARAGRAPH.LEFT if j<2 else WD_ALIGN_PARAGRAPH.CENTER)
lay=OxmlElement('w:tblLayout'); lay.set(qn('w:type'),'fixed'); tblPr.append(lay)
grid=t._tbl.tblGrid
for gc,w in zip(grid.findall(qn('w:gridCol')),widths): gc.set(qn('w:w'),str(int(w.twips)))
for row in t.rows:
    for c,w in zip(row.cells,widths): c.width=w
for n in notes:
    p=d.add_paragraph(); p.paragraph_format.space_after=Pt(0); rr=p.add_run(n); rr.font.size=Pt(8)
d.save('Table_5.docx')
# ---------- LaTeX
L=['% Table 5 -- requires \\usepackage{booktabs,makecell}','\\begin{table*}[t]','\\centering',
   '\\caption{Effect of training data on detection performance. Values are point estimates with 95\\% bootstrap confidence intervals (1,000 resamples) in brackets; v6own seeds are summarised as mean $\\pm$ standard deviation over seeds 42, 123 and 2026. Bold marks the best value in each row.}',
   '\\label{tab:ablation}','\\small','\\begin{tabular}{llcccc}','\\toprule',
   'Test set & Metric & \\makecell{v5\\\\(public corpora)} & \\makecell{v6\\\\(+ PhishFuzzer)} & \\makecell{v6own, 3 seeds\\\\(mean $\\pm$ sd)} & \\makecell{v6own\\\\ensemble} \\\\','\\midrule']
esc=lambda x:x.replace('%','\\%').replace('\u2193','$\\downarrow$').replace('\u00b1','$\\pm$').replace('\u2013','--')
for i,row in enumerate(table):
    if i and row[0]: L.append('\\addlinespace')
    cells=[('\\makecell[l]{'+esc(row[0]).replace('\n','\\\\')+'}' if row[0] else ''),esc(row[1])]+[('\\textbf{%s}'%esc(row[j]) if keys[j-2]==row[6] else esc(row[j])) for j in range(2,6)]
    L.append(' & '.join(cells)+' \\\\')
L+=['\\bottomrule','\\end{tabular}','\\par\\smallskip\\footnotesize']+[esc(n)+'\\\\' for n in notes]+['\\end{table*}']
open('Table_5.tex','w').write('\n'.join(L)+'\n')
for r_ in table: print(r_)
