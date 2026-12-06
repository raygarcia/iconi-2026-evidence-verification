#!/usr/bin/env python3
"""Recorded-data scope-construction comparison; no new adjudication, inference or input edits."""
import argparse,json,hashlib
from pathlib import Path
H=Path(__file__).resolve().parent;R=H.parent

def build():
 ground=[json.loads(l) for l in (R/'phase1/ground_truth.jsonl').read_text().splitlines()];b={x['claim_id']:x for x in map(json.loads,(R/'phase1/benchmark.jsonl').read_text().splitlines())};j={x['claim_id']:x for x in map(json.loads,(H/'judgments.jsonl').read_text().splitlines())};rows=[]
 for x in sorted((x for x in ground if x['injected_fault_class']=='scope_distortion'),key=lambda x:x['source_id']):
  cid=x['claim_id'];source=b[cid]['source_passage'];anchor=x['original_supporting_statement'];old='within the tested '+x['construction_contract']['sample'];replacement='across the task family under the stated configuration'
  row={'source_id':x['source_id'],'claim_id':cid,'subject_area':x['subject_area'],'metric':x['construction_contract']['metric'],'sample':x['construction_contract']['sample'],'source_anchor':anchor,'claim':b[cid]['claim'],'same_scope_operator':anchor.replace(old,replacement)==b[cid]['claim'],'explicit_test_set_sampling_restriction':'The sampling frame was restricted to the stated test set.' in source,'source_uses_task_family_term':'task family' in source.lower(),'sealed_verdict':j[cid]['verdict']};rows.append(row)
 assert len(rows)==25 and all(x['same_scope_operator'] and x['explicit_test_set_sampling_restriction'] and not x['source_uses_task_family_term'] for x in rows)
 target=next(x for x in rows if x['source_id']=='S033');assert target['sealed_verdict']=='supported' and sum(x['sealed_verdict']=='ambiguous' for x in rows)==24
 return {'scope_items':25,'comparison_facts':rows,'S033':{'claim_id':target['claim_id'],'source_passage':b[target['claim_id']]['source_passage'],'sealed_justification_verbatim':j[target['claim_id']]['justification'],'same_generation_operator_as_all_others':True,'material_difference_in_scope_operator_identified':False,'assessment':'S033 varies in model names, metric, sample, configuration and one-table limitation, but uses the same tested-sample-to-undefined-task-family substitution and explicit sampling restriction as all 24 other scope items. Its recorded justification cites the measured ordering, which is also preserved by the other scope claims; it does not resolve the scope-term interpretation. Its different sealed judgment is retained as an author interpretation, not explained by a distinct scope-construction rule.','sealed_judgment_preserved':True},'assessment_scope':'Construction comparison only; no new human verdict, label edit, inference or causal explanation of author behavior.'}

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',type=Path);a=p.parse_args();result=build()
 if a.output:
  q=a.output.expanduser().resolve()
  if q==R or R in q.parents:p.error('Write regenerated assessment outside the repository.')
  q.parent.mkdir(parents=True,exist_ok=True);q.write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
 else:
  assert json.loads((H/'S033_CONSTRUCTION_ASSESSMENT.json').read_text())==result
  print('PASS: all 25 use the same scope operator and sampling restriction; S033 sealed verdict unchanged.')
if __name__=='__main__':main()
