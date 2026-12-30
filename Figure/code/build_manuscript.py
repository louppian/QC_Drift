"""Build numbered KJR tables, English figures, and provenance from saved results.

Run from any directory: python Figure/code/build_manuscript.py
No model fitting, resampling, or changes to the source results/manuscript.
CSV proportions retain their original scale; display percentages use one decimal.
"""
from pathlib import Path
import hashlib
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'Figure'
P1 = 'Result/Phase1/'
P2 = 'Result/Phase2/C_analysis/'
MAP, SECTIONS, CAPTIONS = [], [], []
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 10,
                     'svg.fonttype': 'none', 'pdf.fonttype': 42})


def read(path):
    return pd.read_csv(ROOT / path)


def md(frame):
    def cell(x):
        if pd.isna(x):
            return '—'
        if isinstance(x, (float, np.floating)):
            return f'{x:.6g}'
        return str(x).replace('|', '/')
    return '\n'.join(['| ' + ' | '.join(map(str, frame.columns)) + ' |',
                      '| ' + ' | '.join(['---'] * len(frame.columns)) + ' |'] +
                     ['| ' + ' | '.join(cell(x) for x in row) + ' |'
                      for row in frame.itertuples(index=False, name=None)])


def record(number, title, old, sources, producer, artifact, selection, status='generated'):
    MAP.append(dict(number=number, title=title, previous_number=old,
                    source_files='; '.join(sources), analysis_code=producer,
                    generation_code='Figure/code/build_manuscript.py',
                    generation_function='build_tables' if number.startswith('Table') else 'build_figures',
                    artifact=artifact, selection=selection, status=status))


def table(number, title, frame, sources, producer, old='', note='', display=None):
    frame = frame.dropna(axis=1, how='all')
    assert len(frame), number
    name = f'Table_{number}'
    frame.to_csv(OUT / 'table' / (name + '.csv'), index=False, encoding='utf-8-sig')
    text = f'## Table {number}. {title}\n\n' + md(frame if display is None else display)
    if note:
        text += '\n\n' + note
    (OUT / 'table' / (name + '.md')).write_text(text + '\n', encoding='utf-8')
    SECTIONS.append((number, text))
    record('Table ' + number, title, old, sources, producer,
           f'Figure/table/{name}.csv; Figure/table/{name}.md', note)


def subset(d, kind):
    return d[d.record_type.eq(kind)].copy()


def estimates_display(d, name='parameter'):
    rows = []
    for r in d.itertuples():
        rows.append([getattr(r, name), f'{100*r.estimate:.1f}',
                     f'[{100*r.ci_low:.1f}, {100*r.ci_high:.1f}]'])
    return pd.DataFrame(rows, columns=['Parameter', 'Estimate (% or percentage points)', '95% CI'])


