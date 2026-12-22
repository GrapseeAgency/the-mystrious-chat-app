#!/usr/bin/env python3
"""Exact f760 draw reduction, two camera labels; offline packing/verification only."""
from collections import defaultdict
from pathlib import Path
import gzip
import hashlib
import io
import json
import os
import struct
import sys
import tempfile
import zipfile
import numpy as np

SOURCE_SHA='80971dc883ff1d15622cfad423a3d51f741cea1618dea7a69c1fedb33014d6c2'
STAGE_SHA='4cfcd9361ea1ebbe03a5fddffeaf8e92fc02bb731ebba6f0325a57772e6a402f'
ACTORS_SHA='69a947eab7899d0ad2cd0f95d3185204f6d92bd31f771780599a66c09565e999'
CAM_SHA='e87bead573090211507f28e1f08210fdda17506d8116bbe5dc8fc854bb508d8f'
MAGIC=b'AXMPGPU1'
CUTOFF=512
BATCH_VERTEX_LIMIT=65535
BODY_LIMIT=36*1024**2
PACKAGE_LIMIT=40*1024**2
SOURCE_BYTES=19823495
BASELINE_GLB_BYTES=32362408
CORTEX='Cortex | fine juvenile grain; no mature fissures'

def need(c,m):
    if not c:raise ValueError(m)

def sha(v):return hashlib.sha256(v).hexdigest()
def wire(v):return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False).encode()

def read_archive(path):
    with open(path,'rb') as f:raw=f.read(SOURCE_BYTES+1)
    need(len(raw)==SOURCE_BYTES and sha(raw)==SOURCE_SHA,'Wrong sealed original f760 archive bytes.')
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        ls=z.infolist();need(len(ls)==len({x.filename for x in ls})==5282 and sum(x.file_size for x in ls)==78755797,'Wrong sealed archive member count or expansion.')
        s=z.read('stage.json');a=z.read('actors.ndjson')
        need(sha(s)==STAGE_SHA and sha(a)==ACTORS_SHA,'Wrong source stage or actor roster bytes.')
        stage=json.loads(s); actors=[json.loads(x) for x in a.splitlines()]
        need((stage['schema'],stage['product'],stage['frame'],stage['view_layer'],stage['depsgraph'],len(actors))==
             ('maple-r10-pl-stage-capture-v2','archival-geometry',760,'Whole maple portrait','VIEWPORT',2189),
             'Not the exact source route.')
        native=[];seen={'stage.json','actors.ndjson'}
        def member(which,n):
            k=which['path'];need(which['bytes']==n and k not in seen,'Unexpected native member descriptor.')
            val=z.read(k);seen.add(k);need(len(val)==n and sha(val)==which['sha256'],'Native member digest drift.')
            return val
        for i,g in enumerate(stage['prototype_table']):
            need(g['index']==i and not g['uv_layers'],'Unexpected native prototype or UV channel.')
            c=g['counts'];s=g['streams']
            xyz=np.frombuffer(member(s['xyz_f32'],c['vertex']*12),dtype='<f4').reshape(-1,3)
            normal=np.frombuffer(member(s['corner_normal_f32'],c['corner']*12),dtype='<f4').reshape(-1,3)
            cvertex=np.frombuffer(member(s['corner_vertex_i32'],c['corner']*4),dtype='<i4')
            tc=np.frombuffer(member(s['triangle_corner_i32'],c['triangle']*12),dtype='<i4').reshape(-1,3)
            tf=np.frombuffer(member(s['triangle_face_i32'],c['triangle']*4),dtype='<i4')
            fa=np.frombuffer(member(s['face_material_i32'],c['face']*4),dtype='<i4')
            need(cvertex.min()>=0 and cvertex.max()<len(xyz) and tc.min()>=0 and tc.max()<len(normal) and
                 tf.min()>=0 and tf.max()<len(fa) and fa.min()>=0,'Native topology out of range.')
            referenced=np.unique(tc)
            keyed=np.column_stack((cvertex[referenced],normal[referenced].view('<i4')))
            vv,back=np.unique(keyed,return_inverse=True,axis=0)
            split=np.empty((len(vv),6),dtype='<f4');split[:,:3]=xyz[vv[:,0]];split[:,3:]=np.ascontiguousarray(vv[:,1:],dtype='<i4').view('<f4')
            lut=np.empty(len(normal),dtype='<u4');lut[referenced]=back
            tri=lut[tc]; fslots=fa[tf]
            need(np.isfinite(split).all() and np.array_equal(split[tri,:3].view('<u4'),xyz[cvertex[tc]].view('<u4')) and
                 np.array_equal(split[tri,3:].view('<u4'),normal[tc].view('<u4')),'Native triangle corner POS/normal mismatch.')
            native.append({'name':g['source_mesh'][0],'verts':split,'tri':tri,'slots':fslots,'slot_list':[int(v) for v in np.unique(fslots)]})
        need(len(native)==880 and seen==set(z.namelist()),'Incomplete sealed archive consumption.')
    return stage,actors,native

