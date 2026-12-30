// D2.1 manually encoded semantic probes; not a parser or conformance suite.
// Run: node research/evaluations/k0-probe.mjs
function probe(){
  const results=[];
  const add=(caseId, rows, mutations)=>{
    const mismatches=rows.filter(r=>JSON.stringify(r.actual)!==JSON.stringify(r.expected));
    const mutationCounts=Object.fromEntries(Object.entries(mutations).map(([name,f])=>[name,rows.filter(r=>JSON.stringify(f(r.input))!==JSON.stringify(r.expected)).length]));
    results.push({caseId,rows:rows.length,passed:rows.length-mismatches.length,mismatches,mutationCounts});
  };
  // C02: shape acceptance is local to the stated static constraints.
  const shapes=[
    {id:"empty",orders:[[]],expected:true},
    {id:"one",orders:[[{id:"x",products:["p"]}]],expected:true},
    {id:"duplicate_product",orders:[[{id:"x",products:["p"]},{id:"y",products:["p"]}]],expected:true},
    {id:"duplicate_id_local",orders:[[{id:"x",products:["p"]},{id:"x",products:["q"]}]],expected:false},
    {id:"reuse_id_across",orders:[[{id:"x",products:["p"]}],[{id:"x",products:["q"]}]],expected:true},
    {id:"zero_product",orders:[[{id:"x",products:[]}]],expected:false},
    {id:"two_products",orders:[[{id:"x",products:["p","q"]}]],expected:false},
  ];
  const shapeOk=orders=>orders.every(lines=>lines.every(l=>new Set(l.products).size===1)&&new Set(lines.map(l=>l.id)).size===lines.length);
  add("C02",shapes.map(s=>({id:s.id,input:s.orders,expected:s.expected,actual:shapeOk(s.orders)})),{
    require_nonempty:orders=>shapeOk(orders)&&orders.every(lines=>lines.length>0),
    globally_unique_ids:orders=>shapeOk(orders)&&new Set(orders.flat().map(l=>l.id)).size===orders.flat().length,
    prohibit_product_reuse:orders=>shapeOk(orders)&&orders.every(lines=>new Set(lines.flatMap(l=>l.products)).size===lines.length),
    at_least_one:orders=>orders.every(lines=>lines.every(l=>new Set(l.products).size>=1)&&new Set(lines.map(l=>l.id)).size===lines.length),
  });
  // C03: all eight Boolean role/status combinations; outcomes represent local permissions.
  const accountRows=[
    [false,false,false,"FORBIDDEN"],[false,false,true,"FORBIDDEN"],
    [false,true,false,"FORBIDDEN"],[false,true,true,"FORBIDDEN"],
    [true,false,false,"FORBIDDEN"],[true,false,true,"FORBIDDEN"],
    [true,true,false,"PERMITTED"],[true,true,true,"FORBIDDEN"],
  ];
  const policy=(active,moderator,suspended)=>active&&moderator&&!suspended?"PERMITTED":"FORBIDDEN";
  add("C03",accountRows.map(([a,m,s,z])=>({input:[a,m,s],expected:z,actual:policy(a,m,s)})),{
    or_instead_of_and:([a,m,s])=>(a||m)&&!s?"PERMITTED":"FORBIDDEN",
    ignore_suspension:([a,m,s])=>a&&m?"PERMITTED":"FORBIDDEN",
    obligation_instead_of_permission:([a,m,s])=>a&&m&&!s?"REQUIRED":"FORBIDDEN",
  });
  // C10: expected boundary grid independent of candidate formula.
  const sizes=[999999,1000000,1010000,1048576,1048577];
  const boundaryGrid=[
    [0,[false,false,false,false,false]],
    [1,[true,true,true,true,false]],
    [100,[true,true,true,true,false]],
    [101,[false,false,false,false,false]],
  ];
  const within=(count,size)=>count>=1&&count<=100&&size<=1048576;
  const gate=allowed=>allowed?["PERMITTED","UNSPECIFIED"]:["FORBIDDEN","REQUIRED"];
  const gridRows=boundaryGrid.flatMap(([n,es])=>sizes.map((b,i)=>({input:[n,b],expected:gate(es[i]),actual:gate(within(n,b))})));
  add("C10",gridRows,{
    decimal_megabyte:([n,b])=>gate(n>=1&&n<=100&&b<=1000000),
    exclusive_upper_bound:([n,b])=>gate(n>=1&&n<100&&b<1048576),
    allow_empty:([n,b])=>gate(n>=0&&n<=100&&b<=1048576),
    or_instead_of_and:([n,b])=>gate(n>=1&&(n<=100||b<=1048576)),
  });
  // C11: exact ordered pair equality, including length and multiplicity.
  const ref=[["a","OK"],["b","FAIL"],["a","OK"]];
  const observations=[
    [ref,true],
    [[["a","OK"],["a","OK"],["b","FAIL"]],false],
    [[["a","OK"],["b","FAIL"]],false],
    [[["a","OK"],["b","OK"],["a","OK"]],false],
    [[["b","FAIL"],["a","OK"],["b","FAIL"]],false],
    [[],false],
  ];
  const exact=(x)=>x.length===ref.length&&x.every((p,i)=>p[0]===ref[i][0]&&p[1]===ref[i][1]);
  const setKey=x=>JSON.stringify([...new Set(x.map(p=>JSON.stringify(p)))].sort());
  add("C11",observations.map(([input,expected])=>({input,expected,actual:exact(input)})),{
    count_only:x=>x.length===ref.length,
    set_only:x=>setKey(x)===setKey(ref),
    id_only:x=>x.length===ref.length&&x.every((p,i)=>p[0]===ref[i][0]),
  });
  // C17: ALLOWED satisfies this necessary gate; it does not grant/start export.
  const decisions=[
    ["ALLOWED",["UNSPECIFIED","UNSPECIFIED"]],
    ["DENIED",["FORBIDDEN","POLICY_DENIED"]],
    ["UNKNOWN",["FORBIDDEN","POLICY_UNAVAILABLE"]],
  ];
  const interpret=d=>d==="DENIED"?["FORBIDDEN","POLICY_DENIED"]:d==="UNKNOWN"?["FORBIDDEN","POLICY_UNAVAILABLE"]:["UNSPECIFIED","UNSPECIFIED"];
  add("C17",decisions.map(([input,expected])=>({input,expected,actual:interpret(input)})),{
    no_known_denial_is_permission:d=>d==="DENIED"?["FORBIDDEN","POLICY_DENIED"]:["PERMITTED","UNSPECIFIED"],
    unknown_equals_denied:d=>d==="UNKNOWN"?["FORBIDDEN","POLICY_DENIED"]:interpret(d),
    allowed_requires_start:d=>d==="ALLOWED"?["REQUIRED","UNSPECIFIED"]:interpret(d),
  });
  const total=results.reduce((acc,r)=>({rows:acc.rows+r.rows,passed:acc.passed+r.passed,mutants:acc.mutants+Object.keys(r.mutationCounts).length,mutantsDistinguished:acc.mutantsDistinguished+Object.values(r.mutationCounts).filter(x=>x>0).length}),{rows:0,passed:0,mutants:0,mutantsDistinguished:0});
  return {results,total};
}
const result = probe();
console.log(JSON.stringify(result, null, 2));
if (result.total.rows !== result.total.passed || result.total.mutants !== result.total.mutantsDistinguished) process.exitCode = 1;
