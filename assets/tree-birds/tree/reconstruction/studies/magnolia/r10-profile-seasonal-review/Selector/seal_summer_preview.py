"""Create an offline preview without editing or running any app."""
import base64,gzip,hashlib,json,re,struct,sys,zlib
from pathlib import Path
asset,renderer,out=map(Path,sys.argv[1:])
sha=lambda b:hashlib.sha256(b).hexdigest()
b=asset.read_bytes();s=renderer.read_bytes()
assert len(b)==12922073 and sha(b)=='1f02bce9e2e600ca9aa14791c4eae9bdc604092cbc868f4301ec2600d6eccf95'
assert sha(s)=='d00a62c36d1df42c39242695ac3b2a58695dd37ed5748a89cbd2856fca76fd3e'
p=gzip.decompress(b);assert len(p)==18624672 and sha(p)=='6eb51d1745ffa7c0c9fe0c3b4f38465dd725421efb7bd83bb9bb5f9e90c49b9f'
assert p[:8]==b'ANXMGPU1'
n,g=struct.unpack_from('<II',p,8);assert 16+n+g==len(p) and g==18610676
m=json.loads(p[16:16+n]);assert m['source']['frame']==9721 and m['source']['exact_actors']==34044 and m['source']['presentation_lod']['source_archive_sha256']=='682611e7b9a6d717dd1f9ecd6dccfdc6999f8bd0ea67d9e8cf9a48e8738b1165'
assert m['triangle_instances']==6447793 and len(m['draws'])==134 and m['fixed_view']['height_css']==168
chunks=[b[i:i+49152] for i in range(0,len(b),49152)]
assert len(chunks)==263
manifest=dict(schema='anuxeve.magnolia.gpu.parts.v1',frame=9721,expected=len(p),zipBytes=len(b),compressedSha256=sha(b),
              parts=[dict(bytes=len(x),crc32=zlib.crc32(x)) for x in chunks])
t=s.decode()
a=t.index('  const stages =');c=t.index('  const authoringMaster',a)
stage=dict(frame=9721,expected=18624672,zipBytes=12922073,gpuBytes=18610676,actors=34044,triangles=6447793,draws=134,parts=263,compressedSha256=sha(b))
t=t[:a]+'  const stage = Object.freeze('+json.dumps(stage,separators=(',',':'))+');\n'+t[c:]
guard='decoded.meta.source?.presentation_lod ||'
assert t.count(guard)==1 and m['fixed_view']['max_dpr']==2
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
js='window.anuxeveMagnoliaManifest='+json.dumps(manifest,separators=(',',':'))+';\n'+t
assert '</script' not in js.lower() and 'createElement("script")' not in js and not re.search(r'\b(?:fetch\(|XMLHttpRequest|WebSocket)\b',js)
css='''*{box-sizing:border-box}body{background:#181e1c;color:#f6f0df;font:16px system-ui;margin:24px}main{max-width:660px;margin:auto}h1{font-size:1.4rem;margin:.4rem 0}p{max-width:65ch}canvas{width:100%;height:220px;display:block;background:#262e2a;border:1px solid #75867b}button{padding:.65rem;color:inherit;background:#2d3933;border:1px solid #75867b;border-radius:6px;margin-right:6px}.controls{margin:.6rem 0}small{display:block;color:#e1dfd1}'''
h=lambda v:base64.b64encode(hashlib.sha256(v.encode()).digest()).decode()
policy=f"default-src 'none'; script-src 'sha256-{h(js)}'; style-src 'sha256-{h(css)}'; connect-src 'none'; base-uri 'none'; form-action 'none'"
en='\n'.join(base64.b64encode(x).decode() for x in chunks);assert b''.join(base64.b64decode(x,validate=True) for x in en.splitlines())==b
html=f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta http-equiv="Content-Security-Policy" content="{policy}"><title>Magnolia | Summer canopy f9721</title><style>{css}</style></head><body><main>
<h1>Magnolia · Summer canopy</h1><p>Original Profile frame 9721, with a fixed-camera leaf approximation. Neutral light only.</p>
<canvas aria-label="Summer canopy Magnolia at its authored camera" role="img"></canvas>
<p id="status" role="status">Opening the embedded 3D geometry…</p>
<div class="controls" hidden><button id="left">Light left</button><button id="north">Reset</button><button id="right">Light right</button></div>
<small>All 29,570 leaf placements and nonleaf geometry are retained. Distant leaf proxies omit fine hairs and secondary veins. No zoom, motion, original shader or device guarantee.</small>
</main><template id="local-payload">
{en}
</template><script>{js}</script></body></html>'''
with out.open('xb') as f:f.write(html.encode())
assert out.stat().st_size < 18_000_000
print(out.stat().st_size,sha(out.read_bytes()))