def cameras():
    p=Path(__file__).resolve().with_name('f760-review-cameras.json')
    b=p.read_bytes()
    need(sha(b)==CAM_SHA,'Wrong two-camera source companion.')
    c=json.loads(b)
    need(c['archive_sha256']==SOURCE_SHA and not c['original_PL']['qualifies_authored_PL'] and
         not c['new_review']['qualifies_authored_PL'] and c['new_review']['whole_admitted_triangle_envelope_pass'],
         'Wrong or misleading source camera admission.')
    return c

def build(stage,actors,native,view_set):
    body=bytearray()
    def put(a):
        b=a.tobytes(order='C');need(len(b)>0 and len(body)+len(b)+4<=BODY_LIMIT,'GPU body resource limit.')
        q={'offset':len(body),'bytes':len(b),'sha256':sha(b)}
        body.extend(b);body.extend(b'\0'*(-len(body)%4))
        return q
    def put_index(a,n):
        small=n<=65536
        return {'data':put(a.astype('<u2' if small else '<u4')),'width_bytes':2 if small else 4,'count':int(a.size)}
    owners=defaultdict(list); original_mats={};matrix=[]
    labels={}
    ledger=[]
    def mid(s):
        link,ref=s;need(link in ('DATA','OBJECT') and ref[1] is None,'Unsupported original material binding.')
        if ref[0] not in labels:labels[ref[0]]=len(labels)
        return labels[ref[0]]
    for i,a in enumerate(actors):
        k=a['mesh'];ss=a['effective_slots']
        need(0<=k<len(native) and 0<len(ss)<=5 and max(native[k]['slot_list'])<len(ss),'Actor body or role out of bounds.')
        if k in original_mats:need(original_mats[k]==ss,'Native pointer cohort material links differ.')
        else:original_mats[k]=ss
        table=[mid(x) for x in ss]; owners[k].append(i)
        W=np.array(a['matrix_world'],dtype='f8').reshape(4,4)
        M=W.T.astype('<f4')
        need(np.array_equal(M.astype('f8'),W.T) and np.array_equal(W[3],[0,0,0,1]),'Source actor matrix cannot be preserved bit-exactly.')
        matrix.append(M)
        ledger.append({**{k:v for k,v in a.items() if k!='matrix_world'},'matrix_id':i,'effective_material_ids':table})
    need(len(owners)==880 and len(labels)==23,'Incomplete original prototype or material roles.')
    matrix=np.stack(matrix).astype('<f4',copy=False);mt=put(matrix)
    group=defaultdict(list); draw=[]; body_mesh={}
    for k,n in enumerate(native):
        ids=owners[k]
        if len(ids)==1 and actors[ids[0]]['persistent_id'] is None and len(n['slot_list'])==1 and len(n['verts'])<=CUTOFF:
            slot=n['slot_list'][0]; material=ledger[ids[0]]['effective_material_ids'][slot]
            group[material].append((ids[0],k,slot))
            continue
        r={'vertex_count':len(n['verts']),'position_normal_f32x6':put(n['verts'])};body_mesh[str(k)]=r
        table={'count':len(ids),'u16':put(np.asarray(ids,dtype='<u2'))}
        for slot in n['slot_list']:
            ii=n['tri'][n['slots']==slot].reshape(-1)
            draw.append({'kind':'shared-instance-prototype' if actors[ids[0]]['persistent_id'] is not None else 'unbatched-original-prototype',
                         'prototype':k,'slot':slot,'material':mid(original_mats[k][slot]),'actor_ids':table,'indices':put_index(ii,r['vertex_count'])})
    def batch(material,chunk):
        off=0; first=0; spans=[];verts=[];tags=[];indices=[]
        for actor,k,slot in chunk:
            n=native[k];v=len(n['verts']);i=n['tri'].reshape(-1)
            spans.append({'actor':actor,'prototype':k,'slot':slot,'first_vertex':off,'vertices':v,'first_index':first,'indices':int(i.size)})
            verts.append(n['verts']); tags.append(np.full(v,actor,dtype='<u2'));indices.append(i+off)
            off+=v;first+=i.size
        need(0<off<=BATCH_VERTEX_LIMIT,'Cortex direct batch index exceeds u16.')
        draw.append({'kind':'batched-direct-cortex','material':material,'vertex_count':off,
                     'position_normal_f32x6':put(np.concatenate(verts).astype('<f4',copy=False)),
                     'actor_id_u16_by_vertex':put(np.concatenate(tags).astype('<u2',copy=False)),
                     'indices':put_index(np.concatenate(indices),off),'spans':spans})
    for material,gg in sorted(group.items()):
        need(list(labels)[material]==CORTEX,'New small role selection requires separate review.')
        chunk=[];used=0
        for r in gg:
            n=len(native[r[1]]['verts'])
            if used+n>BATCH_VERTEX_LIMIT:batch(material,chunk);chunk=[];used=0
            chunk.append(r);used+=n
        if chunk:batch(material,chunk)
    want={'schema':'anuxeve.maple.f760.exact-batched-source.v1','frame':760,'source_archive_sha256':SOURCE_SHA,'source_actor_rows_sha256':ACTORS_SHA,
          'original_model_frame':'one immutable authored source pose; cameras are not age samples','not_authored_profile_accepted':True,
          'native_coordinates':stage['coordinates'],'original_root_id':stage['trunk_original_id'],
          'camera_pair':view_set,'matrix_f32_column_major':mt,'actors':ledger,'material_labels':list(labels),
          'material_note':'exact original effective role names and DATA/OBJECT slot binding, no native shader',
          'geometry_for_nonbatched_prototypes':body_mesh,'draws':draw}
    meta=wire(want)
    size=16+len(meta)+len(body)
    need(size<=PACKAGE_LIMIT,'Full source renderer packet byte cap.')
    raw=struct.pack('<8sII',MAGIC,len(meta),len(body))+meta+body
    return bytes(raw)

