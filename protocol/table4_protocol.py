from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.section import WD_ORIENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
G=[('A. Data',[
 ('R1','MUST','Document each source\u2019s collection period and class composition, and test whether class and era are confounded.','Era or style shortcut learning','Source \u00d7 period \u00d7 class table or figure','v5 had only pre-2009 legitimate mail (Fig. 2) and flagged 92.9% of real modern mail.','Sampling bias; spurious correlations'),
 ('R2','MUST','Remove exact and near-duplicates across all splits (e.g., MinHash Jaccard \u2265 0.9), and drop added training emails that resemble any test email.','Inflated scores from memorised copies','Emails removed at each step','8,775 near-duplicates removed from the pool; 20 added emails dropped by the train\u2013test guard.','Data snooping'),
 ('R3','MUST','Split by group, not by email: keep a seed email with its variants, and all emails of one sender, in the same split.','Leakage of paraphrases or sender style into the test set','Groups per split; group overlap between splits (must be 0)','1,166 PhishFuzzer groups split 584 / 582; none of the 87 test senders appears in training.','Data snooping'),
 ('R4','SHOULD','Mask corpus fingerprints and report a source-prediction probe.','Learning the corpus instead of the class','Within-class source-prediction macro-F1','Probe still reached 0.960 (legitimate) and 0.951 (phishing) after masking, so in-distribution scores are optimistic.','Spurious correlations')]),
('B. Evaluation',[
 ('R5','MUST','Evaluate on real, present-day legitimate mail from senders unseen in training.','Over-trust in synthetic benign data','Legitimate FPR on the real held-out set','Synthetic data cut benchmark FPR to 27.0%, but real-mail FPR stayed at 88.5%; adding real mail cut it to 3.4%.','Lab-only evaluation'),
 ('R6','MUST','Report the legitimate false-positive rate (FPR) alongside recall; never report recall on malicious-only sets alone.','Rewarding over-flagging','FPR and recall for every test set','v5 caught 97.4% of 2023\u201325 phishing while flagging 92.9% of real legitimate mail.','Inappropriate performance measures; base-rate fallacy'),
 ('R7','MUST','Report a threshold-free measure (ROC-AUC or AP) and the FPR\u2013recall trade-off.','Hidden lack of separability','AUC or AP; threshold sweep','On real mail v5 scored AUC 0.345 (below chance); even at threshold 0.999 it flagged 91.8%.','Inappropriate performance measures'),
 ('R8','MUST','Use identical test rows for every compared model or data version.','Unfair or non-reproducible comparisons','Test-set size and checksum','One frozen 10,730-email test set and the same five external sets for all versions.','\u2014'),
 ('R9','SHOULD','Include adversarially perturbed text in the evaluation.','Overstated robustness','FPR and recall on the perturbed set','All six models flagged 60.4\u201371.7% of perturbed legitimate emails (IWSPA-AP).','Inappropriate threat model'),
 ('R10','SHOULD','Report calibration (expected calibration error, ECE).','Misleading confidence scores','ECE; reliability diagram','PhishFuzzer ECE: 0.882 for v5 versus 0.083 for the ensemble.','\u2014')]),
('C. Uncertainty and reporting',[
 ('R11','MUST','Give 95% confidence intervals; resample groups (senders, seed groups) when observations are grouped.','False precision','Interval for every headline metric','Ensemble real-mail FPR 3.1% [1.2, 6.5] by sender bootstrap.','\u2014'),
 ('R12','MUST','Train at least three random seeds and report mean \u00b1 sd, or an ensemble.','Selective reporting of a lucky run','Per-seed results; mean \u00b1 sd','IWSPA-AP synthetic recall ranged from 78.0% to 90.6% across seeds.','Biased parameter selection'),
 ('R13','SHOULD','Report the model, hyperparameters, hardware and training time; release code and split lists.','Irreproducible results','Configuration table; repository link','Table 3; repository [to add].','\u2014')]),
('D. Privacy',[
 ('R14','MUST','Use private mailboxes only with consent; mask personal data on the owner\u2019s device; share only masked text and aggregate results.','Harm to the account holder and to third-party senders','Consent statement, masking method, residual-PII check, data statement','Raw mail never left the owner\u2019s computer; an automated check found no remaining owner names, addresses, URLs, phone, PAN or Aadhaar numbers.','\u2014 (data minimisation: GDPR Art. 5(1)(c); India DPDP Act 2023)')])]
