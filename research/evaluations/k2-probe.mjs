// D2.3 finite hand-encoded observations; not a parser, model checker or conformance suite.
// Run: node research/evaluations/k2-probe.mjs
function probe(){
  const results=[];
  const add=(caseId,fixtures,check,mutations)=>{
    const rows=fixtures.map(c=>({id:c.id,expected:c.expected,actual:check(c)}));
    const mismatches=rows.filter(r=>JSON.stringify(r.expected)!==JSON.stringify(r.actual));
    const mutationCounts=Object.fromEntries(Object.entries(mutations).map(([name,fn])=>[name,fixtures.filter(c=>JSON.stringify(fn(c))!==JSON.stringify(c.expected)).length]));
    results.push({caseId,rows:rows.length,passed:rows.length-mismatches.length,mismatches,mutationCounts});
  };
  // C07: owners are the actual visible state after an event, not an inferred winner.
  const E=(kind,claim,extra={})=>({kind,claim,...extra});
  const prefix=[E("invoke","A"),E("invoke","B")];
  const end=(a,b)=>[E("reply","A",{result:a}),E("reply","B",{result:b})];
  const commit=(claim,owners=[claim],compare=true)=>E("assign",claim,{compare,owners});
  const c07=[
    {id:"a_wins",events:[...prefix,commit("A"),...end("WON","BUSY")],expected:true},
    {id:"b_wins",events:[...prefix,commit("B"),...end("BUSY","WON")],expected:true},
    {id:"preliminary_reads_then_atomic",events:[...prefix,E("read","A"),E("read","B"),commit("A"),...end("WON","BUSY")],expected:true},
    {id:"both_read_both_win",events:[...prefix,E("read","A"),E("read","B"),commit("A",["A"],false),commit("B",["B"],false),...end("WON","WON")],expected:false},
    {id:"separate_authoritative_check",events:[...prefix,E("read","A"),commit("A",["A"],false),...end("WON","BUSY")],expected:false},
    {id:"no_winner",events:[...prefix,...end("BUSY","BUSY")],expected:false},
    {id:"winner_no_assignment",events:[...prefix,...end("WON","BUSY")],expected:false},
    {id:"wrong_owner",events:[...prefix,commit("A",["B"]),...end("WON","BUSY")],expected:false},
    {id:"busy_assigns",events:[...prefix,commit("A"),commit("B",["B"]),...end("WON","BUSY")],expected:false},
    {id:"visible_dual_owner",events:[...prefix,commit("A",["A","B"]),E("observe",null,{owners:["A"]}),...end("WON","BUSY")],expected:false},
    {id:"assignment_after_reply",events:[...prefix,E("reply","A",{result:"WON"}),commit("A"),E("reply","B",{result:"BUSY"})],expected:false},
  ];
  const slot=(c,opt={})=>{
    const es=c.events;
    const wins=["A","B"].filter(x=>es.some(e=>e.kind==="reply"&&e.claim===x&&e.result==="WON"));
    const snapshots=[[]];for(const e of es)snapshots.push(e.owners??snapshots.at(-1));
    if(opt.lastWriter)return wins.length>=1&&snapshots.at(-1).length===1;
    if(wins.length!==1)return false;
    if(!opt.finalOnly&&snapshots.some(s=>s.length>1))return false;
    if(snapshots.at(-1).length!==1||(!opt.ignoreOwner&&snapshots.at(-1)[0]!==wins[0]))return false;
    for(const claim of ["A","B"]){
      const invoke=es.findIndex(e=>e.kind==="invoke"&&e.claim===claim);
      const reply=es.findIndex(e=>e.kind==="reply"&&e.claim===claim);
      const assignments=es.flatMap((e,i)=>e.kind==="assign"&&e.claim===claim?[i]:[]);
      if(claim!==wins[0]){if(assignments.length)return false;continue;}
      if(assignments.length!==1)return false;
      const i=assignments[0],e=es[i];
      if(!e.compare&&!(opt.separateCheck&&es.slice(invoke+1,i).some(x=>x.kind==="read"&&x.claim===claim)))return false;
      if(!opt.ignoreInterval&&!(invoke<i&&i<reply))return false;
      if(snapshots[i].length!==0||(!opt.ignoreOwner&&!snapshots[i+1].includes(claim)))return false;
    }
    // State changes cannot be hidden as unrelated observations. The mutant
    // deliberately checks only endpoint invariants and ignores hidden changes.
    return opt.finalOnly||es.every((e,i)=>e.kind==="assign"||JSON.stringify(snapshots[i])===JSON.stringify(snapshots[i+1]));
  };
  add("C07",c07,slot,{
    last_writer_wins:c=>slot(c,{lastWriter:true}),
    separate_check_then_assign:c=>slot(c,{separateCheck:true}),
    final_state_only:c=>slot(c,{finalOnly:true}),
    ignore_owner_identity:c=>slot(c,{ignoreOwner:true}),
    ignore_invocation_response_boundary:c=>slot(c,{ignoreInterval:true})
  });
  // C08: fixture state is supplied explicitly, independent of the checked rules.
  const record=(id,payload,receipt,key="r-"+id)=>({id,payload,receipt,key});
  const item=(id,payload,key="q-"+id)=>({id,payload,key});
  const R=record("c","p","receipt-c"),Q=item("c","p");
  const D=record("d","p","receipt-c"),DQ=item("d","p");
  const begin=(attempt,id="c",payload="p")=>({kind:"begin",attempt,id,payload});
  const commitE=(attempt,records=[R],items=[Q])=>({kind:"commit",attempt,records,items});
  const ack=(attempt,receipt="receipt-c")=>({kind:"ack",attempt,receipt});
  const conflict=attempt=>({kind:"conflict",attempt});
  const crash={kind:"crash"};
  const recovery=(actualRecords=[R],actualItems=[Q],success=true)=>({kind:"recovery",actualRecords,actualItems,success});
  const c08=[
    {id:"commit_ack_recovery",events:[begin("a"),commitE("a"),ack("a"),crash,recovery()],expected:true},
    {id:"commit_crash_before_ack_retry",events:[begin("a"),commitE("a"),crash,recovery(),begin("b"),ack("b")],expected:true},
    {id:"crash_before_commit_retry",events:[begin("a"),crash,recovery([],[]),begin("b"),commitE("b"),ack("b")],expected:true},
    {id:"conflict_no_effect",events:[begin("a"),commitE("a"),ack("a"),begin("b","c","different"),conflict("b")],expected:true},
    {id:"ack_before_durable",events:[begin("a"),ack("a"),crash,recovery([],[])],expected:false},
    {id:"commit_partial_record_only",events:[begin("a"),commitE("a",[R],[]),ack("a")],expected:false},
    {id:"lost_item_recovery",events:[begin("a"),commitE("a"),ack("a"),crash,recovery([R],[])],expected:false},
    {id:"lost_receipt_recovery",events:[begin("a"),commitE("a"),ack("a"),crash,recovery([record("c","p","bad")],[Q])],expected:false},
    {id:"terminal_recovery_failure",events:[begin("a"),commitE("a"),ack("a"),crash,recovery([],[],false)],expected:false},
    {id:"retry_wrong_receipt",events:[begin("a"),commitE("a"),ack("a"),begin("b"),ack("b","new-receipt")],expected:false},
    {id:"retry_duplicate_then_removed",events:[begin("a"),commitE("a"),ack("a"),begin("b"),{kind:"enqueue",attempt:"b",items:[Q,item("c","p","q-extra")]},{kind:"mutate",attempt:"b",items:[Q]},ack("b")],expected:false},
    {id:"conflict_same_value_mutation",events:[begin("a"),commitE("a"),ack("a"),begin("b","c","different"),{kind:"mutate",attempt:"b",records:[R],items:[Q]},conflict("b")],expected:false},
    {id:"conflict_wrong_success",events:[begin("a"),commitE("a"),ack("a"),begin("b","c","different"),ack("b")],expected:false},
    {id:"distinct_id_wrong_reuse",events:[begin("a","d"),commitE("a",[D],[DQ]),ack("a"),begin("b","c"),ack("b")],expected:false},
    {id:"committed_state_lost_on_crash",events:[begin("a"),commitE("a"),ack("a"),{kind:"crash",records:[],items:[]},recovery([],[])],expected:false},
    {id:"recovery_creates_uncommitted_item",events:[begin("a"),crash,recovery([], [Q])],expected:false},
    {id:"commit_wrong_payload",events:[begin("a"),commitE("a",[record("c","wrong","receipt-c")],[item("c","wrong")]),ack("a")],expected:false},
    {id:"misbound_stored_id",events:[begin("a"),commitE("a",[{...R,storedId:"d"}],[Q]),ack("a")],expected:false},
    {id:"retry_conflicting_outcomes",events:[begin("a"),commitE("a"),ack("a"),begin("b"),ack("b"),conflict("b")],expected:false},
  ];
  const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  const ordered=x=>[...x].sort((a,b)=>a.key.localeCompare(b.key));
  const sameMembers=(a,b)=>eq(ordered(a),ordered(b));
  const queue=(c,opt={})=>{
    const es=c.events,ss=[{records:[],items:[]}],attempts={};
    for(let i=0;i<es.length;i++){
      const e=es[i],last=ss.at(-1);
      ss.push({records:e.records??last.records,items:e.items??last.items});
      if(e.kind==="begin")attempts[e.attempt]={id:e.id,payload:e.payload,index:i};
    }
    if(opt.endpointOnly){
      const s=ss.at(-1);
      return s.records.length===s.items.length&&new Set(s.items.map(x=>x.id)).size===s.items.length;
    }
    const ids=[...new Set([...Object.values(attempts).map(a=>a.id),...ss.flatMap(s=>[...s.records,...s.items].map(x=>x.id))])];
    for(const s of ss)for(const id of ids){
      const rr=s.records.filter(r=>r.id===id),qq=s.items.filter(q=>q.id===id);
      if(rr.length>1||qq.length>1)return false;
      if(!opt.ignoreStoredId&&[...rr,...qq].some(x=>(x.storedId??x.id)!==id))return false;
      if(!opt.ignorePair&&rr.length!==qq.length)return false;
      if(rr.length&&qq.length&&rr[0].payload!==qq[0].payload)return false;
    }
    for(let i=0;i<es.length;i++){
      const e=es[i],pre=ss[i],post=ss[i+1],a=attempts[e.attempt];
      for(const field of ["records","items"]){
        if(!opt.ignorePersistence&&pre[field].some(x=>!post[field].some(y=>eq(x,y))))return false;
        if(post[field].some(x=>!pre[field].some(y=>eq(x,y))&&(e.kind!=="commit"||!a||a.id!==x.id)))return false;
      }
      if(e.kind==="enqueue")return false;
      if(e.kind==="commit"){
        if(!a||a.index>=i||pre.records.some(x=>x.id===a.id))return false;
        if(!post.records.some(x=>x.id===a.id&&x.payload===a.payload))return false;
        if(!opt.ignorePair&&!post.items.some(x=>x.id===a.id&&x.payload===a.payload))return false;
      }
      if(e.kind==="ack"&&!opt.volatileAck){
        if(!a||a.index>=i)return false;
        if(!opt.ignoreConflictingOutcome&&es.some(x=>x.kind==="conflict"&&x.attempt===e.attempt))return false;
        const rr=pre.records.find(r=>(opt.ignoreId||r.id===a.id)&&r.payload===a.payload);
        if(!rr||(!opt.ignoreReceipt&&rr.receipt!==e.receipt))return false;
        if(!es.slice(0,i).some(x=>x.kind==="commit"&&(opt.ignoreId||attempts[x.attempt]?.id===a.id)))return false;
      }
      if(e.kind==="recovery"&&!opt.ignoreRecovery){
        if(post.records.length&&!e.success)return false;
        if(!sameMembers(e.actualRecords,post.records)||!sameMembers(e.actualItems,post.items))return false;
      }
    }
    for(const [name,a] of Object.entries(attempts)){
      const prior=ss[a.index].records.find(r=>r.id===a.id);
      const subsequent=es.slice(a.index+1).filter(e=>e.attempt===name);
      const final=subsequent.find(e=>["ack","conflict","other_response"].includes(e.kind));
      if(opt.noAckMeansNoCommit&&!final&&subsequent.some(e=>e.kind==="commit"))return false;
      if(!prior)continue;
      if(prior.payload===a.payload){
        if(final&&final.kind!=="ack")return false;
        if(opt.requireNewCommit&&final&&!subsequent.some(e=>e.kind==="commit"))return false;
        if(subsequent.some(e=>e.kind==="commit"||e.kind==="enqueue"))return false;
      }else{
        if(final&&final.kind!=="conflict")return false;
        if(!opt.ignoreConflictMutation&&subsequent.some(e=>["commit","enqueue","mutate"].includes(e.kind)))return false;
      }
    }
    return true;
  };
  add("C08",c08,queue,{
    ack_as_durable_commit:c=>queue(c,{volatileAck:true}),
    independent_partial_commit:c=>queue(c,{ignorePair:true}),
    recovery_flag_only:c=>queue(c,{ignoreRecovery:true}),
    ignore_receipt:c=>queue(c,{ignoreReceipt:true}),
    endpoint_count_only:c=>queue(c,{endpointOnly:true}),
    ignore_conflict_mutation:c=>queue(c,{ignoreConflictMutation:true}),
    identity_by_payload:c=>queue(c,{ignoreId:true}),
    no_ack_means_no_commit:c=>queue(c,{noAckMeansNoCommit:true}),
    retry_requires_new_commit:c=>queue(c,{requireNewCommit:true}),
    ignore_persistence:c=>queue(c,{ignorePersistence:true}),
    misbound_stored_id:c=>queue(c,{ignoreStoredId:true}),
    accept_conflicting_outcomes:c=>queue(c,{ignoreConflictingOutcome:true})
  });
  // C09: fixture times are exact integer thousandths of one second,
  // not rounded seconds or floating-point clock coordinates.
  const expiry=100000,deadline=130000;
  const c09=[
    {id:"before_expiry_finish_after",admit:99999,result:"ADMITTED",arrival:99900,finish:105000,horizon:130000,continuous:true,coverage:true,removal:130000,expected:["MATCH","SATISFIED"]},
    {id:"at_expiry_reject",admit:100000,result:"REJECTED",arrival:99900,horizon:130000,continuous:true,coverage:true,removal:129999,expected:["MATCH","SATISFIED"]},
    {id:"equal_expiry_wrong_admit",admit:100000,result:"ADMITTED",arrival:99900,horizon:130000,continuous:true,coverage:true,removal:130000,expected:["VIOLATION","SATISFIED"]},
    {id:"arrival_before_admission_after",admit:100001,result:"ADMITTED",arrival:99900,horizon:130000,continuous:true,coverage:true,removal:130000,expected:["VIOLATION","SATISFIED"]},
    {id:"before_expiry_other_gate_reject",admit:99999,result:"REJECTED",arrival:99900,horizon:130000,continuous:true,coverage:true,removal:130000,expected:["MATCH","SATISFIED"]},
    {id:"late_by_fraction",admit:100000,result:"REJECTED",arrival:99900,horizon:130001,continuous:true,coverage:true,removal:130001,expected:["MATCH","VIOLATED"]},
    {id:"no_removal_mature",admit:100000,result:"REJECTED",arrival:99900,horizon:130000,continuous:true,coverage:true,removal:null,expected:["MATCH","VIOLATED"]},
    {id:"pending_no_removal",admit:100000,result:"REJECTED",arrival:99900,horizon:129999,continuous:null,coverage:true,removal:null,expected:["MATCH","PENDING"]},
    {id:"early_removal_pending_interval",admit:99999,result:"ADMITTED",arrival:99900,horizon:120000,continuous:null,coverage:true,removal:110000,expected:["MATCH","PENDING"]},
    {id:"known_outage",admit:100000,result:"REJECTED",arrival:99900,horizon:130001,continuous:false,coverage:true,removal:null,expected:["MATCH","NOT_APPLICABLE"]},
    {id:"unknown_continuity",admit:100000,result:"REJECTED",arrival:99900,horizon:130001,continuous:null,coverage:true,removal:null,expected:["MATCH","INCONCLUSIVE"]},
    {id:"missing_removal_coverage",admit:100000,result:"REJECTED",arrival:99900,horizon:130001,continuous:true,coverage:false,removal:null,expected:["MATCH","INCONCLUSIVE"]},
    {id:"unknown_clock_horizon",admit:100000,result:"REJECTED",arrival:99900,horizon:null,continuous:true,coverage:true,removal:null,expected:["MATCH","INCONCLUSIVE"]},
    {id:"before_expiry_no_finish_observed",admit:99999,result:"ADMITTED",arrival:99900,horizon:130000,continuous:true,coverage:true,removal:130000,expected:["MATCH","SATISFIED"]},
  ];
  const timed=(c,opt={})=>{
    const t=opt.arrivalTime?c.arrival:c.admit;
    const invalid=opt.strictAfter?t>expiry:t>=expiry;
    const gate=invalid&&c.result!=="REJECTED"||opt.mustAdmit&&!invalid&&c.result!=="ADMITTED"||opt.cancelAtExpiry&&c.finish>expiry||opt.mustFinish&&c.result==="ADMITTED"&&c.finish===undefined?"VIOLATION":"MATCH";
    let due;
    if(c.continuous===false&&!opt.ignoreOutage)due="NOT_APPLICABLE";
    else if(c.horizon===null)due="INCONCLUSIVE";
    else if(c.horizon<deadline&&!opt.pendingIsFailure)due="PENDING";
    else if(c.continuous===null&&!opt.unknownFalse&&!opt.pendingIsFailure)due="INCONCLUSIVE";
    else if(c.continuous===null&&opt.unknownFalse)due="NOT_APPLICABLE";
    else if(!c.coverage&&!opt.assumeCoverage)due="INCONCLUSIVE";
    else{
      const end=opt.roundSeconds&&c.removal!==null?Math.floor(c.removal/1000)*1000:c.removal;
      due=end!==null&&end>=expiry&&(opt.exclusiveDeadline?end<deadline:end<=deadline)?"SATISFIED":"VIOLATED";
    }
    return [gate,due];
  };
  add("C09",c09,timed,{
    strict_after_expiry:c=>timed(c,{strictAfter:true}),
    arrival_instead_of_admission:c=>timed(c,{arrivalTime:true}),
    permission_as_admission_obligation:c=>timed(c,{mustAdmit:true}),
    cancel_at_expiry:c=>timed(c,{cancelAtExpiry:true}),
    finish_permission_as_liveness:c=>timed(c,{mustFinish:true}),
    exclusive_deadline:c=>timed(c,{exclusiveDeadline:true}),
    rounded_timestamp:c=>timed(c,{roundSeconds:true}),
    pending_as_failure:c=>timed(c,{pendingIsFailure:true}),
    ignore_continuity_exception:c=>timed(c,{ignoreOutage:true}),
    unknown_premise_as_false:c=>timed(c,{unknownFalse:true}),
    missing_coverage_as_complete:c=>timed(c,{assumeCoverage:true})
  });
  const total=results.reduce((a,r)=>({rows:a.rows+r.rows,passed:a.passed+r.passed,mutants:a.mutants+Object.keys(r.mutationCounts).length,mutantsDistinguished:a.mutantsDistinguished+Object.values(r.mutationCounts).filter(n=>n>0).length}),{rows:0,passed:0,mutants:0,mutantsDistinguished:0});
  return {results,total};
}
const result = probe();
console.log(JSON.stringify(result, null, 2));
if (result.total.rows !== result.total.passed || result.total.mutants !== result.total.mutantsDistinguished) process.exitCode = 1;
