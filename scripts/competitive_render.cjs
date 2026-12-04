"use strict";
// Read-only execution of reviewed D renderer.js and E renderer/geometry/path modules.
// Supply local clones; no installation scripts, remote scripts or R/S code execute.
const fs=require("node:fs/promises"),path=require("node:path"),http=require("node:http");
const {chromium}=require(process.env.PLAYWRIGHT_MODULE || "playwright");
const root=path.resolve(__dirname,".."),base=path.resolve(process.argv[2]||"integration-output/phase2");
const input=path.resolve(process.argv[3]||"integration-output/competitive/reproduction/after");
const out=path.resolve(process.argv[4]||"integration-output/competitive/external");
const pseudo={shallowHistory:"shallowH",deepHistory:"deepH",entryPoint:"entryP",exitPoint:"exitP"};
const label=e=>e.sourceText ?? [(e.triggers||[]).join(", "),e.guard?`[${e.guard}]`:"",e.effect?`/ ${e.effect}`:""].filter(Boolean).join(" ");
function adapt({model,layout}) {
  if(model.regions.length!==1 || model.regions[0].vertices.some(v=>v.regions || v.kind==="submachine" || v.internalTransitions?.length))
    return null; // Deliberately do not flatten or discard hierarchy/reference semantics.
  const region=model.regions[0],vertices=[],states=[],pseudostates=[];
  const el={width:layout.viewport.x+layout.viewport.width,height:layout.viewport.y+layout.viewport.height,vertices:{},transitions:{}};
  for(const v of region.vertices) {
    const b=layout.nodes[v.id].bounds,g={...b};
    const behaviors=[],dBehaviors=[];
    for(const key of ["entry","do","exit"]) for(const text of v.behaviors?.[key]||[]) {
      behaviors.push(`${key} / ${text}`);
      dBehaviors.push({kind:key,expression:text});
    }
    if(v.behaviors?.defer?.length) {
      behaviors.push(`defer ${v.behaviors.defer.join(", ")}`);
      dBehaviors.push({kind:"defer",event:v.behaviors.defer.join(", ")});
    }
    const kind=v.kind==="state"?"simple":v.kind==="final"?"final":pseudo[v.pseudostateKind]||v.pseudostateKind;
    vertices.push({id:v.id,kind,...(v.displayName===undefined?{}:{name:v.displayName}),...(behaviors.length?{behaviors}:{})});
    if(v.displayName && !["state","composite","submachine"].includes(v.kind)) {
      const lb=layout.nodes[v.id].labelBounds;
      g.nameAnchor={x:lb.x+lb.width/2,y:lb.y+lb.height/2};
    }
    el.vertices[v.id]=g;
    if(v.kind==="state") states.push({id:v.id,kind:"simple",...b,name:v.displayName,behaviors:dBehaviors});
    else pseudostates.push({id:v.id,type:v.kind==="final"?"final":v.pseudostateKind,
      x:b.x+b.width/2,y:b.y+b.height/2,radius:Math.min(b.width,b.height)/2,
      width:b.width,height:b.height,name:v.displayName});
  }
  const et=[],dt=[];
  for(const e of region.transitions) {
    const g=layout.edges[e.id],lb=g.labelBounds,text=label(e);
    const pos=lb?{labelX:lb.x+lb.width/2,labelY:lb.y+lb.height/2}:{};
    et.push({id:e.id,source:e.sourceId,target:e.targetId,label:{trigger:text}});
    el.transitions[e.id]={path:g.points.map((p,i)=>`${i?"L":"M"}${p.x},${p.y}`).join(" "),...pos};
    dt.push({id:e.id,path:g.points,label:text,...pos});
  }
  return {D:{schemaVersion:"1.0",width:el.width,height:el.height,states,pseudostates,transitions:dt},
    E:{model:{vertices,regions:[],transitions:et},layout:el}};
}
async function main(){
  await fs.mkdir(out,{recursive:true});
  const allowed=new Set(["renderer.mjs","geometry.mjs","svg-path.mjs"]);
  const server=http.createServer(async(req,res)=>{
    try {
      const name=req.url.slice(1);
      if(!allowed.has(name)){res.writeHead(404);res.end();return;}
      res.setHeader("Content-Type","text/javascript");res.end(await fs.readFile(path.join(base,"E/src",name)));
    }catch(error){res.writeHead(500);res.end(String(error));}
  });
  await new Promise(resolve=>server.listen(0,"127.0.0.1",resolve));
  let browser;
  try {
    browser=await chromium.launch({headless:true});
    const page=await browser.newPage({viewport:{width:1440,height:1000}});
    await page.goto(`http://127.0.0.1:${server.address().port}/`);
    await page.addScriptTag({content:await fs.readFile(path.join(base,"D/renderer.js"),"utf8")});
    await page.evaluate(async()=>{window.E=await import("/renderer.mjs");});
    const records=[];
    for(const file of (await fs.readdir(input)).filter(f=>f.endsWith(".json")&&f!=="results.json")) {
      const name=file.slice(0,-5),data=JSON.parse(await fs.readFile(path.join(input,file),"utf8"));
      const converted=adapt(data);
      if(!converted){records.push({case:name,status:"N/A",reason:"Common flat-geometry adapter intentionally excludes hierarchy and submachine cases; no feature verdict."});continue;}
      for(const group of ["D","E","F-before","F-after"]) {
        const fsvg=group.startsWith("F-")?await fs.readFile(path.join(input,"..",group==="F-before"?"before":"after",name+".svg"),"utf8"):null;
        const result=await page.evaluate(({group,converted,fsvg})=>{
          const host=document.createElement("div");
          host.style.width=converted.D.width+"px";
          document.body.replaceChildren(host);
          const times=[];let svg,diagnostics=[];
          for(let i=0;i<26;i++) {
            const started=performance.now();
            if(group==="D") {SMDRenderer.render(converted.D,host);svg=host.innerHTML;}
            else if(group==="E") {const result=E.render(converted.E.model,converted.E.layout,{markerId:"benchmark-arrow"});svg=result.svg;diagnostics=result.diagnostics;host.innerHTML=svg;}
            else {svg=fsvg;host.innerHTML=svg;}
            host.getBoundingClientRect(); // include SVG parsing/style/layout in every browser sample
            if(i) times.push(performance.now()-started);
          }
          times.sort((a,b)=>a-b);
          const boxes=[...host.querySelectorAll("text")].map(t=>{const b=t.getBBox();return {x:b.x,y:b.y,width:b.width,height:b.height};});
          let textBoxIntersections=0;
          for(let i=0;i<boxes.length;i++) for(let j=i+1;j<boxes.length;j++) {
            const a=boxes[i],b=boxes[j];
            if(Math.min(a.x+a.width,b.x+b.width)>Math.max(a.x,b.x)+.1 &&
               Math.min(a.y+a.height,b.y+b.height)>Math.max(a.y,b.y)+.1) textBoxIntersections++;
          }
          return {median_ms:times[12],textBoxIntersections,textElements:boxes.length,diagnostics,svg};
        },{group,converted,fsvg});
        await fs.writeFile(path.join(out,`${name}-${group}.svg`),result.svg);
        delete result.svg;
        if(name==="linear") await page.screenshot({path:path.join(out,`${name}-${group}.png`),fullPage:true});
        records.push({case:name,group,...result,
          timedOperation:group.startsWith("F-")?"pre-generated SVG parse + style/layout":"renderer + SVG insertion + style/layout"});
      }
    }
    await fs.writeFile(path.join(out,"results.json"),JSON.stringify({browser:browser.version(),
      scope:"Identical supplied F geometry, common flat subset, no PA or automatic-layout ranking. F Python render timings are separate. Text box intersections use actual browser text metrics, not semantic correctness.",records},null,2)+"\n");
    console.log(out);
  }finally{if(browser)await browser.close();server.close();}
}
main().catch(e=>{console.error(e);process.exitCode=1;});