cap=('Proposed evaluation protocol for email-threat classifiers. Requirement levels follow RFC 2119: MUST is required before claiming real-world performance; SHOULD is recommended. The evidence column shows what happened in this study when each requirement was or was not met.')
notes=['Pitfall names follow Arp et al. [11]. FPR, false-positive rate; AUC, area under the ROC curve; AP, average precision; PII, personally identifiable information.']
hdr=['ID','Level','Requirement','Failure prevented','What to report','Evidence from this study','Pitfall addressed [11]']
# ---------- Word
d=Document(); s=d.sections[0]; s.orientation=WD_ORIENT.LANDSCAPE; s.page_width,s.page_height=s.page_height,s.page_width
for m in ('left_margin','right_margin','top_margin','bottom_margin'): setattr(s,m,Cm(1.3))
st=d.styles['Normal']; st.font.name='Times New Roman'; st.font.size=Pt(8); st.element.rPr.rFonts.set(qn('w:eastAsia'),'Times New Roman')
st.paragraph_format.space_after=Pt(0)
p=d.add_paragraph(); r=p.add_run('Table 4. '); r.bold=True; p.add_run(cap); p.paragraph_format.space_after=Pt(4)
nrows=1+sum(1+len(it) for _,it in G)
t=d.add_table(rows=nrows,cols=7); t.autofit=False
widths=[Cm(1.0),Cm(1.75),Cm(6.2),Cm(3.6),Cm(3.8),Cm(6.2),Cm(3.6)]
tblPr=t._tbl.tblPr; b=OxmlElement('w:tblBorders')
for side,val,sz in [('top','single','12'),('bottom','single','12'),('left','nil','0'),('right','nil','0'),('insideH','nil','0'),('insideV','nil','0')]:
    e=OxmlElement(f'w:{side}'); e.set(qn('w:val'),val); e.set(qn('w:sz'),sz); e.set(qn('w:space'),'0'); e.set(qn('w:color'),'000000'); b.append(e)
tblPr.append(b); lay=OxmlElement('w:tblLayout'); lay.set(qn('w:type'),'fixed'); tblPr.append(lay)
for gc,w in zip(t._tbl.tblGrid.findall(qn('w:gridCol')),widths): gc.set(qn('w:w'),str(int(w.twips)))
def border(c,side,sz):
    tcPr=c._tc.get_or_add_tcPr(); bb=tcPr.find(qn('w:tcBorders'))
    if bb is None: bb=OxmlElement('w:tcBorders'); tcPr.append(bb)
    e=OxmlElement(f'w:{side}'); e.set(qn('w:val'),'single'); e.set(qn('w:sz'),sz); e.set(qn('w:space'),'0'); e.set(qn('w:color'),'000000'); bb.append(e)
def setc(c,text,bold=False,italic=False):
    c.text=''; par=c.paragraphs[0]; rr=par.add_run(text); rr.bold=bold; rr.italic=italic
    par.paragraph_format.space_before=Pt(1); par.paragraph_format.space_after=Pt(1)
for j,h in enumerate(hdr): setc(t.rows[0].cells[j],h,bold=True); border(t.rows[0].cells[j],'bottom','6')
i=1
for gname,items in G:
    row=t.rows[i]; m=row.cells[0].merge(row.cells[6]); setc(m,gname,bold=True,italic=True); i+=1
    for it in items:
        for j,v in enumerate(it): setc(t.rows[i].cells[j],v,bold=(j<=1))
        i+=1
for k,row in enumerate(t.rows):
    trPr=row._tr.get_or_add_trPr(); cs=OxmlElement('w:cantSplit'); trPr.append(cs)
    if k==0: th=OxmlElement('w:tblHeader'); trPr.append(th)
    for c,w in zip(row.cells,widths): c.width=w
for n in notes:
    p=d.add_paragraph(); p.paragraph_format.space_before=Pt(3); rr=p.add_run(n); rr.font.size=Pt(7.5)
d.save('Table_4.docx')
# ---------- LaTeX
esc=lambda x:(x.replace('%','\\%').replace('\u2265','$\\geq$').replace('\u00d7','$\\times$').replace('\u00b1','$\\pm$').replace('\u2013','--').replace('\u2014','---').replace('\u2019',"'"))
L=['% Table 4 -- requires \\usepackage{booktabs,tabularx,pdflscape} (place inside landscape if needed)','\\begin{table*}[p]','\\centering',
   '\\caption{'+esc(cap)+'}','\\label{tab:protocol}','\\scriptsize','\\renewcommand{\\arraystretch}{1.35}',
   '\\begin{tabularx}{\\textwidth}{@{}l l >{\\raggedright\\arraybackslash}X >{\\raggedright\\arraybackslash}p{0.12\\textwidth} >{\\raggedright\\arraybackslash}p{0.12\\textwidth} >{\\raggedright\\arraybackslash}X >{\\raggedright\\arraybackslash}p{0.11\\textwidth}@{}}',
   '\\toprule',' & '.join('\\textbf{%s}'%esc(h) for h in hdr)+' \\\\','\\midrule']
for k,(gname,items) in enumerate(G):
    if k: L.append('\\addlinespace')
    L.append('\\multicolumn{7}{@{}l}{\\textbf{\\textit{%s}}} \\\\'%esc(gname))
    for it in items: L.append(' & '.join(['\\textbf{%s}'%esc(it[0]),'\\textbf{%s}'%esc(it[1])]+[esc(v) for v in it[2:]])+' \\\\')
L+=['\\bottomrule','\\end{tabularx}','\\par\\smallskip\\begin{minipage}{\\textwidth}\\raggedright\\scriptsize',esc(notes[0]),'\\end{minipage}','\\end{table*}']
open('Table_4.tex','w').write('\n'.join(L)+'\n')
print('ok')