def verify(raw,stage,actors,native):
    magic,ms,bs=struct.unpack_from('<8sII',raw)
    need(magic==MAGIC and 16+ms+bs==len(raw)<=PACKAGE_LIMIT and bs<=BODY_LIMIT,'Renderer packet header/size.')
    m=json.loads(raw[16:16+ms]); body=memoryview(raw)[16+ms:]
    need(m['source_archive_sha256']==SOURCE_SHA and m['source_actor_rows_sha256']==ACTORS_SHA and m['frame']==760 and
         m['camera_pair']==cameras() and m['original_root_id']==stage['trunk_original_id'] and m['not_authored_profile_accepted'],
         'Renderer packet original source/camera/root drift.')
    streams={}
    def values(q,dt,n):
        k=q['offset'];sz=q['bytes']
        need(0<=k<=k+sz<=len(body) and k%4==0 and sz==np.dtype(dt).itemsize*n,'Malformed GPU stream range.')
        spec=(k,sz,dt,n)
        if spec not in streams:
            b=body[k:k+sz];need(sha(b)==q['sha256'],'GPU stream digest drift.')
            streams[spec]=np.frombuffer(b,dtype=dt)
        return streams[spec]
    mats=values(m['matrix_f32_column_major'],'<f4',len(actors)*16).reshape(-1,4,4)
    for i,a in enumerate(actors):
        b=m['actors'][i];nx={k:v for k,v in a.items() if k!='matrix_world'}
        want=np.array(a['matrix_world'],dtype='<f4').reshape(4,4).T
        need(all(b[k]==v for k,v in nx.items()) and b['matrix_id']==i and
             np.array_equal(mats[i].view('<u4'),want.view('<u4')) and
             [m['material_labels'][j] for j in b['effective_material_ids']]==[slot[1][0] for slot in a['effective_slots']],
             'Exact native actor, role or matrix lost in packet.')
    covered=set();selected=0;exp=0;categories=defaultdict(int); checked_geo=set()
    def cover(i,k,slot,decoded,material):
        nonlocal exp
        need((i,slot) not in covered and actors[i]['mesh']==k and m['actors'][i]['effective_material_ids'][slot]==material,
             'Draw/actor/slot ownership mismatch.')
        covered.add((i,slot))
        ref=native[k];ref_tri=ref['tri'][ref['slots']==slot].reshape(-1)
        need(np.array_equal(decoded,ref_tri),'Original per-role ordered triangle indices changed.')
        exp+=len(decoded)//3
    for d in m['draws']:
        idx=d['indices'];di=values(idx['data'],'<u2' if idx['width_bytes']==2 else '<u4',idx['count'])
        kind=d['kind'];categories[kind]+=1
        if kind=='batched-direct-cortex':
            V=d['vertex_count'];sv=values(d['position_normal_f32x6'],'<f4',V*6).reshape(-1,6)
            tag=values(d['actor_id_u16_by_vertex'],'<u2',V)
            fv=fi=0
            for x in d['spans']:
                who=x['actor'];k=x['prototype'];n=x['vertices'];N=x['indices']
                need(x['first_vertex']==fv and x['first_index']==fi and n==len(native[k]['verts']) and
                     np.array_equal(sv[fv:fv+n].view('<u4'),native[k]['verts'].view('<u4')) and np.all(tag[fv:fv+n]==who),
                     'Cortex native points/normals or actor tags drift.')
                section=di[fi:fi+N].astype('<u4')
                need(section.min()>=fv and section.max()<fv+n,'Cross-actor batching index.')
                cover(who,k,x['slot'],section-fv,d['material'])
                fv+=n;fi+=N;selected+=1
            need(fv==V and fi==len(di),'Unmapped Cortex batch stream.')
        else:
            need(kind in ('shared-instance-prototype','unbatched-original-prototype'),'Unknown packet draw kind.')
            k=d['prototype']; v=m['geometry_for_nonbatched_prototypes'][str(k)]; V=v['vertex_count']
            if k not in checked_geo:
                a=values(v['position_normal_f32x6'],'<f4',V*6).reshape(-1,6)
                need(np.array_equal(a.view('<u4'),native[k]['verts'].view('<u4')),'Unbatched prototype native points/normals drift.')
                checked_geo.add(k)
            ids=d['actor_ids']
            for i in values(ids['u16'],'<u2',ids['count']):cover(int(i),k,d['slot'],di,d['material'])
    audit={(i,s) for i,a in enumerate(actors) for s in native[a['mesh']]['slot_list']}
    need(covered==audit and selected==746 and len(categories)==3 and exp==5775518,'Draw reduction did not preserve every eligible and native occurrence.')
    return {'actor_count':len(actors),'original_prototypes':len(native),'instance_occurrences':sum(a['persistent_id'] is not None for a in actors),
            'prototype_vertices':sum(len(v['verts']) for v in native),'instanced_or_direct_triangles':exp,'unbatched_GLTF_per_occurrence_slot_draws':len(audit),
            'all_prototypes_instanced_draw_model_without_direct_batching':sum(len(v['slot_list']) for v in native),
            'batched_draw_records':len(m['draws']),'draws_by_kind':dict(categories),'direct_actors_in_cortex_batches':selected,
            'exact_original_role_draws_audited':len(covered),'camera_pair_sha256':sha(wire(m['camera_pair'])),'admitted_original_material_labels':len(m['material_labels'])}

