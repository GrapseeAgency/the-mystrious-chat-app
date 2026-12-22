"""Pack exact Maple seedling GLB into the shared indexed-mesh layout (not Magnolia identity)."""
import argparse
import hashlib
import gzip
import json
import math
import struct
from pathlib import Path

GLB = (69228, '3f635a4e68d8dc54a14f7930e464dbcc3b1b9574271e9a542d67a83b84dc8c8d')
MAN = (14017, 'c183bee6c5dd97596f8dc1204899f7b58b6b6859b87421ee6b74a795cad37bd4')
ROOT = '1c73bbb2b483902c68e1709e'


def exact(p, pin):
    with p.open('rb') as f:
        b = f.read(pin[0]+1)
    assert len(b)==pin[0] and hashlib.sha256(b).hexdigest()==pin[1]
    return b


def trans(m):
    return [m[(i%4)*4+i//4] for i in range(16)]


def inv(m):
    a,b,c,x,d,e,f,y,g,h,i,z,*tail=m
    assert tail==[0,0,0,1]
    A,B,C,D,E,F,G,H,I=(e*i-f*h,c*h-b*i,b*f-c*e,f*g-d*i,a*i-c*g,c*d-a*f,d*h-e*g,b*g-a*h,a*e-b*d)
    det=a*A+b*D+c*G
    assert abs(det)>1e-6
    return [v for p,q,r in [(A,B,C),(D,E,F),(G,H,I)] for v in (p/det,q/det,r/det,-(p*x+q*y+r*z)/det)]+[0.,0.,0.,1.]


def mul(a,b):
    return [sum(a[(i//4)*4+k]*b[k*4+(i%4)] for k in range(4)) for i in range(16)]


def packing(glb,man):
    b=exact(glb,GLB); m=json.loads(exact(man,MAN))
    tag,version,total,n,marker=struct.unpack_from('<4sIII4s',b)
    end=20+n
    assert (tag,version,total,marker)==(b'glTF',2,len(b),b'JSON')
    count,mark=struct.unpack_from('<I4s',b,end)
    assert mark==b'BIN\0' and end+8+count==len(b)
    d=json.loads(b[20:end]); body=memoryview(b)[end+8:]
    assert len(m['actors'])==12 and len(d['meshes'])==12 and not d.get('animations') and m['selected_frame']==74 and m['root_lock']['original_organ_id']==ROOT
    def stream(i,t,kind,byte):
        a=d['accessors'][i]; v=d['bufferViews'][a['bufferView']]
        assert a['type']==t and a['componentType']==kind and not a.get('sparse') and not v.get('byteStride') and v['buffer']==0 and not a.get('byteOffset')
        k=v['byteOffset']; size=byte*a['count']
        assert size==v['byteLength'] and 0<=k<k+size<=len(body)
        return body[k:k+size],a['count']
    buf=bytearray(); meshes=[]; draws=[]; links=[]
    world_bounds=[[math.inf]*3,[-math.inf]*3]
    def put(raw):
        p=len(buf); buf.extend(raw); buf.extend(b'\0'*(-len(buf)%4)); return p
    for j,a in enumerate(m['actors']):
        node=d['nodes'][a['node']]; mesh=d['meshes'][node['mesh']]; p,=mesh['primitives']
        assert node['mesh']==a['mesh'] and p['mode']==4 and not p.get('targets')
        assert d['materials'][p['material']]['name']==a['material_slot_label']
        x,n=stream(p['attributes']['POSITION'],'VEC3',5126,12)
        y,ny=stream(p['attributes']['NORMAL'],'VEC3',5126,12)
        ids,k=stream(p['indices'],'SCALAR',5123,2)
        assert n==ny and k==a['native_counts']['triangle']*3 and all(0<=v[0]<n for v in struct.iter_unpack('<H',ids))
        vertex=b''.join(x[i:i+12].tobytes()+y[i:i+12].tobytes() for i in range(0,n*12,12))
        assert all(vertex[i*24:i*24+12]==x[i*12:i*12+12] and vertex[i*24+12:i*24+24]==y[i*12:i*12+12] for i in range(n))
        mat=node['matrix']; w=trans(mat); assert w==a['matrix_world_native_row_major']
        matrix=struct.pack('<16f',*mat); assert list(struct.unpack('<16f',matrix))==mat
        for xyz in struct.iter_unpack('<3f',x):
            for r in range(3):
                val=sum(w[4*r+i]*xyz[i] for i in range(3))+w[r*4+3]
                world_bounds[0][r]=min(world_bounds[0][r],val); world_bounds[1][r]=max(world_bounds[1][r],val)
        meshes.append(dict(n=n,k=k,v=put(vertex),i=put(ids),width=2,stride=24))
        draws.append(dict(m=j,first=0,k=k,n=1,t=put(matrix),rgb=[.56,.56,.56]))
        links.append({'draw':j,'original_actor':a['actor'],'role':a['role'],'slot':a['material_slot_label']})
    c=m['native_camera']; view=inv(c['world_matrix'])
    clip=trans(mul(c['projection_matrix'],view))
    assert max(abs(x-int(i%5==0)) for i,x in enumerate(mul(view,c['world_matrix'])))<1e-12
    assert sum(x['k'] for x in draws)==8700
    meta={'schema':'anuxeve.maple.specimen.gpu.v1','label':'Maple · cotyledon seedling',
          'bounds':world_bounds[0]+world_bounds[1],'meshes':meshes,'draws':draws,'triangle_instances':2900,
          'source':{'species':'maple','frame':74,'scene':m['source_scene'],'layer':m['source_view_layer'],'root_id':ROOT,'glb_sha256':GLB[1],
                    'manifest_sha256':MAN[1],'archive_sha256':m['exact_archive']['sha256']},
          'actors':links,'fixed_view':{'clip':clip,'aspect':390/844,'height_css':168,'max_dpr':2,'name':c['name'],
                    'raster':[390,844],'projection_native_row_major':c['projection_matrix'],'world_native_row_major':c['world_matrix']},
          'basis':'native Blender metres +Z up; clip already native; no glTF root basis again',
          'note':'Original material labels, neutral swatch. No soil mask, season or personal tree.'}
    j=json.dumps(meta,ensure_ascii=False,allow_nan=False,separators=(',',':')).encode()
    return struct.pack('<8sII',b'ANXMGPU1',len(j),len(buf))+j+buf


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('glb',type=Path);p.add_argument('manifest',type=Path);p.add_argument('new_output',type=Path)
    a=p.parse_args();raw=packing(a.glb,a.manifest)
    assert len(raw)<100000
    with a.new_output.open('xb') as f:f.write(gzip.compress(raw,compresslevel=9,mtime=0) if a.new_output.suffix=='.gz' else raw)