def build_tables():
    c1 = subset(read(P2+'c1_read_results.csv'), 'presentation')
    first = c1[c1.read_type.eq('first_read')]
    primary = first[first.pi_uid.notna()]
    assert len(primary) == 800 and len(first) == 831 and len(c1) == 1155
    structure = read(P1+'A_analysis/a1_structure.csv').set_index('metric')
    rows = []
    for year in [2024, 2026]:
        rows.append(dict(analysis='Phase 1', year=year, images=int(structure.loc['n_img', f'y{year}']),
                         patients=int(structure.loc['n_pat', f'y{year}']), presentations=np.nan,
                         pairs=np.nan, role='Cohort comparison and target selection',
                         original_reading='Without AI' if year == 2024 else 'AI-assisted'))
        d = primary[primary.year.eq(year)]
        rows.append(dict(analysis='Phase 2 primary', year=year, images=len(d), patients=d.pid.nunique(),
                         role='First presentation of originally selected images'))
    for label, d, role in [('Unique-image analysis', first, 'First readings including additional images'),
                           ('All presentations', c1, 'Includes repeated presentations'),
                           ('Historical AI comparison', primary[primary.year.eq(2026)], 'Same images and fixed AI predictions')]:
        rows.append(dict(analysis=label, year='2026' if label.startswith('Historical') else 'Both',
                         images=d.uid.nunique(), patients=d.pid.nunique(), presentations=len(d), role=role))
    repeated = c1.sort_values('read_order')[c1.sort_values('read_order').uid.duplicated()]
    rows.append(dict(analysis='Repeat reading', year='Both', images=repeated.uid.nunique(),
                     patients=repeated.pid.nunique(), pairs=len(repeated), role='First versus repeat reading'))
    table('1', 'Study Cohorts and Analysis Populations', pd.DataFrame(rows),
          [P1+'A_analysis/a1_structure.csv', P2+'c1_read_results.csv'],
          'a1_structure.py; c1_read_results.py', '1',
          'Images, presentations, and first–repeat pairs are distinct counting units. No identifiers are exported.')

    b1 = read(P1+'B_summary/b1_summary.csv')
    def v(roi, metric):
        s=b1.loc[b1.metric.eq(f'delta_corrected/{roi}/{metric}'), 'value']
        assert len(s)==1
        return float(s.iloc[0])
    c2=read(P2+'c2_relative_difference.csv')
    decomposition=subset(c2,'phase1_decomposition')[['roi','fwd','rev','delta_obs','gamma']]
    priority=read(P1+'B_summary/b3_roi_boundary_priority.csv')
    t2=priority.merge(decomposition,on='roi',validate='many_to_one')
    t2['delta_gamma']=[v(r,'delta_g_matched') for r in t2.roi]
    display=[]
    for r in t2.itertuples():
        display.append([r.roi, r.boundary, f'{r.fwd:+.3f}', f'{r.rev:+.3f}', f'{r.delta_obs:+.3f}',
                        f'{r.delta_corr:+.3f} [{r.delta_corr_ci_low:.3f}, {r.delta_corr_ci_high:.3f}]',
                        f'{r.delta_auc:+.3f} [{r.delta_auc_ci_low:.3f}, {r.delta_auc_ci_high:.3f}]',
                        'Selected' if r.selected else ''])
    table('2','Direction-Reversal Analysis and Target Selection',t2,
          [P1+'B_summary/b1_summary.csv',P1+'B_summary/b3_roi_boundary_priority.csv',P2+'c2_relative_difference.csv'],
          'b1_summary.py; b3_roi_boundary_priority.py; c2_relative_difference.py','3; 3a',
          'fwd: 2024 to 2026; rev: 2026 to 2024. Delta AUC = 2026 minus 2024. Selection requires both ROI and boundary CIs to exclude zero. Saved estimates and CIs are reproduced unchanged.',
          pd.DataFrame(display,columns=['ROI','Boundary','fwd','rev','delta_obs','delta_corr [95% CI]','Delta AUC [95% CI]','Selection']))

    c3=read(P2+'c3_grade_boundary.csv'); rb=c3[c3.roi.eq('RB')]
    main=rb[rb.analysis.eq('original800')]
    terms=['up34_2024','down34_2024','up34_2026','down34_2026','T','U','delta_year','delta_cutpoint_2024','delta_cutpoint_2026']
    t3=subset(main,'boundary_estimate'); t3=t3[t3.parameter.isin(terms)].copy()
    counts=subset(main,'boundary_count').set_index('term')
    t3['numerator']=t3.parameter.map(counts.numerator)
    t3['denominator']=t3.parameter.map(counts.denominator)
    t3['direction_condition']=t3.parameter.map({'T':'>0','U':'<0','delta_year':'>0','delta_cutpoint_2024':'>0','delta_cutpoint_2026':'<0'})
    shown=estimates_display(t3)
    shown['Parameter']=shown.Parameter.replace({'up34_2024':'2024: grade 3 to 4', 'down34_2024':'2024: grade 4 to ≤3',
        'up34_2026':'2026: grade 3 to 4', 'down34_2026':'2026: grade 4 to ≤3',
        'delta_year':'T−U','delta_cutpoint_2024':'2024 boundary selectivity','delta_cutpoint_2026':'2026 boundary selectivity'})
    shown['Numerator / denominator']=[f'{int(n)}/{int(d)}' if pd.notna(n) else '—' for n,d in zip(t3.numerator,t3.denominator)]
    shown['Directional condition']=t3.direction_condition.fillna('—').to_numpy()
    shown['One-sided 95% bound']=[('Lower ' + f'{100*r.lower_one_sided:.1f}') if r.direction_condition=='>0' else
                                ('Upper ' + f'{100*r.upper_one_sided:.1f}') if r.direction_condition=='<0' else '—' for r in t3.itertuples()]
    table('3','Targeted Rereading Results and Directional Contrasts',t3,
          [P2+'c3_grade_boundary.csv'],'c3_grade_boundary.py','4',
          'Primary 800 images. Inverse inclusion-probability weighting. T and U: up minus down at 3–4 in 2024 and 2026. delta_year = T−U; delta_cutpoint = (3–4) minus (2–3) within year. Hypothesis 1a requires all three positive conditions jointly; hypothesis 1b requires U<0, T−U>0, and negative 2026 boundary selectivity.',shown)

    c6=read(P2+'c6_three_hypotheses.csv')
    contrast=c6[c6.record_type.eq('hypothesis_estimate') & c6.parameter.isin(['B','C','C_minus_B'])].copy()
    contrast['panel']='A'; contrast['item']=contrast.parameter
    boundaries=c6[c6.record_type.eq('ai_boundary') & c6.direction.eq('old_above_ai') & c6.metric.eq('changed_to_ai_side')].copy()
    boundaries['panel']='B';boundaries['item']=boundaries.boundary
    t4=pd.concat([contrast,boundaries],ignore_index=True)
    shown=estimates_display(t4,'item');shown.insert(0,'Panel',t4.panel)
    shown['Parameter']=shown.Parameter.replace({'C_minus_B':'C−B'})
    shown['Numerator / denominator']=[f'{int(n)}/{int(d)}' if pd.notna(n) else '—' for n,d in zip(t4.numerator,t4.denominator)]
    table('4','Historical AI Predictions and Rereading Changes',t4,
          [P2+'c6_three_hypotheses.csv'],'c5_ai_linkage.py; c6_three_hypotheses.py','5; 6; B/C text',
          'Panel A: B and C use the same 55 original grade-4 images. B: AI=4 and reread≤3; C: AI≤3 and reread≤3. C−B is the single contrast for hypotheses 2a and 2b. Panel B: numerator is reread≤k among AI≤k and original>k; images may enter multiple boundaries.',shown)

    triples=subset(c6,'ai_transition');stats=subset(c6,'statistic').set_index('metric')
    n=int(triples.n.sum());assert n==300
    rows=[]
    for metric in ['ACC','below','above','MAE']:
        if metric in ['ACC','MAE']:
            a,b=[float(stats.loc[f'{label}_AI_{metric}','estimate']) for label in ['old','new']]
            lo,hi=stats.loc[metric+'_change',['ci_low','ci_high']]
        else:
            a,b=[triples.loc[(triples.ai_RB<triples[col]) if metric=='below' else (triples.ai_RB>triples[col]),'n'].sum()/n for col in ['old_RB','new_RB']]
            lo=hi=np.nan
        rows.append(dict(metric=metric,denominator=n,original=a,reread=b,change=b-a,ci_low=lo,ci_high=hi,unit='grade' if metric=='MAE' else 'proportion'))
    t5=pd.DataFrame(rows);shown=[]
    for r in t5.itertuples():
        scale=1 if r.metric=='MAE' else 100;digits=3 if r.metric=='MAE' else 1
        shown.append([r.metric,n,f'{scale*r.original:.{digits}f}',f'{scale*r.reread:.{digits}f}',f'{scale*r.change:+.{digits}f}',
                      f'[{scale*r.ci_low:.{digits}f}, {scale*r.ci_high:.{digits}f}]' if pd.notna(r.ci_low) else '—'])
    table('5','Evaluation of Fixed AI Predictions Using Original and Reread Labels',t5,
          [P2+'c6_three_hypotheses.csv'],'c5_ai_linkage.py; c6_three_hypotheses.py','8',
          'ACC, below, above are percentages; their changes are percentage points. MAE is in grades. Below/above are relative to the indicated reference labels; no CI was calculated for these rate changes.',
          pd.DataFrame(shown,columns=['Metric','Images','Original','Reread','Change','Change 95% CI']))
    assert np.isclose(t5.iloc[:3].original.sum(),1) and np.isclose(t5.iloc[:3].reread.sum(),1)

    supplements=[
        ('1','Feature Separability at the 3–4 Boundary',read(P1+'A_analysis/a2_label_image_auc.csv'),[P1+'A_analysis/a2_label_image_auc.csv'],'a2_label_image.py','2'),
        ('2','Correction Details and ROI Contrasts',b1[b1.metric.str.startswith(('delta_corrected/','roi_contrasts/'))],[P1+'B_summary/b1_summary.csv'],'b1_summary.py','3 details; S1'),
        ('3','Original versus Reread RB Grades',subset(main,'transition'),[P2+'c3_grade_boundary.csv'],'c3_grade_boundary.py','4a'),
        ('4','Primary and Supporting Analysis Populations',rb[rb.record_type.eq('boundary_estimate') & rb.parameter.isin(['T','U','delta_year'])],[P2+'c3_grade_boundary.csv'],'c3_grade_boundary.py','S2'),
        ('5','All RB Grade Boundaries',main[main.record_type.isin(['boundary_count','boundary_estimate'])],[P2+'c3_grade_boundary.csv'],'c3_grade_boundary.py','S3'),
        ('6','Detailed AI and Grade Transition Results',c6[c6.record_type.isin(['ai_transition','down_ai_by_grade','ai_transition_rate']) | (c6.record_type.eq('statistic') & c6.metric.str.startswith('down_',na=False))],[P2+'c6_three_hypotheses.csv'],'c5_ai_linkage.py; c6_three_hypotheses.py','5 details'),
        ('7','Boundary Retention and Between-Boundary Contrasts',c6[c6.record_type.isin(['ai_boundary','ai_boundary_contrast'])],[P2+'c6_three_hypotheses.csv'],'c5_ai_linkage.py; c6_three_hypotheses.py','6 details; 6a'),
        ('8','Repeat-Reading Comparisons',read(P2+'c4_repeat_variability.csv'),[P2+'c4_repeat_variability.csv'],'c4_repeat_variability.py','7'),
        ('9','Sequence Context and Repeated Grades',read(P2+'c7_sequence_context.csv'),[P2+'c7_sequence_context.csv'],'c7_sequence_context.py','7a')]
    for num,title,frame,src,code,old in supplements:
        if num=='2':
            frame=frame[['roi','metric','value']]
        elif num=='8':
            frame=frame.drop(columns=['bootstrap','seed','cluster'],errors='ignore')
        else:
            columns=['record_type','analysis','year','roi','boundary','feature','auc','perm_p',
                     'bonferroni_0p0125','old_grade','new_grade','n','parameter','term','metric',
                     'direction','ai_RB','old_RB','new_RB','numerator','denominator','patients',
                     'weighted_num','weighted_den','estimate','ci_low','ci_high',
                     'lower_one_sided','upper_one_sided','valid','unit','unique_images','sequence_length']
            frame=frame[[c for c in columns if c in frame]]
        table('S'+num,title,frame,src,code,old,'Source-scale estimates; see column names for denominators and analysis populations.')
    return c1,primary,main,structure