def main():
    need(len(sys.argv) in (3,4) and (sys.argv[2]=='verify' and len(sys.argv)==3 or sys.argv[2]=='emit' and len(sys.argv)==4),
         'usage: pack_maple_f760_lossless_batches.py <sealed archive> verify | emit NEW.bin.gz')
    S,A,N=read_archive(sys.argv[1]); r=build(S,A,N,cameras()); receipt=verify(r,S,A,N)
    compact=gzip.compress(r,compresslevel=6,mtime=0)
    need(len(compact)<=len(r) and gzip.decompress(compact)==r,'Packed gzip rejoin mismatch.')
    receipt.update({'raw_packet_bytes':len(r),'raw_packet_sha256':sha(r),'gzip_bytes':len(compact),'gzip_sha256':sha(compact),
                    'source_expansion_size':78755797,'sealed_source_bytes':SOURCE_BYTES,'ordinary_GLTF_bytes_reference':BASELINE_GLB_BYTES,
                    'emitted_to_disk':sys.argv[2]=='emit','not_a_renderer_bench_or_app_result':True})
    if sys.argv[2]=='emit':
        target=Path(sys.argv[3]);need(target.name.endswith('.bin.gz') and not target.exists() and not target.is_symlink(),'Output must be a new explicit .bin.gz.')
        fd,n=tempfile.mkstemp(dir=target.parent,suffix='.partial')
        try:
            with os.fdopen(fd,'wb') as f:f.write(compact)
            os.link(n,target,follow_symlinks=False)
        finally:Path(n).unlink(missing_ok=True)
    print(json.dumps(receipt,indent=2,ensure_ascii=False))
if __name__=='__main__':main()
