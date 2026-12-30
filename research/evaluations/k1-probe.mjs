// D2.2 finite manually encoded semantic probes; not a parser or conformance suite.
// Run: node research/evaluations/k1-probe.mjs
function probe(){
  const results=[];
  const add=(id,cases,check,mutations)=>{
    const rows=cases.map(c=>({id:c.id,expected:c.expected,actual:check(c)}));
    const mismatches=rows.filter(c=>c.expected!==c.actual);
    const mutationCounts=Object.fromEntries(Object.entries(mutations).map(([name,fn])=>[name,cases.filter(c=>fn(c)!==c.expected).length]));
    results.push({caseId:id,rows:rows.length,passed:rows.length-mismatches.length,mismatches,mutationCounts});
  };
  // C01: state numbers stand for complete, distinct store images (not counts).
  const c01=[
    {id:"valid_success",v:"VALID",events:["validate","write_ok","accepted"],images:[0,0,1,1],expected:true},
    {id:"invalid_clean",v:"INVALID",events:["validate","invalid"],images:[0,0,0],expected:true},
    {id:"invalid_restored",v:"INVALID",events:["write","validate","rollback","invalid"],images:[0,1,1,0,0],expected:false},
    {id:"invalid_rollback_after_validation",v:"INVALID",events:["validate","write","rollback","invalid"],images:[0,0,1,0,0],expected:false},
    {id:"invalid_same_value_write",v:"INVALID",events:["validate","write","invalid"],images:[0,0,0,0],expected:false},
    {id:"success_before_validation",v:"VALID",events:["write_ok","validate","accepted"],images:[0,1,1,1],expected:false},
    {id:"accepted_before_success",v:"VALID",events:["validate","accepted","write_ok"],images:[0,0,0,1],expected:false},
    {id:"failed_unchanged",v:"VALID",events:["validate","write_failed","error"],images:[0,0,0,0],expected:true},
    {id:"failed_rolled_back",v:"VALID",events:["validate","write","rollback","write_failed","error"],images:[0,1,0,0,0,0],expected:true},
    {id:"failed_left_mutation",v:"VALID",events:["validate","write_failed","error"],images:[0,1,1,1],expected:false},
    {id:"accepted_without_success",v:"VALID",events:["validate","accepted"],images:[0,0,0],expected:false},
    {id:"missing_validation",v:"INVALID",events:["invalid"],images:[0,0],expected:false},
    {id:"wrong_invalid_response",v:"INVALID",events:["validate","error"],images:[0,0,0],expected:false},
  ];
  const upload=(c,opt={})=>{
    const ev=c.events;
    const writes=new Set(["write","write_ok","write_failed","rollback"]);
    const endSame=c.images[0]===c.images.at(-1);
    const before=(kind,i)=>ev.slice(0,i).includes(kind);
    if(!opt.allowMissingValidation&&!ev.includes("validate"))return false;
    if(!opt.ignoreWriteOrder&&ev.some((k,i)=>writes.has(k)&&!before("validate",i)))return false;
    if(c.v==="INVALID"){
      if(!ev.includes("invalid")||!endSame)return false;
      if(!opt.endpointOnly&&ev.some(k=>writes.has(k)))return false;
    }
    if(ev.some((k,i)=>k==="write_ok"&&c.v==="VALID"&&!(opt.ignoreAcceptOrder?ev.includes("accepted"):ev.slice(i+1).includes("accepted"))))return false;
    if(ev.some((k,i)=>k==="accepted"&&(c.v!=="VALID"||!(opt.ignoreAcceptOrder?ev.includes("write_ok"):before("write_ok",i)))))return false;
    if(ev.includes("write_failed")&&(!ev.includes("error")||(!opt.ignoreFailureState&&!endSame)))return false;
    return true;
  };
  add("C01",c01,upload,{
    endpoint_not_no_mutation:c=>upload(c,{endpointOnly:true}),
    ignore_validation_order:c=>upload(c,{ignoreWriteOrder:true}),
    ignore_response_order:c=>upload(c,{ignoreAcceptOrder:true}),
    ignore_failed_state:c=>upload(c,{ignoreFailureState:true}),
    missing_validation_vacuity:c=>upload(c,{allowMissingValidation:true}),
  });
  // C04: normalized rational pairs stand for exact amount observations.
  const c04=[
    {id:"legacy_pair",ev:1,pv:1,raw:100,admit:true,env:[1],pay:[{v:1,amount:[100,1]}],pub:[{id:"s",ev:1,pv:1}],reject:false,expected:true},
    {id:"new_legacy_pair",ev:2,pv:1,raw:100,admit:true,env:[2],pay:[{v:1,amount:[100,1]}],pub:[{id:"s",ev:2,pv:1}],reject:false,expected:true},
    {id:"new_pair",ev:2,pv:2,raw:100,admit:true,env:[2],pay:[{v:2,amount:[1,1]}],pub:[{id:"s",ev:2,pv:2}],reject:false,expected:true},
    {id:"fractional_pair",ev:2,pv:2,raw:125,admit:true,env:[2],pay:[{v:2,amount:[5,4]}],pub:[{id:"s",ev:2,pv:2}],reject:false,expected:true},
    {id:"wrong_inner_decoder",ev:2,pv:1,raw:100,admit:true,env:[2],pay:[{v:2,amount:[1,1]}],pub:[{id:"s",ev:2,pv:1}],reject:false,expected:false},
    {id:"wrong_amount",ev:2,pv:2,raw:100,admit:true,env:[2],pay:[{v:2,amount:[100,1]}],pub:[{id:"s",ev:2,pv:2}],reject:false,expected:false},
    {id:"rewrite_versions",ev:2,pv:1,raw:100,admit:true,env:[2],pay:[{v:1,amount:[100,1]}],pub:[{id:"s",ev:2,pv:2}],reject:false,expected:false},
    {id:"rewrite_identity",ev:2,pv:1,raw:100,admit:true,env:[2],pay:[{v:1,amount:[100,1]}],pub:[{id:"t",ev:2,pv:1}],reject:false,expected:false},
    {id:"unsupported_rejected",ev:1,pv:2,raw:100,admit:false,env:[],pay:[],pub:[],reject:true,expected:true},
    {id:"unsupported_missing_reject",ev:2,pv:3,raw:100,admit:false,env:[],pay:[],pub:[],reject:false,expected:false},
    {id:"unsupported_published",ev:2,pv:3,raw:100,admit:true,env:[2],pay:[{v:2,amount:[1,1]}],pub:[{id:"s",ev:2,pv:3}],reject:false,expected:false},
    {id:"publication_without_decode",ev:2,pv:1,raw:100,admit:true,env:[],pay:[],pub:[{id:"s",ev:2,pv:1}],reject:false,expected:false},
    {id:"valid_not_admitted",ev:2,pv:1,raw:100,admit:false,env:[],pay:[],pub:[],reject:false,expected:true},
  ];
  const gcd=(a,b)=>b===0?Math.abs(a):gcd(b,a%b);
  const rational=(n,d)=>{const g=gcd(n,d);return [n/g,d/g];};
  const importOk=(c,opt={})=>{
    const allowed=(c.ev===1&&c.pv===1)||(c.ev===2&&(c.pv===1||c.pv===2));
    if(!allowed)return opt.fallback?true:!c.admit&&c.reject&&c.pub.length===0;
    if(opt.requireAdmission&&!c.admit)return false;
    if(c.env.some(v=>v!==c.ev))return false;
    const expectedVersion=opt.useOuter?c.ev:c.pv;
    const expectedAmount=rational(c.raw,expectedVersion===1?1:100);
    if(c.pay.some(d=>d.v!==expectedVersion||(!opt.ignoreAmount&&JSON.stringify(d.amount)!==JSON.stringify(expectedAmount))))return false;
    if(c.pub.length&&!opt.ignoreDecode&&(!c.env.length||!c.pay.length))return false;
    if(!opt.ignorePin&&c.pub.some(p=>p.id!=="s"||p.ev!==c.ev||p.pv!==c.pv))return false;
    return true;
  };
  add("C04",c04,importOk,{
    use_outer_version:c=>importOk(c,{useOuter:true}),
    ignore_decoded_amount:c=>importOk(c,{ignoreAmount:true}),
    rewrite_source_pin:c=>importOk(c,{ignorePin:true}),
    unsupported_fallback:c=>importOk(c,{fallback:true}),
    skip_decode:c=>importOk(c,{ignoreDecode:true}),
    permission_requires_admission:c=>importOk(c,{requireAdmission:true}),
  });
  // C06: each array entry is one complete observable boundary.
  const S=(s,r="",receipt=false)=>({s,r,receipt});
  const c06=[
    {id:"draft_only",states:[S("DRAFT")],expected:true},
    {id:"normal_send",states:[S("DRAFT"),S("READY"),S("SENT","a",true)],expected:true},
    {id:"draft_cancel",states:[S("DRAFT"),S("CANCELLED"),S("CANCELLED")],expected:true},
    {id:"ready_cancel",states:[S("DRAFT"),S("READY"),S("CANCELLED")],expected:true},
    {id:"initial_not_draft",states:[S("READY")],expected:false},
    {id:"skip_ready",states:[S("DRAFT"),S("SENT","a",true)],expected:false},
    {id:"missing_receipt",states:[S("DRAFT"),S("READY"),S("SENT","a",false)],expected:false},
    {id:"late_receipt",states:[S("DRAFT"),S("READY"),S("SENT","a",false),S("SENT","a",true)],expected:false},
    {id:"recipient_changed",states:[S("DRAFT"),S("READY"),S("SENT","a",true),S("SENT","b",true)],expected:false},
    {id:"cancelled_reopened",states:[S("DRAFT"),S("CANCELLED"),S("READY")],expected:false},
    {id:"ready_back_to_draft",states:[S("DRAFT"),S("READY"),S("DRAFT")],expected:false},
    {id:"recipient_absent",states:[S("DRAFT"),S("READY"),S("SENT","",true)],expected:false},
    {id:"sent_unchanged",states:[S("DRAFT"),S("READY"),S("SENT","a",true),S("SENT","a",true)],expected:true},
  ];
  const life=(c,opt={})=>{
    const ss=c.states;
    if(ss[0].s!=="DRAFT"||opt.requireEvent&&ss.length===1)return false;
    const allowed={DRAFT:["DRAFT","READY","CANCELLED"],READY:["READY","SENT","CANCELLED"],SENT:["SENT"],CANCELLED:["CANCELLED"]};
    if(opt.skipReady)allowed.DRAFT.push("SENT");
    if(opt.reopen)allowed.CANCELLED.push("READY");
    if((opt.finalOnly?[ss.at(-1)]:ss).some(s=>s.s==="SENT"&&(!s.r||!s.receipt)))return false;
    return ss.every((s,i)=>i===0||allowed[ss[i-1].s].includes(s.s)&&(opt.ignoreRecipient||ss[i-1].s!=="SENT"||s.r===ss[i-1].r));
  };
  add("C06",c06,life,{
    allow_direct_send:c=>life(c,{skipReady:true}),
    endpoint_only_invariant:c=>life(c,{finalOnly:true}),
    recipient_presence_only:c=>life(c,{ignoreRecipient:true}),
    reopen_cancelled:c=>life(c,{reopen:true}),
    transition_required:c=>life(c,{requireEvent:true}),
  });
  // C10: check event is actual establishment of the version-independent size policy.
  const c10=[
    {id:"valid_process",count:100,bytes:1048576,events:["check","process"],expected:true},
    {id:"valid_may_not_process",count:1,bytes:1010000,events:["check"],expected:true},
    {id:"valid_late_check",count:1,bytes:1000,events:["process","check"],expected:false},
    {id:"valid_missing_check",count:1,bytes:1000,events:["process"],expected:false},
    {id:"invalid_count_reject",count:101,bytes:1000,events:["reject"],expected:true},
    {id:"invalid_bytes_reject",count:1,bytes:1048577,events:["check","reject"],expected:true},
    {id:"invalid_process_before_reject",count:0,bytes:1000,events:["check","process","reject"],expected:false},
    {id:"invalid_process_after_reject",count:101,bytes:1000,events:["check","reject","process"],expected:false},
    {id:"invalid_missing_reject",count:0,bytes:1000,events:["check"],expected:false},
  ];
  const batch=(c,opt={})=>{
    const valid=c.count>=1&&c.count<=100&&c.bytes<=1048576;
    if(!valid)return c.events.includes("reject")&&(opt.allowInvalidProcessing||!c.events.includes("process"));
    if(opt.requireProcessing&&!c.events.includes("process"))return false;
    return c.events.every((e,i)=>e!=="process"||(opt.ignoreOrder?c.events.includes("check"):c.events.slice(0,i).includes("check")));
  };
  add("C10",c10,batch,{
    check_existence_only:c=>batch(c,{ignoreOrder:true}),
    rejected_but_processed:c=>batch(c,{allowInvalidProcessing:true}),
    permission_as_obligation:c=>batch(c,{requireProcessing:true}),
  });
  const total=results.reduce((a,r)=>({rows:a.rows+r.rows,passed:a.passed+r.passed,mutants:a.mutants+Object.keys(r.mutationCounts).length,mutantsDistinguished:a.mutantsDistinguished+Object.values(r.mutationCounts).filter(n=>n>0).length}),{rows:0,passed:0,mutants:0,mutantsDistinguished:0});
  return {results,total};
}
const result = probe();
console.log(JSON.stringify(result, null, 2));
if (result.total.rows !== result.total.passed || result.total.mutants !== result.total.mutantsDistinguished) process.exitCode = 1;
