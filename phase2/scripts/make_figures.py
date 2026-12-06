#!/usr/bin/env python3
"""Export publication figures from completed frozen-protocol results only."""
import csv,json,os
from pathlib import Path
os.environ.setdefault('MPLCONFIGDIR','/private/tmp/iconi-phase2-mpl')
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
R=Path(__file__).resolve().parents[1];F=R/'figures';F.mkdir(exist_ok=True)
COLORS=['#0072B2','#E69F00','#009E73','#CC79A7'];NAMES=['A  Conventional','B  Structured','C  Fault specialists','D  Repeated control']
plt.rcParams.update({'font.family':'DejaVu Serif','font.size':9,'axes.titlesize':10,'axes.labelsize':9,'xtick.labelsize':8,'ytick.labelsize':8,'pdf.fonttype':42,'ps.fonttype':42,'svg.fonttype':'none','svg.hashsalt':'iconi-phase2-scientific-v1','axes.spines.top':False,'axes.spines.right':False,'savefig.dpi':450})
def csvread(name):return list(csv.DictReader((R/'metrics'/name).open()))
def save(fig,name):
 for ext in ['pdf','svg','png']:
  metadata={'Title':name,'CreationDate':None,'ModDate':None,'Creator':'ICONI Phase 2 analysis'} if ext=='pdf' else {'Date':None,'Title':name} if ext=='svg' else {'Software':'ICONI Phase 2 analysis'}
  fig.savefig(F/(name+'.'+ext),bbox_inches='tight',facecolor='white',metadata=metadata)
 plt.close(fig)