def savefig(fig, number, title, sources, producer, caption):
    stem=OUT/'figure'/('Figure_'+number)
    for ext in ['png','jpg','tiff','svg']:
        fig.savefig(str(stem)+'.'+ext,dpi=600,facecolor='white')
    plt.close(fig)
    record('Figure '+number,title,'New',sources,producer,
           '; '.join(f'Figure/figure/Figure_{number}.{x}' for x in ['jpg','tiff','svg','png']),caption)
    CAPTIONS.append(f'Figure {number}. {title}\n\n{caption}')


def build_figures(c1,primary,main,structure):
    fig,ax=plt.subplots(figsize=(7,7));ax.set(xlim=(0,1),ylim=(0,1));ax.axis('off')
    def box(y,text):
        ax.add_patch(FancyBboxPatch((.06,y),.88,.115,boxstyle='round,pad=0.012',facecolor='#eef4f8',edgecolor='#32546b'))
        ax.text(.5,y+.0575,text,ha='center',va='center',fontsize=10)
    cohort='Phase 1: two original cohorts\n'+'; '.join(f'{year}: {int(structure.loc["n_img",f"y{year}"])} images / {int(structure.loc["n_pat",f"y{year}"])} patients' for year in [2024,2026])
    box(.85,cohort)
    box(.68,'Direction-reversal analysis and controls\nROI-level corrected signal + between-year boundary AUC difference')
    box(.51,'Target selection: RB grade 3–4\nBoth ROI and boundary 95% CIs exclude zero')
    box(.34,f'Blinded rereading: {len(primary)} originally selected images\n2024: 500 images / 61 patients; 2026: 300 images / 33 patients\nSeven consecutive images per mini-sequence')
    for x,text in [(.025,'Supporting analyses\n831 unique images\n1,155 presentations\n287 repeated images / 324 pairs'),
                   (.535,'Historical AI linkage (2026)\n300 images / 33 patients\nFixed AI predictions\nOriginal versus reread labels')]:
        ax.add_patch(FancyBboxPatch((x,.09),.44,.16,boxstyle='round,pad=0.012',facecolor='#eef4f8',edgecolor='#32546b'))
        ax.text(x+.22,.17,text,ha='center',va='center',fontsize=9)
        ax.annotate('',xy=(x+.22,.265),xytext=(.5,.325),arrowprops={'arrowstyle':'->','color':'#32546b','lw':1.5})
    for top,bottom in [(.85,.807),(.68,.637),(.51,.467)]:
        ax.annotate('',xy=(.5,bottom),xytext=(.5,top-.012),arrowprops={'arrowstyle':'->','color':'#32546b','lw':1.5})
    fig.subplots_adjust(left=.02,right=.98,top=.98,bottom=.03)
    savefig(fig,'1','Study Workflow and Sample Selection',[P1+'A_analysis/a1_structure.csv',P1+'B_summary/b3_roi_boundary_priority.csv',P2+'c1_read_results.csv'],
            'a1_structure.py; b3_roi_boundary_priority.py; c1_read_results.py',
            'Phase 1 localizes the target ROI and boundary. Phase 2 uses first presentations of the originally selected 800 images as its primary analysis. Supporting populations overlap with the primary population. Historical AI evaluation uses the same 300 images and fixed predictions.')

    pos=read(P1+'A_analysis/a6_positive_control.csv');neg=read(P1+'A_analysis/a7_negative_control.csv')
    def curve(d,source,x,y):
        d=d[d.source.eq(source)].set_index('metric')
        ids=sorted(set(int(m.split('/')[1]) for m in d.index if m.startswith('curve/')))
        return np.array([[float(d.loc[f'curve/{i}/{x}','value']),float(d.loc[f'curve/{i}/{y}','value'])] for i in ids])
    p=curve(pos,'E3/e3_summary.json','beta','delta_mean')
    n=curve(neg,'E4/e4_summary.json','train_frac','delta_spurious');n=n[np.argsort(n[:,0])]
    fig,axes=plt.subplots(1,2,figsize=(7,3.5),layout='constrained')
    axes[0].plot(p[:,0],p[:,1],'o-',color='#236b8e',label='Observed')
    axes[0].plot([0,1],[0,1],'--',color='0.5',label='Identity')
    axes[0].set(xlabel='Injected label offset (beta)',ylabel='Direction-reversal estimate (delta)',title='Positive control')
    slope=float(pos.loc[(pos.source=='E3/e3_summary.json') & (pos.metric=='recovery_slope'),'value'].iloc[0])
    axes[0].text(.05,.9,f'Slope = {slope:.3f}',transform=axes[0].transAxes);axes[0].legend(loc='lower right',fontsize=8)
    axes[1].plot(n[:,0],n[:,1],'o-',color='#236b8e');axes[1].axhline(0,color='0.5',ls='--')
    axes[1].set(xlabel='Training fraction',ylabel='Direction-reversal estimate (delta)',title='Negative control',ylim=(-.06,.06),xticks=n[:,0])
    axes[1].set_xlim(.15,1.1)
    for x,y in n: axes[1].annotate(f'{y:+.3f}',(x,y),xytext=(0,-16 if y<0 else 9),textcoords='offset points',ha='center',fontsize=9)
    savefig(fig,'2','Positive and Negative Controls',[P1+'A_analysis/a6_positive_control.csv',P1+'A_analysis/a7_negative_control.csv'],
            'a6_positive_control.py; a7_negative_control.py',
            'Left: saved mean direction-reversal estimates at injected offsets, with the identity line. Right: saved residual estimates when training fraction changes without a label offset. The panels have different vertical scales. Curves show point estimates, not confidence intervals.')

    tr=subset(main,'transition');fig,axes=plt.subplots(1,2,figsize=(7,3.5),layout='constrained')
    for ax,year,total in zip(axes,[2024,2026],[500,300]):
        m=tr[tr.year.eq(year)].pivot(index='old_grade',columns='new_grade',values='n').reindex(index=range(5),columns=range(5)).to_numpy()
        assert m.sum()==total
        prop=m/m.sum(axis=1,keepdims=True)
        im=ax.imshow(prop,vmin=0,vmax=1,cmap='Blues')
        for i in range(5):
            for j in range(5):ax.text(j,i,str(int(m[i,j])),ha='center',va='center',color='white' if prop[i,j]>.55 else 'black')
        ax.set(xticks=range(5),yticks=range(5),xlabel='Reread grade',ylabel='Original grade',title=f'{year} ({total} images)')
    fig.colorbar(im,ax=axes,label='Proportion within original grade',shrink=.8)
    savefig(fig,'3','Changes in RB Grades after Blinded Rereading',[P2+'c3_grade_boundary.csv'],'c3_grade_boundary.py',
            'Primary first-presentation analysis. Cells show image counts; color shows the proportion within each original-grade row, using the same scale in both panels. Reread labels are a common comparison reference.')


