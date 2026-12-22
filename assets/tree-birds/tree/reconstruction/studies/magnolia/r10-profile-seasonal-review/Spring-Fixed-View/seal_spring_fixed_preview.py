"""Create an offline preview without editing or running any app."""
import base64,gzip,hashlib,json,re,struct,sys,zlib
from pathlib import Path
asset,renderer,out=map(Path,sys.argv[1:])
sha=lambda b:hashlib.sha256(b).hexdigest()
b=asset.read_bytes();s=renderer.read_bytes()
assert len(b)==918581 and sha(b)=='1340582d3a36b18d5e7528113dff689fa06c0c4565b2fe928621db23655472a5'
assert sha(s)=='d00a62c36d1df42c39242695ac3b2a58695dd37ed5748a89cbd2856fca76fd3e'
p=gzip.decompress(b);assert len(p)==1534477 and sha(p)=='dcda84090d378be41e97df28f37f8faca4c853488f0da1cc459324d439d20b8a'
assert p[:8]==b'ANXMGPU1'
n,g=struct.unpack_from('<II',p,8);assert 16+n+g==len(p) and g==1532896
m=json.loads(p[16:16+n]);assert m['source']['frame']==9615 and m['source']['exact_actors']==36386 and m['source']['presentation_lod']['canonical_archive_sha256']=='d7bcafe0f4809748dde9a17fa31728ff1cfb74348a615cb62de697e7b727cc74'
assert m['triangle_instances']==11124 and len(m['draws'])==1 and m['fixed_view']['height_css']==168
chunks=[b[i:i+49152] for i in range(0,len(b),49152)]
assert len(chunks)==19
manifest=dict(schema='anuxeve.magnolia.gpu.parts.v1',frame=9615,expected=len(p),zipBytes=len(b),compressedSha256=sha(b),
              parts=[dict(bytes=len(x),crc32=zlib.crc32(x)) for x in chunks])
t=s.decode()
a=t.index('  const stages =');c=t.index('  const authoringMaster',a)
stage=dict(frame=9615,expected=1534477,zipBytes=918581,gpuBytes=1532896,actors=36386,triangles=11124,draws=1,parts=19,compressedSha256=sha(b))
t=t[:a]+'  const stage = Object.freeze('+json.dumps(stage,separators=(',',':'))+');\n'+t[c:]
guard='decoded.meta.source?.presentation_lod ||'
assert t.count(guard)==1 and m['batch_tables']['matrix_rows']==5178
L=json.dumps(m['source']['presentation_lod'],separators=(',',':'))
F=json.dumps(m['fixed_view'],separators=(',',':'))
t=t.replace(guard, f'JSON.stringify(decoded.meta.source?.presentation_lod)!==JSON.stringify({L}) || JSON.stringify(fixed)!==JSON.stringify({F}) ||')
t=t.replace('3D specimen unavailable here. Return to your Living Tree to view it.','3D specimen unavailable. This offline preview requires WebGL 2 and gzip streams.')
a=t.index('    const available=new Array(stage.parts);');c=t.index('    const crcTable=',a)
t=t[:a]+t[c:]
a=t.index('    let received=0;');c=t.index('  const decode =',a)
t=t[:a]+'''    const node=document.querySelector("#local-payload");
    const lines=node.content.textContent.trim().split("\\n");
    node.remove();
    if(lines.length!==stage.parts) throw Error("part count");
    let received=0;
    const available=lines.map((text,index)=>{
      if(disposed) throw Error("view closed");
      const item=manifest.parts[index], part=bytes(text,item.bytes);
      if(checksum(part)!==item.crc32) throw Error("part mismatch");
      received+=part.length;
      return part;
    });
    if(received!==manifest.zipBytes) throw Error("gzip length");
    return available;
  };
'''+t[c:]
def change(a,b):
 global t
 assert t.count(a)==1,a
 t=t.replace(a,b)
change("!limit(tables.matrix_rows,1,Math.min(4096,roof))", "tables.matrix_rows!==5178 || !limit(tables.matrix_rows/2,1,Math.min(4096,roof)) || roof<8")
change('texture(0,"matrices",tables.matrix_offset,4,tables.matrix_rows)', 'texture(0,"matrices",tables.matrix_offset,8,tables.matrix_rows/2)')
for j in range(4):
 change('ivec2('+str(j)+',j),0)', 'ivec2('+str(j)+'+4*(j%2),j/2),0)')
change('const rect=canvas.getBoundingClientRect(), ratio=Math.min(devicePixelRatio,2,fixed?.max_dpr ?? 2);',
       'const rect=canvas.getBoundingClientRect(), ratio=devicePixelRatio; if(ratio!==1 && ratio!==2){fail();return;}')
change('      const a=w/h,','      if(h!==168*ratio || w<85*ratio){fail();return;}\n      const a=w/h,')
js='window.anuxeveMagnoliaManifest='+json.dumps(manifest,separators=(',',':'))+';\n'+t
assert '</script' not in js.lower() and 'createElement("script")' not in js and not re.search(r'\b(?:fetch\(|XMLHttpRequest|WebSocket)\b',js)
css='''*{box-sizing:border-box}body{background:#181e1c;color:#f6f0df;font:16px system-ui;margin:24px}main{max-width:660px;margin:auto}h1{font-size:1.4rem;margin:.4rem 0}p{max-width:65ch}canvas{width:100%;height:168px;display:block;background:#262e2a;border:1px solid #75867b}button{padding:.65rem;color:inherit;background:#2d3933;border:1px solid #75867b;border-radius:6px;margin-right:6px}.controls{margin:.6rem 0}small{display:block;color:#e1dfd1}'''
h=lambda v:base64.b64encode(hashlib.sha256(v.encode()).digest()).decode()
policy=f"default-src 'none'; script-src 'sha256-{h(js)}'; style-src 'sha256-{h(css)}'; connect-src 'none'; base-uri 'none'; form-action 'none'"
en='\n'.join(base64.b64encode(x).decode() for x in chunks);assert b''.join(base64.b64decode(x,validate=True) for x in en.splitlines())==b
html=f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta http-equiv="Content-Security-Policy" content="{policy}"><title>Magnolia | Spring full cups f9615</title><style>{css}</style></head><body><main>
<h1>Magnolia · Spring full cups</h1><p>Original Profile full cups at f9615. Exact visible-triangle subset for 85×168 and 170×336 only. Neutral review lighting.</p>
<canvas aria-label="Spring full cups Magnolia at its authored camera" role="img"></canvas>
<p id="status" role="status">Opening the embedded 3D geometry…</p>
<div class="controls" hidden><button id="left">Light left</button><button id="north">Reset</button><button id="right">Light right</button></div>
<small>Hidden triangles are omitted. Same fixed authored camera, no rotation/zoom, no other viewport sizes, native material or app verification.</small>
</main><template id="local-payload">
{en}
</template><script>{js}</script></body></html>'''
with out.open('xb') as f:f.write(html.encode())
assert out.stat().st_size < 2_000_000
print(out.stat().st_size,sha(out.read_bytes()))