def main():
 overview=csvread('aggregate_metrics.csv');cost=csvread('computational_expenditure.csv');fault=csvread('fault_specific_metrics.csv');pairs=csvread('paired_comparisons.csv')
 x=np.arange(4);accuracy=np.array([float(r['accuracy'])*100 for r in overview]);lo=np.array([float(r['accuracy_cluster_ci_low'])*100 for r in overview]);hi=np.array([float(r['accuracy_cluster_ci_high'])*100 for r in overview])
 fig,ax=plt.subplots(figsize=(5.4,3.25),constrained_layout=True)
 ax.bar(x,accuracy,color=COLORS,width=.62,edgecolor='white',linewidth=.8);ax.errorbar(x,accuracy,yerr=np.vstack([accuracy-lo,hi-accuracy]),fmt='none',ecolor='#222222',capsize=4,lw=1.2)
 ax.axhline(75,color='#777777',ls='--',lw=1,label='Always-unsupported reference (75%)');ax.set_ylim(0,110);ax.set_yticks(np.arange(0,101,20));ax.set_xticks(x,labels=['A','B','C','D']);ax.set_ylabel('Claim verification accuracy (%)');ax.set_xlabel('Verification architecture');ax.set_title('Overall performance on 200 synthetic claims')
 for i,y in enumerate(accuracy):ax.text(i,hi[i]+2,f'{y:.1f}%',ha='center',va='bottom',fontsize=9)
 ax.legend(frameon=False,loc='lower left',fontsize=8);ax.grid(axis='y',alpha=.16);ax.set_axisbelow(True);save(fig,'fig1_overall_accuracy')
 classes=['supported','numerical_distortion','causal_distortion','scope_distortion','attribution_error','contradiction','unsupported_inference'];class_labels=['Supported (n=50)','Numerical (n=25)','Causal (n=25)','Scope* (n=25)','Attribution (n=25)','Contradiction (n=25)','Unsupported inference (n=25)']
 matrix=np.array([[float(next(r['accuracy_or_rejection_rate'] for r in fault if r['architecture']==a and r['fault_class']==c))*100 for a in 'ABCD'] for c in classes])
 fig,ax=plt.subplots(figsize=(6.1,3.7),constrained_layout=True);im=ax.imshow(matrix,vmin=0,vmax=100,cmap='cividis',aspect='auto');ax.set_xticks(range(4),labels=['A','B','C','D']);ax.set_yticks(range(7),labels=class_labels);ax.set_xlabel('Verification architecture');ax.set_title('Supported acceptance and fault rejection')
 for i in range(7):
  for j in range(4):ax.text(j,i,f'{matrix[i,j]:.0f}%',ha='center',va='center',color='white' if matrix[i,j]<45 else '#111111',fontsize=9)
 fig.colorbar(im,ax=ax,label='Correct decisions (%)',shrink=.9);save(fig,'fig2_fault_specific_performance')
 labels=[r['architecture_right']+' − '+r['architecture_left'] for r in pairs];d=np.array([float(r['difference_right_minus_left'])*100 for r in pairs]);low=np.array([float(r['cluster_bootstrap_ci_low'])*100 for r in pairs]);high=np.array([float(r['cluster_bootstrap_ci_high'])*100 for r in pairs]);y=np.arange(len(pairs))
 fig,ax=plt.subplots(figsize=(6.4,3.4),constrained_layout=True);ax.axvline(0,color='#777777',ls='--',lw=1);ax.errorbar(d,y,xerr=np.vstack([d-low,high-d]),fmt='o',color='#0072B2',capsize=4,lw=1.2,ms=5);ax.set_yticks(y,labels=labels);ax.invert_yaxis();ax.set_xlabel('Accuracy difference (percentage points; right − left)');ax.set_title('Paired differences with pointwise source-cluster 95% intervals');ax.grid(axis='x',alpha=.16)
 span=max(high.max()-low.min(),5);ax.set_xlim(low.min()-.15*span,high.max()+.6*span)
 for i,r in enumerate(pairs):ax.text(high.max()+.12*span,i,'Holm p = '+f"{float(r['holm_adjusted_cluster_p']):.3g}",va='center',fontsize=8)
 save(fig,'fig3_paired_comparisons')
 fig,axs=plt.subplots(1,3,figsize=(7.3,2.8),constrained_layout=True)
 calls=[int(r['logical_calls']) for r in cost];tokens=[(int(r['input_tokens'])+int(r['output_tokens']))/1000 for r in cost];hours=[float(r['worker_occupied_s'])/3600 for r in cost]
 for ax,values,title,ylabel in zip(axs,[calls,tokens,hours],['Invocations','API token expenditure','Occupied worker time'],['Calls','Input + output tokens (thousands)','Summed service time (hours)']):
  ax.bar(x,values,color=COLORS,width=.65);ax.set_xticks(x,labels=list('ABCD'));ax.set_ylabel(ylabel);ax.set_title(title);ax.grid(axis='y',alpha=.16);ax.set_axisbelow(True);ax.margins(y=.15)
  for i,v in enumerate(values):ax.text(i,v*1.025,f'{v:.1f}' if max(values)<100 else f'{v:.0f}',ha='center',va='bottom',fontsize=8)
 save(fig,'fig4_computational_expenditure')
 specialist=csvread('specialist_fault_matrix.csv');sp=classes[1:];matrix=np.array([[100*float(next(r['rejection_rate'] for r in specialist if r['specialist']==a and r['injected_class']==c)) for a in sp] for c in classes])
 fig,ax=plt.subplots(figsize=(7.3,4.2),constrained_layout=True);im=ax.imshow(matrix,vmin=0,vmax=100,cmap='cividis',aspect='auto');ax.set_xticks(range(6),labels=['Numerical','Causal','Scope','Attribution','Contradiction','Inference'],rotation=35,ha='right');ax.set_yticks(range(7),labels=class_labels);ax.set_xlabel('Fault-specific C specialist');ax.set_title('Specialist rejection patterns within architecture C')
 for i in range(7):
  for j in range(6):ax.text(j,i,f'{matrix[i,j]:.0f}',ha='center',va='center',color='white' if matrix[i,j]<45 else '#111111',fontsize=8)
 fig.colorbar(im,ax=ax,label='Calls rejecting the claim (%)',shrink=.9);save(fig,'figS1_specialist_rejections')
 captions={
 'fig1_overall_accuracy':'Accuracy on 200 frozen synthetic claims, with abstentions counted as errors. Error bars are 95% source-cluster bootstrap intervals (50 source clusters, 10000 resamples). The 75% line is a deterministic class-prevalence reference, not an additional model experiment. A conventional single pass; B structured single pass; C AND of six specialized fault checks; D AND of six general checks identical to A.',
 'fig2_fault_specific_performance':'Acceptance of 50 supported claims and rejection of 25 claims in each fault class. Values use the original frozen labels and approved uniform encoding recovery; per-class Wilson intervals are in fault_specific_metrics.csv. * All 25 scope examples were flagged for wording ambiguity by the independent blinded assistant review. Exclusion sensitivity is reported separately.',
 'fig3_paired_comparisons':'Paired right-minus-left accuracy differences on the same 200 claims. Pointwise intervals resample whole source clusters and are not simultaneous multiplicity-adjusted intervals. P-values use the prespecified source-level paired sign-flip test (20000 draws); Holm adjustment covers the six primary architecture comparisons. These are conditional synthetic-benchmark comparisons, not proof of generalization to published research.',
 'fig4_computational_expenditure':'Actual scientific invocation counts, API-reported token counts, and summed acquisition-to-response worker service time. Service-time sums are not experiment wall time or GPU kernel time; architectures ran concurrently on a shared heterogeneous worker pool. Prefix caching and CPU offloading were active. Sampled GPU energy and allocation details appear in computational_expenditure.csv and resource_totals.json.',
 'figS1_specialist_rejections':'Rejection rates for each fault-specific C call, grouped by the designated injected class. Diagonal rejection detects the intended fault; off-diagonal rejection may reflect false alarms or category overlap. C rejects an item if any of its six valid specialist calls rejects. Scope ambiguity and synthetic-template limitations apply.'}
 (F/'captions.json').write_text(json.dumps(captions,indent=2)+'\n');(F/'figure_manifest.json').write_text(json.dumps({'formats':['PDF vector with embedded fonts','SVG editable text','PNG 450 dpi'],'figures':list(captions),'source':'Frozen Phase 2 outputs; no extra inference calls'},indent=2)+'\n')
 print('Exported',len(captions),'figures in PDF, SVG and 450-dpi PNG.')
if __name__=='__main__':main()
