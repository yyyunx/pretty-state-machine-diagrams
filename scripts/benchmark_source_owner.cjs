"use strict";
const fs=require("node:fs"),path=require("node:path"),vm=require("node:vm");
const {performance}=require("node:perf_hooks");
const api=require("../pretty_smd/static/source-map.js");
const baseline=path.resolve(process.argv[2]||"integration-output/competitive/F-before");
const model={regions:[{id:"root",transitions:[],vertices:Array.from({length:500},(_,i)=>
  ({id:`v${i}`,internalTransitions:[{id:`i${i}`}]}))}]};
const records=[];
for(const [name,root] of [["before",baseline],["after",path.resolve(__dirname,"..")]]) {
  const text=fs.readFileSync(path.join(root,"pretty_smd/static/app.js"),"utf8");
  const func=text.slice(text.indexOf("function sourceOwner(id)"),text.indexOf("function usableSourceMap()"));
  const context=vm.createContext({current:{model},MockSourceMap:api,sourceOwnerModel:null,sourceOwners:new Map()});
  vm.runInContext(func,context,{timeout:1000});
  const times=[];
  for(let n=0;n<5;n++) {
    context.sourceOwnerModel=null;
    const started=performance.now();
    for(let i=0;i<5000;i++) {
      const owner=context.sourceOwner(`i${i%500}`);
      if(owner?.id!==`v${i%500}`)throw Error("incorrect owner");
    }
    times.push(performance.now()-started);
  }
  records.push({name,vertices:500,queries:5000,repetitions:5,includesIndexBuild:true,
    median_ms:times.sort((a,b)=>a-b)[2]});
}
console.log(JSON.stringify({node:process.version,scenario:"source-owner lookup only; no DOM or browser frame-time claim",records},null,2));
