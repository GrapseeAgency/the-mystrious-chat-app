"use strict";
(async () => {
  let bundle=window.anuxeveMagnoliaManifest;
  delete window.anuxeveMagnoliaManifest;
  const canvas = document.querySelector("canvas");
  const status = document.querySelector("#status");
  const controls = document.querySelector(".controls");
  const limit = (n, low, high) => Number.isSafeInteger(n) && n >= low && n <= high;
  const fail = () => {
    status.hidden = false; controls.hidden = true;
    status.textContent = "3D specimen unavailable here. Return to your Living Tree to view it.";
  };
  let gl;
  try { gl=canvas.getContext("webgl2",{alpha:true,antialias:true,powerPreference:"low-power"}); }
  catch (_) { fail(); return; }
  if (!gl) { fail(); return; }
  const bytes = (value, expected) => {
    if (typeof value !== "string" || value.length !== Math.ceil(expected / 3) * 4) throw Error("length");
    const raw = atob(value);
    if (raw.length !== expected) throw Error("length");
    const output = new Uint8Array(expected);
    for (let i = 0; i < expected; i++) output[i] = raw.charCodeAt(i);
    return output;
  };
  const loadParts=async (manifest)=>{
    const available=new Array(109);
    const waiting=new Set();
    const crcTable=Uint32Array.from({length:256},(_,value)=>{
      let crc=value;
      for(let a=0;a<8;a++) crc=crc&1?(crc>>>1)^0xedb88320:crc>>>1;
      return crc>>>0;
    });
    const checksum=(chunk)=>{
      let crc=0xffffffff;
      for(const octet of chunk) crc=crcTable[(crc^octet)&255]^(crc>>>8);
      return (crc^0xffffffff)>>>0;
    };
    let received=0;
    const deliver=(index, encoded)=>{
      if(!waiting.has(index) || available[index]) throw Error("unexpected part");
      const item=manifest.parts[index];
      const part=bytes(encoded,item.bytes);
      if (checksum(part)!==item.crc32) throw Error("part mismatch");
      received+=part.length;
      if(received>manifest.zipBytes) throw Error("compressed length");
      available[index]=part;
    };
    const request=(n)=>new Promise((resolve,reject)=>{
      waiting.add(n);
      let handle=0;
      const part=document.createElement("script");
      const stop=(ok)=>{
        if(!waiting.delete(n)) return;
        clearTimeout(handle);
        part.remove();
        if(ok && available[n]) resolve(); else reject(Error("local model part unavailable"));
      };
      part.src="magnolia-sapling-p"+String(n).padStart(3,"0")+".js";
      part.onload=()=>stop(true);part.onerror=()=>stop(false);
      handle=setTimeout(()=>stop(false),12000);
      document.head.append(part);
    });
    window.anuxeveMagnoliaPart=deliver;
    try {
      // Use only the fixed local asset names, never a manifest URL.
      for(let i=0;i<109;i+=6) {
        if(disposed) throw Error("view closed");
        await Promise.all(Array.from({length:Math.min(6,109-i)},(_,j)=>request(i+j)));
      }
      if(received!==manifest.zipBytes) throw Error("gzip length");
      return available;
    } finally {
      delete window.anuxeveMagnoliaPart;
    }
  };
  const decode = async (source) => {
    if (source?.schema!=="anuxeve.magnolia.gpu.parts.v1" || source.frame!==1258 ||
      source.expected!==7465032 || source.zipBytes!==5321037 ||
      source.compressedSha256!=="fe3cdc53d952d37404b97fe99b606d89d3af0beffc2e511975e098a6caa8f9a0" ||
      !Array.isArray(source.parts) || source.parts.length!==109 ||
      source.parts.some((x,i)=>!x || x.bytes!==Math.min(49152,source.zipBytes-i*49152) ||
        !limit(x.crc32,0,0xffffffff)) || typeof DecompressionStream!=="function") throw Error("bounded manifest");
    const compressed=await loadParts(source);
    const reader=new Blob(compressed).stream().pipeThrough(new DecompressionStream("gzip")).getReader();
    const data=new Uint8Array(source.expected);
    let written=0;
    try {
      for (;;) {
        const {done,value}=await reader.read();
        if (done) break;
        if (written+value.length>data.length) throw Error("decompressed length");
        data.set(value,written); written+=value.length;
      }
    } finally { await reader.cancel(); }
    if (written!==data.length || String.fromCharCode(...data.subarray(0,8))!=="ANXMGPU1") throw Error("packed header");
    const view=new DataView(data.buffer);
    const header=view.getUint32(8,true), length=view.getUint32(12,true);
    if (!limit(header,1,750_000) || 16+header+length!==data.length) throw Error("header length");
    const meta=JSON.parse(new TextDecoder("utf-8",{fatal:true}).decode(data.subarray(16,16+header)));
    return {meta,payload:data.subarray(16+header)};
  };
  const shader = (type, text) => {
    const s = gl.createShader(type); gl.shaderSource(s, text); gl.compileShader(s);
    if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) { gl.deleteShader(s); throw Error("shader"); }
    return s;
  };
  const position = (i, width, stride, offset, divisor) => {
    gl.enableVertexAttribArray(i);
    gl.vertexAttribPointer(i, width, gl.FLOAT, false, stride, offset);
    gl.vertexAttribDivisor(i, divisor);
  };
  const upload = (target, raw) => {
    const b = gl.createBuffer(); gl.bindBuffer(target, b); gl.bufferData(target, raw, gl.STATIC_DRAW); return b;
  };
  let yaw = 0, light = 0, start = null, scheduled = 0, disposed = false, observer = null;
  const buffers = [], vaos = [], textures = [];
  let program = null;
  const dispose = () => {
    if (disposed) return; disposed = true;
    if (scheduled) cancelAnimationFrame(scheduled);
    observer?.disconnect();
    for (const x of vaos) gl.deleteVertexArray(x);
    for (const x of buffers) gl.deleteBuffer(x);
    for (const x of textures) gl.deleteTexture(x);
    if (program) gl.deleteProgram(program);
  };
  addEventListener("pagehide", dispose, { once: true });
  canvas.addEventListener("webglcontextlost", (event) => { event.preventDefault(); dispose(); fail(); });
  try {
    let decoded=await decode(bundle);
    bundle=null;
    if (disposed) return;
    const {schema,bounds,meshes,draws,label,fixed_view:fixed,batch_tables:tables}=decoded.meta;
    if (schema!=="anuxeve.magnolia.specimen.gpu.v1" || !fixed ||
      decoded.meta.source?.frame!==1258 || decoded.meta.source?.presentation_lod ||
      decoded.meta.triangle_instances!==516748 || !Array.isArray(draws) || draws.length!==59)
      throw Error("schema or authored f1258 geometry");
    const stream=(offset,length)=>{
      if (!limit(offset,0,decoded.payload.length) || !limit(length,1,decoded.payload.length-offset)) throw Error("range");
      return decoded.payload.subarray(offset,offset+length);
    };
    const numbers = (x,n) => Array.isArray(x) && x.length===n && x.every(Number.isFinite);
    if (fixed && (!numbers(fixed.clip,16) || !Number.isFinite(fixed.aspect) || fixed.aspect<=0 || fixed.aspect>4
      || !limit(fixed.height_css,64,168) || !limit(fixed.max_dpr,1,3))) throw Error("fixed camera");
    if (!Array.isArray(bounds) || bounds.length !== 6 || bounds.some(n => !Number.isFinite(n) || Math.abs(n)>200)
      || bounds.slice(0,3).some((n,k)=> n>=bounds[k+3])
      || !Array.isArray(meshes) || !limit(meshes.length, 1, 2048)
      || !Array.isArray(draws) || !limit(draws.length, 1, 4096)
      || typeof label !== "string" || label.length > 140) throw Error("schema");
    // A batch packs untouched local vertex bytes with matrix/swatch tags.
    // Using original matrix columns avoids cross-transform or rounding the model to a new coordinate grid.
    const vs = shader(gl.VERTEX_SHADER, '#version 300 es\n'
      + 'layout(location=0) in vec3 point; layout(location=1) in vec3 normal;'
      + 'layout(location=2) in mat4 instance; uniform mat4 camera; out vec3 n;'
      + (tables ? 'layout(location=6) in uvec2 sourceTag; uniform highp sampler2D matrices;'
        + 'uniform bool tableDraw; flat out uint shade;'
        + 'mat4 matrixFor(int j){return mat4(texelFetch(matrices,ivec2(0,j),0),texelFetch(matrices,ivec2(1,j),0),'
        + 'texelFetch(matrices,ivec2(2,j),0),texelFetch(matrices,ivec2(3,j),0));}' : '')
      + 'void main(){mat4 world=instance;'
      + (tables ? 'shade=sourceTag.y; if(tableDraw) world=matrixFor(int(sourceTag.x));' : '')
      + 'gl_Position=camera*world*vec4(point,1.0); n=normalize(transpose(inverse(mat3(world)))*normal);}');
    const fs = shader(gl.FRAGMENT_SHADER, '#version 300 es\n'
      + 'precision mediump float; precision highp int; in vec3 n; uniform vec3 material; uniform vec3 daylight; out vec4 pixel;'
      + (tables ? 'flat in uint shade; uniform bool tableDraw; uniform highp sampler2D swatches;' : '')
      + 'void main(){vec3 rgb=material;'
      + (tables ? 'if(tableDraw) rgb=texelFetch(swatches,ivec2(0,int(shade)),0).rgb;' : '')
      + 'vec3 q=normalize(gl_FrontFacing?n:-n); float sun=max(dot(q,normalize(daylight)),0.0);'
      + 'float bounce=max(dot(q,normalize(vec3(0.4,-0.2,-0.55))),0.0); pixel=vec4(rgb*(0.6+0.35*sun+0.14*bounce),1.0);}');
    program=gl.createProgram(); gl.attachShader(program, vs); gl.attachShader(program, fs); gl.linkProgram(program);
    gl.deleteShader(vs); gl.deleteShader(fs);
    if (!gl.getProgramParameter(program,gl.LINK_STATUS)) throw Error("program");
    const locations = [gl.getUniformLocation(program,"camera"), gl.getUniformLocation(program,"material"),
      gl.getUniformLocation(program,"daylight")];
    gl.useProgram(program);
    let gpuBytes=0, instances=0, triangleInstances=0;
    const tableDraw=tables ? gl.getUniformLocation(program,"tableDraw") : null;
    if (tables) {
      gl.vertexAttribI4ui(6,0,0,0,1);
      const roof = gl.getParameter(gl.MAX_TEXTURE_SIZE);
      if (!limit(tables.matrix_rows,1,Math.min(4096,roof)) || !limit(tables.palette_rows,1,Math.min(128,roof))) throw Error("texture budget");
      const texture=(unit,name,offset,width,height)=>{
        const size=width*height*16; gpuBytes+=size;
        const values=new Float32Array(stream(offset,size).slice().buffer);
        const t=gl.createTexture(); if (!t) throw Error("texture");
        textures.push(t); gl.activeTexture(gl.TEXTURE0+unit); gl.bindTexture(gl.TEXTURE_2D,t);
        gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.NEAREST);
        gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.NEAREST);
        gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);
        gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);
        gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA32F,width,height,0,gl.RGBA,gl.FLOAT,values);
        gl.uniform1i(gl.getUniformLocation(program,name),unit);
      };
      texture(0,"matrices",tables.matrix_offset,4,tables.matrix_rows);
      texture(1,"swatches",tables.palette_offset,1,tables.palette_rows);
    }
    const data = meshes.map((mesh) => {
      const {n,k,v,i,width,stride=24}=mesh;
      if (!limit(n,3,1_200_000) || !limit(k,3,3_000_000) || k%3 || (width!==2 && width!==4)
        || (stride!==24 && (stride!==32 || !tables))) throw Error("mesh");
      gpuBytes += n*stride+k*width;
      if (gpuBytes>48_000_000) throw Error("budget");
      const vp=upload(gl.ARRAY_BUFFER,stream(v,n*stride)), ix=upload(gl.ARRAY_BUFFER,stream(i,k*width));
      buffers.push(vp,ix); return {vp,ix,k,width,stride};
    });
    const batches = draws.map(({m,first,k,n,t,rgb,batched=false}) => {
      const mesh = data[m];
      if (mesh && ((mesh.stride===32)!==batched || (batched && n!==1))) throw Error("batch layout");
      if (!mesh || !limit(first,0,mesh.k-3) || !limit(k,3,mesh.k-first) || first%3 || k%3
        || !limit(n,1,120_000) || !Array.isArray(rgb) || rgb.length!==3 || rgb.some(x=>!Number.isFinite(x)||x<0||x>1)) throw Error("draw");
      instances+=n; triangleInstances+=n*k/3; if (!batched) gpuBytes+=n*64;
      if (instances>200_000 || triangleInstances>6_500_000 || gpuBytes>64_000_000) throw Error("budget");
      const vao = gl.createVertexArray(); vaos.push(vao); gl.bindVertexArray(vao);
      gl.bindBuffer(gl.ARRAY_BUFFER,mesh.vp); position(0,3,mesh.stride,0,0); position(1,3,mesh.stride,12,0);
      gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,mesh.ix);
      if (batched) {
        gl.enableVertexAttribArray(6);
        gl.vertexAttribIPointer(6,2,gl.UNSIGNED_INT,32,24);
      } else {
        const tp=upload(gl.ARRAY_BUFFER,stream(t,n*64)); buffers.push(tp);
        for (let j=0; j<4; j++) position(j+2,4,64,j*16,1);
      }
      return {vao,first,k,n,rgb,width:mesh.width,batched};
    });
    decoded=null;
    const middle=bounds.slice(0,3).map((n,i)=>(n+bounds[i+3])/2);
    const span=bounds.slice(0,3).map((n,i)=>bounds[i+3]-n);
    const v=Math.max(span[1]*0.65,Math.hypot(span[0],span[2])*0.48,0.015);
    // Fit around a real fixed collar. Rotate the camera around the public model,
    // never deform the stem or claim a biological transition.
    const draw=()=> {
      scheduled=0;
      if (disposed) return;
      const rect=canvas.getBoundingClientRect(), ratio=Math.min(devicePixelRatio,2,fixed?.max_dpr ?? 2);
      const w=Math.min(960, Math.max(1, Math.round(rect.width*ratio)));
      const h=Math.min(760, Math.max(1, Math.round(rect.height*ratio)));
      if (canvas.width!==w || canvas.height!==h) { canvas.width=w; canvas.height=h; }
      const a=w/h, sx=1/(v*Math.max(1,a)), sy=1/(v*Math.max(1,1/a));
      const c=Math.cos(yaw), s=Math.sin(yaw), t=0.16, z=0.9871;
      const right=[c,0,-s], up=[-t*s,z,-t*c], forward=[z*s,t,z*c];
      const dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2];
      const sz=-1/(Math.max(v*3,Math.hypot(...span)));
      const matrix=new Float32Array([
        sx*right[0],sy*up[0],sz*forward[0],0,sx*right[1],sy*up[1],sz*forward[1],0,
        sx*right[2],sy*up[2],sz*forward[2],0,-sx*dot(right,middle),-sy*dot(up,middle)+0.07,-sz*dot(forward,middle),1,
      ]);
      gl.clearColor(0,0,0,0); gl.enable(gl.DEPTH_TEST);
      gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT); gl.useProgram(program);
      if (fixed) {
        // R10 far-detail evidence applies to exactly the published camera.
        // Letterbox without rotating, zooming or auto-fitting wide terrain.
        const drawHeight = Math.max(1,Math.floor(Math.min(h,fixed.height_css*ratio,w/fixed.aspect)));
        const drawWidth = Math.max(1,Math.floor(drawHeight*fixed.aspect));
        gl.viewport(Math.floor((w-drawWidth)/2),Math.floor((h-drawHeight)/2),drawWidth,drawHeight);
        gl.uniformMatrix4fv(locations[0],false,new Float32Array(fixed.clip));
      } else {
        gl.viewport(0,0,w,h); gl.uniformMatrix4fv(locations[0],false,matrix);
      }
      gl.uniform3f(locations[2],-0.42+light*0.73,0.78,0.40);
      for (const batch of batches) {
        gl.bindVertexArray(batch.vao); gl.uniform3fv(locations[1],batch.rgb);
        if (tableDraw) gl.uniform1i(tableDraw,batch.batched?1:0);
        const type=batch.width===2?gl.UNSIGNED_SHORT:gl.UNSIGNED_INT, offset=batch.first*batch.width;
        if (batch.batched) gl.drawElements(gl.TRIANGLES,batch.k,type,offset);
        else gl.drawElementsInstanced(gl.TRIANGLES,batch.k,type,offset,batch.n);
      }
      gl.bindVertexArray(null);
    };
    const turn=()=>{ if(!disposed && !scheduled) scheduled=requestAnimationFrame(draw); };
    const left=document.querySelector("#left"), right=document.querySelector("#right"), north=document.querySelector("#north");
    if (fixed) {
      left.textContent="Light left"; left.setAttribute("aria-label","Move neutral light left");
      right.textContent="Light right"; right.setAttribute("aria-label","Move neutral light right");
      north.textContent="Reset"; north.setAttribute("aria-label","Reset neutral light");
      canvas.setAttribute("aria-label","Magnolia at the authored camera. Light buttons change the actual 3D lighting.");
    }
    left.onclick=()=>{if (fixed) light=Math.max(-1,light-0.5); else yaw-=Math.PI/8;turn();};
    right.onclick=()=>{if (fixed) light=Math.min(1,light+0.5); else yaw+=Math.PI/8;turn();};
    north.onclick=()=>{light=0;yaw=0;turn();};
    canvas.onpointerdown=e=>{ if(!fixed && e.isPrimary) start=[e.pointerId,e.clientX,e.clientY,yaw,false]; };
    canvas.onpointermove=e=>{
      if (!start || start[0]!==e.pointerId) return;
      const dx=e.clientX-start[1], dy=e.clientY-start[2];
      if(!start[4] && Math.abs(dy)>Math.abs(dx) && Math.abs(dy)>10) {start=null;return;}
      if(Math.abs(dx)>10) {start[4]=true; canvas.setPointerCapture(e.pointerId);}
      if(start[4]) {yaw=start[3]+dx*0.012;turn();}
    };
    canvas.onlostpointercapture=canvas.onpointercancel=canvas.onpointerup=()=>{start=null;};
    observer=new ResizeObserver(turn); observer.observe(canvas);
    status.textContent=label; controls.hidden=false; turn();
  } catch (_) { dispose(); fail(); }
})();
