"use strict";

// Explicit UTF-16, zero-based, half-open offsets match textarea selection APIs.
(function (root) {
  function validate(value) {
    if (!value || value.version!==1 || value.kind!=="mock" ||
        typeof value.modelId!=="string" || typeof value.source!=="string" ||
        value.source.length>256000 || !Array.isArray(value.mappings) || value.mappings.length>5000)
      throw new Error("Expected a version 1 Mock Source Map with modelId, source and mappings.");
    const boundary=index=>index===0 || index===value.source.length ||
      !(value.source.charCodeAt(index)>=0xDC00 && value.source.charCodeAt(index)<=0xDFFF &&
        value.source.charCodeAt(index-1)>=0xD800 && value.source.charCodeAt(index-1)<=0xDBFF);
    const span=item=>{
      if (!item || !Number.isInteger(item.start) || !Number.isInteger(item.end) ||
          item.start<0 || item.start>=item.end || item.end>value.source.length ||
          !boundary(item.start) || !boundary(item.end))
        throw new Error("Invalid source range. Use UTF-16 half-open offsets within the source.");
    };
    for (const item of value.mappings) {
      span(item);
      if (typeof item.elementId!=="string" || !item.elementId)
        throw new Error("A mapping needs an explicit elementId.");
    }
    if (value.diagnostics!==undefined && !Array.isArray(value.diagnostics))
      throw new Error("Source diagnostics must be an array.");
    for (const item of value.diagnostics || []) {
      span(item);
      if (typeof item.message!=="string") throw new Error("A diagnostic needs a message.");
    }
    return JSON.parse(JSON.stringify(value));
  }
  function idsAt(map,start,end=start) {
    return [...new Set(map.mappings.filter(item=>start===end ?
      item.start<=start && start<item.end : item.start<end && start<item.end).map(item=>item.elementId))];
  }
  function rangesFor(map,id) { return map.mappings.filter(item=>item.elementId===id); }
  function ownerIndex(model) {
    const owners=new Map();
    function visit(region) {
      owners.set(region.id,{id:region.id,field:"regions"});
      for (const edge of region.transitions) owners.set(edge.id,{id:edge.id,field:"transitions"});
      for (const vertex of region.vertices) {
        const owner={id:vertex.id,field:"vertices"};
        owners.set(vertex.id,owner);
        for (const item of vertex.internalTransitions || []) owners.set(item.id,owner);
        for (const child of vertex.regions || []) visit(child);
      }
    }
    for (const region of model.regions) visit(region);
    return owners;
  }
  const api={validate,idsAt,rangesFor,ownerIndex};
  if (typeof module!=="undefined" && module.exports) module.exports=api;
  root.MockSourceMap=api;
})(typeof window==="undefined" ? globalThis : window);
