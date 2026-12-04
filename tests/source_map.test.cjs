const {test}=require("node:test");
const assert=require("node:assert/strict");
const api=require("../pretty_smd/static/source-map.js");
const fixture={version:1,kind:"mock",modelId:"m",source:"A😀\nB",
  mappings:[{elementId:"s",start:0,end:3},{elementId:"t",start:0,end:1},{elementId:"s",start:4,end:5}],
  diagnostics:[{start:4,end:5,message:"Example diagnostic"}]};

test("owner index retains nested, anonymous and internal-transition ownership",()=>{
  const model={regions:[{id:"r",transitions:[{id:"e"}],vertices:[
    {id:"c",regions:[{id:"nested",transitions:[],vertices:[{id:"s",internalTransitions:[{id:"i"}]}]}]}
  ]}]};
  const index=api.ownerIndex(model);
  assert.deepEqual(index.get("i"),{id:"s",field:"vertices"});
  assert.deepEqual(index.get("e"),{id:"e",field:"transitions"});
  assert.deepEqual(index.get("nested"),{id:"nested",field:"regions"});
  assert.equal(index.get("missing"),undefined);
  assert.equal(api.ownerIndex({regions:[]}).size,0);
});

test("one-to-many and one-to-multiple-spans use UTF-16 offsets",()=>{
  const map=api.validate(fixture);
  assert.deepEqual(api.idsAt(map,0),["s","t"]);
  assert.deepEqual(api.idsAt(map,3),[]);
  assert.deepEqual(api.idsAt(map,4,5),["s"]);
  assert.equal(api.rangesFor(map,"s").length,2);
  assert.deepEqual(api.rangesFor(map,"missing"),[]);
  map.mappings[0].start=1;
  assert.equal(fixture.mappings[0].start,0);
});
test("invalid spans, surrogate splits and formal claims are rejected",()=>{
  for (const patch of [{kind:"official"},{source:"A"},{diagnostics:{}},
    {mappings:[{elementId:"s",start:1,end:2}]},
    {mappings:[{elementId:"s",start:-1,end:1}]},
    {mappings:[{elementId:"s",start:3,end:3}]}])
    assert.throws(()=>api.validate({...fixture,...patch}));
});
