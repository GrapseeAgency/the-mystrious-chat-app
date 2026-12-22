"""Create an offline preview without editing or running any app."""
import base64,gzip,hashlib,json,re,struct,sys,zlib
from pathlib import Path
asset,renderer,out=map(Path,sys.argv[1:])
sha=lambda b:hashlib.sha256(b).hexdigest()
b=asset.read_bytes();s=renderer.read_bytes()
assert len(b)==8320627 and sha(b)=='2c697fc0161de08203e11316ebf2a86debfd97240546530c9e14ec52c381cff5'
assert sha(s)=='d00a62c36d1df42c39242695ac3b2a58695dd37ed5748a89cbd2856fca76fd3e'
p=gzip.decompress(b);assert len(p)==12518721 and sha(p)=='701c1caa3bb4bfbd298a77aff0bdb6140da04e9dc51d6a18c46fa5c149eff10d'
assert p[:8]==b'ANXMGPU1'
n,g=struct.unpack_from('<II',p,8);assert 16+n+g==len(p) and g==12510460
m=json.loads(p[16:16+n]);assert m['source']['frame']==9564 and m['source']['exact_actors']==4395 and not m['source'].get('presentation_lod')
assert m['triangle_instances']==5013391 and len(m['draws'])==79 and m['fixed_view']['height_css']==168
chunks=[b[i:i+49152] for i in range(0,len(b),49152)]
assert len(chunks)==170
manifest=dict(schema='anuxeve.magnolia.gpu.parts.v1',frame=9564,expected=len(p),zipBytes=len(b),compressedSha256=sha(b),
              parts=[dict(bytes=len(x),crc32=zlib.crc32(x)) for x in chunks])
t=s.decode()
a=t.index('  const entry =');c=t.index('  const authoringMaster',a)
t=t[:a]+'  const stage = stages["magnolia-dormant.html"];\n'+t[c:]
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
js='window.anuxeveMagnoliaManifest='+json.dumps(manifest,separators=(',',':'))+';\n'+t
assert '</script' not in js.lower() and 'createElement("script")' not in js and not re.search(r'\b(?:fetch\(|XMLHttpRequest|WebSocket)\b',js)
css='''*{box-sizing:border-box}body{background:#181e1c;color:#f6f0df;font:16px system-ui;margin:24px}main{max-width:660px;margin:auto}h1{font-size:1.4rem;margin:.4rem 0}p{max-width:65ch}canvas{width:100%;height:220px;display:block;background:#262e2a;border:1px solid #75867b}button{padding:.65rem;color:inherit;background:#2d3933;border:1px solid #75867b;border-radius:6px;margin-right:6px}.controls{margin:.6rem 0}small{display:block;color:#e1dfd1}'''
h=lambda v:base64.b64encode(hashlib.sha256(v.encode()).digest()).decode()
policy=f"default-src 'none'; script-src 'sha256-{h(js)}'; style-src 'sha256-{h(css)}'; connect-src 'none'; base-uri 'none'; form-action 'none'"
en='\n'.join(base64.b64encode(x).decode() for x in chunks);assert b''.join(base64.b64decode(x,validate=True) for x in en.splitlines())==b
html=f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta http-equiv="Content-Security-Policy" content="{policy}"><title>Magnolia | Dormant adult f9564</title><style>{css}</style></head><body><main>
<h1>Magnolia · Dormant adult</h1><p>Original Profile frame 9564. Geometry preview under neutral light, not the original Blender render.</p>
<canvas aria-label="Dormant adult Magnolia at its authored camera" role="img"></canvas>
<p id="status" role="status">Opening the embedded 3D geometry…</p>
<div class="controls" hidden><button id="left">Light left</button><button id="north">Reset</button><button id="right">Light right</button></div>
<small>The original fixed camera may crop some far branch tips. No geometry is removed. Static stage; no motion, original shader, or device performance claim.</small>
</main><template id="local-payload">
{en}
</template><script>{js}</script></body></html>'''
with out.open('xb') as f:f.write(html.encode())
assert out.stat().st_size < 12_000_000
print(out.stat().st_size,sha(out.read_bytes()))
