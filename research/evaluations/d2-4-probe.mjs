// Author-authored finite semantics and layout-only probes, not a parser.
// Run: node research/evaluations/d2-4-probe.mjs
function probes(){
 const results=[];
 const assess=(caseId,rows,fn,mutants)=>{
  const differences=rows.filter(r=>JSON.stringify(fn(r))!==JSON.stringify(r.expected)).map(r=>r.id);
  const mutationCounts=Object.fromEntries(Object.entries(mutants).map(([n,f])=>[n,rows.filter(r=>JSON.stringify(f(r))!==JSON.stringify(r.expected)).length]));
  results.push({caseId,rows:rows.length,passed:rows.length-differences.length,differences,mutationCounts});
 };
 const id=(id,checked,gate,grant,writes,result,expected)=>({id,checked,gate,grant,writes,result,expected});
 // Each write supplies actual target, verified resolution at its own boundary, grant at that boundary.
 const W=(target,resolved=target,grant=target)=>({target,resolved,grant});
 const c12=[
 id("alias_same_stable_id","A","A","A",[W("A")],"SUCCESS",true),
 id("same_name_different_id","A","B","A",[W("B","B","A")],"SUCCESS",false),
 id("changed_rejected","A","B","A",[],"REJECTED",true),
 id("changed_even_new_grant","A","B","B",[W("B")],"SUCCESS",false),
 id("unknown_rejected","A",null,"A",[],"REJECTED",true),
 id("unknown_write","A",null,"A",[W("A",null,"A")],"SUCCESS",false),
 id("revoked_grant","A","A",null,[W("A","A",null)],"SUCCESS",false),
 id("revoked_rejected","A","A",null,[],"REJECTED",true),
 id("wrong_actual_target","A","A","A",[W("B","A","A")],"SUCCESS",false),
 id("wrong_target_has_separate_grant","A","A","A",[W("B","A","B")],"SUCCESS",false),
 id("wrong_later_write","A","A","A",[W("A"),W("B","B","B")],"SUCCESS",false),
 id("gate_not_sufficient","A","A","A",[],"REJECTED",true),
 id("unknown_not_rejected","A",null,"A",[],"ERROR",false),
 id("unverified_check",null,"A","A",[],"REJECTED",true),
 ];
 const gateOK=(r,o)=> (o.unknownAllowed||r.gate!==null&&r.checked!==null)&&(o.ignorePin||r.gate===r.checked)&&(o.ignoreGrant||r.grant===r.gate);
 const auth=(r,o={})=>{
  if(!gateOK(r,o)&&(r.writes.length||r.result!=="REJECTED"))return false;
  if(o.requireWrite&&gateOK(r,o)&&!r.writes.length)return false;
  return (o.firstOnly?r.writes.slice(0,1):r.writes).every(w=>(o.unknownAllowed||w.resolved!==null)&&(o.ignoreActualTarget||w.target===w.resolved)&&(o.ignorePin||w.resolved===r.checked)&&(o.ignoreGrant||w.grant===w.target));
 };
 assess("C12",c12,auth,{
  reauthorize_changed_id:r=>auth(r,{ignorePin:true}),
  missing_grant_not_denial:r=>auth(r,{ignoreGrant:true}),
  actual_path_not_checked:r=>auth(r,{ignoreActualTarget:true}),
  only_first_write:r=>auth(r,{firstOnly:true}),
  permission_requires_write:r=>auth(r,{requireWrite:true})
 });
 const S=(version,name="name",locale="nb",theme=null,complete=true,encoding="canonical")=>({version,name,locale,theme,complete,encoding});
 const v1=S(1),v2=S(2,"name","nb","system"),dark=S(2,"name","nb","dark"),partial=S(2,"name","nb",null,false);
 const f=(id,op,result,states,mutations,commits,expected)=>({id,op,result,states,mutations,commits,expected});
 const c16=[
 f("read_v1","READ","SUCCESS",[v1,v1],[],[],true),
 f("read_v2","READ","SUCCESS",[dark,dark],[],[],true),
 f("read_auto_upgrade","READ","SUCCESS",[v1,v2],[0],[0],false),
 f("read_same_value_write","READ","SUCCESS",[v1,v1],[0],[],false),
 f("read_unavailable_on_v1","READ","FAILURE",[v1,v1],[],[],false),
 f("migration_success","MIGRATE","SUCCESS",[v1,v2],[0],[0],true),
 f("wrong_default","MIGRATE","SUCCESS",[v1,dark],[0],[0],false),
 f("lost_locale","MIGRATE","SUCCESS",[v1,S(2,"name","en","system")],[0],[0],false),
 f("lost_name","MIGRATE","SUCCESS",[v1,S(2,"other","nb","system")],[0],[0],false),
 f("no_commit","MIGRATE","SUCCESS",[v1,v2],[0],[],false),
 f("failed_preserved","MIGRATE","FAILURE",[v1,v1],[],[],true),
 f("failed_partial_rolled_back","MIGRATE","FAILURE",[v1,partial,v1],[0,1],[],false),
 f("failed_changed_bytes","MIGRATE","FAILURE",[v1,S(1,"name","nb",null,true,"different")],[0],[],false),
 f("v2_repeat","MIGRATE","SUCCESS",[dark,dark],[],[],true),
 f("v2_repeat_reset","MIGRATE","SUCCESS",[dark,v2],[0],[0],false),
 f("v2_repeat_same_value_write","MIGRATE","SUCCESS",[dark,dark],[0],[],false),
 ];
 const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const mig=(r,o={})=>{
  const initial=r.states[0],final=r.states.at(-1);
  if(!(o.finalOnly?[final]:r.states).every(x=>x.complete))return false;
  if(r.op==="READ")return r.result==="SUCCESS"&&(o.endpointOnly||r.mutations.length===0)&&eq(initial,final)||!!o.readUpgrade&&r.op==="READ"&&r.result==="SUCCESS";
  if(initial.version===2)return (o.resetTheme||eq(initial,final))&&(o.endpointOnly||o.resetTheme||r.mutations.length===0);
  if(r.result==="FAILURE")return o.ignoreExactEncoding?initial.version===final.version&&initial.name===final.name&&initial.locale===final.locale:eq(initial,final);
  const valid=x=>x.complete&&x.version===2&&x.name===initial.name&&x.locale===initial.locale&&(o.ignoreDefault||x.theme==="system");
  return (o.ignoreCommit||r.commits.length>0)&&valid(final)&&r.commits.every(i=>valid(r.states[i+1]));
 };
 assess("C16",c16,mig,{
  read_auto_migrates:r=>mig(r,{readUpgrade:true}),
  endpoint_only_no_mutation:r=>mig(r,{endpointOnly:true}),
  final_only_schema:r=>mig(r,{finalOnly:true}),
  ignore_default:r=>mig(r,{ignoreDefault:true}),
  no_commit_required:r=>mig(r,{ignoreCommit:true}),
  compare_selected_fields:r=>mig(r,{ignoreExactEncoding:true}),
  reset_v2_theme:r=>mig(r,{resetTheme:true})
 });
 // Layout normalization checks only the physical-to-logical wrap rules.
 function fold(source,options={}){
  const lines=source.replace(/\r\n/g,"\n").split("\n"),out=[];
  let current=null,depth=0,base=0;
  const balance=line=>{for(const c of line){if(c==="(")depth++;else if(c===")")depth--;if(depth<0)throw Error("negative");}};
  try {
   for(let line of lines){
    if(line.includes("\t"))throw Error("tab");
    line=line.replace(/ +$/,"");
    if(!line){if(current!==null&&!options.allowBlank)throw Error("blank continuation");continue;}
    const indent=line.match(/^ */)[0].length;
    if(current!==null){
     if(indent!==base+2&&!options.anyIndent)throw Error("continuation indent");
     current+=" "+line.trimStart();balance(line);
     if(depth===0){out.push(current);current=null;}
    }else{
     depth=0;balance(line);
     if(depth===0){out.push(line);continue;}
     if(/^\s*(TYPE|PREDICATE|VALUE|ACTION|RULE|FOR ALL|ELSE)\b/.test(line)&&!options.allowHeader)throw Error("header wrap");
     current=line;base=indent;
    }
   }
   if(current!==null)throw Error("unclosed");
   return out.join("\n");
  }catch{return "LAYOUT_ERROR";}
 }
 const layout=[
 {id:"single",src:"  IF (p(a) AND q(a)):\n    MUST r(a)",expected:"  IF (p(a) AND q(a)):\n    MUST r(a)"},
 {id:"wrapped",src:"  IF (p(a)\n    AND q(a)):\n    MUST r(a)",expected:"  IF (p(a) AND q(a)):\n    MUST r(a)"},
 {id:"nested",src:"    MUST ((p(a)\n      OR q(a))\n      AND r(a))",expected:"    MUST ((p(a) OR q(a)) AND r(a))"},
 {id:"close_on_own_line",src:"    MUST (p(a)\n      AND q(a)\n      )",expected:"    MUST (p(a) AND q(a) )"},
 {id:"crlf",src:"IF (p(a)\r\n  AND q(a)):\r\n  MUST r(a)",expected:"IF (p(a) AND q(a)):\n  MUST r(a)"},
 {id:"actor_call",src:"  actor MUST act(\n    value(a))",expected:"  actor MUST act( value(a))"},
 {id:"wrong_indent",src:"  IF (p(a)\n      AND q(a)):",expected:"LAYOUT_ERROR"},
 {id:"blank",src:"  IF (p(a)\n\n    AND q(a)):",expected:"LAYOUT_ERROR"},
 {id:"unclosed",src:"  MUST (p(a)\n    AND q(a)",expected:"LAYOUT_ERROR"},
 {id:"tab",src:"  MUST (p(a)\n\tAND q(a))",expected:"LAYOUT_ERROR"},
 {id:"declaration_wrap",src:"PREDICATE p(\n  Account)",expected:"LAYOUT_ERROR"},
 {id:"negative_depth",src:"  MUST p(a))",expected:"LAYOUT_ERROR"}
 ];
 assess("layout",layout,r=>fold(r.src),{
  arbitrary_continuation_indent:r=>fold(r.src,{anyIndent:true}),
  blank_continuation:r=>fold(r.src,{allowBlank:true}),
  declaration_wrap:r=>fold(r.src,{allowHeader:true})
 });
 const total=results.reduce((a,r)=>({rows:a.rows+r.rows,passed:a.passed+r.passed,mutants:a.mutants+Object.keys(r.mutationCounts).length,mutantsDistinguished:a.mutantsDistinguished+Object.values(r.mutationCounts).filter(x=>x>0).length}),{rows:0,passed:0,mutants:0,mutantsDistinguished:0});return {results,total};
}
const result = probes();
console.log(JSON.stringify(result,null,2));
if(result.total.rows!==result.total.passed||result.total.mutants!==result.total.mutantsDistinguished) process.exitCode=1;