def main():
    for folder in ['table','figure']:(OUT/folder).mkdir(parents=True,exist_ok=True)
    args=build_tables();build_figures(*args)
    record('Supplementary Figure S1','Cross-Direction Confusion Matrices','Existing Phase 1 figure',
           ['checkpoint/E1/dorga/*/test_preds.npz',P1+'B_summary/b1_summary.csv'],
           'Experiment/Phase1/C_figures/c1_confusion.py',
           'Result/Phase1/C_figures/c1_confusion.png',
           'Legacy image only; English regeneration requires the missing patient prediction arrays.',
           'pending source predictions; not generated')
    for section,predicate in [('main_tables',lambda n:not n.startswith('S')),('supplementary_tables',lambda n:n.startswith('S'))]:
        (OUT/'table'/f'{section}.md').write_text('\n\n'.join(t for n,t in SECTIONS if predicate(n))+'\n',encoding='utf-8')
    (OUT/'figure'/'figure_legends.md').write_text('\n\n'.join(CAPTIONS)+'\n',encoding='utf-8')
    mapping=pd.DataFrame(MAP)
    (OUT/'mapping.md').write_text('# KJR artifact mapping\n\n'+md(mapping)+'\n',encoding='utf-8')
    mapping.to_csv(OUT/'mapping.csv',index=False,encoding='utf-8-sig')
    sources=sorted(set(s for m in MAP if m['status']=='generated' for s in m['source_files'].split('; ')))
    pd.DataFrame([dict(path=s,sha256=hashlib.sha256((ROOT/s).read_bytes()).hexdigest()) for s in sources]).to_csv(OUT/'source_manifest.csv',index=False)
    assert len(SECTIONS)==14 and len(CAPTIONS)==3
    print('Generated 5 main tables, 9 supplementary tables, 3 English figures, and provenance mapping.')


if __name__=='__main__':
    main()
