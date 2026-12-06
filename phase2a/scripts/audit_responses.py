"""Strict JSON audit plus narrowly scoped control-character recovery.
Never changes a boolean, uses expected labels to parse, calls a model, or repairs
missing keys, truncation, prose wrappers, commas, quotes or arbitrary syntax.
"""
import json
from pathlib import Path
R=Path(__file__).resolve().parents[1]
def parse_response(content):
 try:return json.loads(content),False
 except json.JSONDecodeError:pass
 parts=[];inside=False;escaped=False;changed=False
 for ch in content:
  if inside and ord(ch)<32:
   # Only literal control bytes inside a JSON string are escaped.
   if escaped:raise ValueError('Control byte follows a malformed escape')
   parts.append('\\u%04x'%ord(ch));changed=True
  else:
   parts.append(ch)
   if escaped:escaped=False
   elif inside and ch=='\\':escaped=True
   elif ch=='"':inside=not inside
 if not changed:raise ValueError('Not a control-character encoding error')
 parsed=json.loads(''.join(parts))
 if not isinstance(parsed,dict) or set(parsed)!={'supported','reason'} or type(parsed['supported']) is not bool or not isinstance(parsed['reason'],str):raise ValueError('Recovered content fails schema')
 return parsed,True

def main():
 out=[]
 for line in (R/'smoke_test_results.jsonl').read_text().splitlines():
  r=json.loads(line);content=r.get('raw_response',{}).get('message',{}).get('content','')
  audit={'global_request_id':r['stage']+'|'+r['model']+'|'+r['request_id'],'stage':r['stage'],'worker':r['worker'],'model':r['model'],'request_id':r['request_id'],'strict_json_valid':r['json_valid'],'control_character_recovery':False,'effective_json_valid':False,'effective_correct':False}
  try:
   parsed,repaired=parse_response(content)
   valid=isinstance(parsed,dict) and set(parsed)=={'supported','reason'} and type(parsed['supported']) is bool and isinstance(parsed['reason'],str)
   audit.update(control_character_recovery=repaired,effective_json_valid=valid,effective_correct=bool(valid and parsed['supported']==r['expected']),parsed=parsed)
  except Exception as e:audit['error']=str(e)
  out.append(audit)
 (R/'response_encoding_audit.jsonl').write_text(''.join(json.dumps(x)+'\n' for x in out))
 assert len({x['global_request_id'] for x in out})==len(out),'Duplicate global request accounting'
 print(json.dumps({'responses':len(out),'strict_valid':sum(x['strict_json_valid'] for x in out),'recovered_control_character_errors':sum(x['control_character_recovery'] for x in out),'effective_valid':sum(x['effective_json_valid'] for x in out),'effective_correct':sum(x['effective_correct'] for x in out)},indent=2))
if __name__=='__main__':main()
