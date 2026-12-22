#!/usr/bin/env python3
"""Standalone one-stage exact-draw GLB producer. No app/Blender/viewer/network."""
import hashlib
import json
import math
import os
from pathlib import Path
import struct
import sys
import tempfile
import zipfile

SOURCE_SHA='b372ce16ae31647adf5bc1883cd5b530763039b6e5874daa3533a970de7d63e7'
STAGE_SHA='63987eb382cea19c9e5d859640dde425a5deb2f90b08cfd3f7950e46624e32f1'
CAMERA_SHA='d9613b5b115a78f3f58488e4fff53b691573b593aeeb32be4ee1f3b764f098db'
ROOT_SHA='b85fa090acc24a97467e22a481e243dac9b86a5aa5b72248747efeb3d949cd3d'
ROW_SHA='a3f6f6b06a1ade97998bef01acd7740e7ed0d37f1368956be89a781ccdf13521'
MASTER_SHA='6f0cb704f9a9e36c4ec14cfac36fa57bee022b578bcfd5ada8077f1d9c0304c3'
SOURCE_COMMIT='260fef64c10743447618822fd74638a457e363fe'
SOURCE_REPO='GrapseeAgency/the-mystrious-chat-app'
SOURCE_PATH='assets/tree-birds/tree/reconstruction/studies/maple/r10-po-f074-exact-origin-capture/f074-R10-PO-Origin.meshzip'
PO='Still Under the Sky | PO · From the seed in portrait · 390 ×'
SCENE='Maple | Where the Wing Fell · origin'
LAYER='Whole origin portrait'
ROOT_ID='1c73bbb2b483902c68e1709e'
GLB='Maple-R10-PO-f074-Whole-Seedling.glb'
MANIFEST='Maple-R10-PO-f074.renderer.json'
# Column-major; do not bake the basis rotation or quantize any source vertex or normal.
BASIS=[1,0,0,0, 0,0,-1,0, 0,1,0,0, 0,0,0,1]
ROLES={'inherited-shaft':1,'foliage':2,'growing-tip':1,'subgrade-root':8}
P='Where the Wing Fell | '


def check(c,m):
    if not c: raise ValueError(m)


def sha(b): return hashlib.sha256(b).hexdigest()


def packed(v):
    return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False).encode()


def ints(b): return [v for (v,) in struct.iter_unpack('<i',b)]


def matcol(m):
    check(len(m)==16 and all(math.isfinite(v) for v in m) and m[12:]==[0.0,0.0,0.0,1.0],
          'unsupported non-affine native matrix')
    return [m[4*i+j] for j in range(4) for i in range(4)]


def lock_source(path):
    with Path(path).open('rb') as f:
        raw=f.read(75256)
    check(len(raw)==75255 and sha(raw)==SOURCE_SHA,'Wrong published Maple archive.')
    import io
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        specs=z.infolist()
        check(len(specs)==len({q.filename for q in specs})==74 and sum(q.file_size for q in specs)==186780
              and z.testzip() is None,'Untrusted archive layout or CRC.')
        r=z.read('stage.json'); check(sha(r)==STAGE_SHA,'Unexpected stage bytes.')
        m=json.loads(r)
        check((m['schema'],m['frame'],m['scene'],m['view_layer'],m['depsgraph'],m['source_sha256'],
               m['timeline_marker'],m['trunk_original_id'])==
              ('maple-r10-po-origin-stage-capture-v1',74,SCENE,LAYER,'VIEWPORT',MASTER_SHA,
               'Cotyledons in the light',ROOT_ID),'Unexpected authored source stage.')
        check(sha(packed(m['camera']))==CAMERA_SHA and m['camera']['name']==PO,'Wrong camera.')
        check(sha(packed({'matrix':m['trunk_world_matrix'],'coordinates':m['coordinates']}))==ROOT_SHA,
              'Wrong original root or coordinate system.')
        used={'stage.json'}
        def read(rec,n=None):
            k=rec['path']
            check(k not in used,'Duplicate native data reference.')
            data=z.read(k);used.add(k)
            check(len(data)==rec['bytes'] and sha(data)==rec['sha256'] and (n is None or n==len(data)),
                  'Native member content mismatch.')
            return data
        rows0=read(m['rows']);check(sha(rows0)==ROW_SHA,'Wrong actor rows.')
        actors=[json.loads(t) for t in rows0.splitlines()]
        check(len(actors)==len(m['prototype_table'])==12 and len({a['object'][0] for a in actors})==12
              and set(a['mesh'] for a in actors)==set(range(12)),'Wrong original actor roster.')
        roles={k:sum(x['native_role']==k for x in actors) for k in ROLES}
        check(roles==ROLES and roles['subgrade-root']==8,'Wrong biological role roster.')
        check({a['object'][0] for a in actors}=={
           P+'Inherited shaft '+ROOT_ID,P+'Seed leaf on the left',P+'Seed leaf on the right',
           P+'The primary root','The Living Tip | Actual plumule above the early shoot',
           *(P+f'Side root {i:02d}' for i in range(7))},'Wrong named native organ roster.')
        groups=[]
        for i,g in enumerate(m['prototype_table']):
            check(g['index']==i and not g['uv_layers'],'Unexpected prototype or UV layout.')
            c=g['counts'];s=g['streams']
            pos=read(s['xyz_f32'],c['vertex']*12); normal=read(s['corner_normal_f32'],c['corner']*12)
            cv=ints(read(s['corner_vertex_i32'],c['corner']*4))
            tc=ints(read(s['triangle_corner_i32'],c['triangle']*12))
            tf=ints(read(s['triangle_face_i32'],c['triangle']*4))
            fa=ints(read(s['face_material_i32'],c['face']*4))
            check(all(0<=j<c['corner'] for j in tc) and all(0<=j<c['face'] for j in tf) and
                  all(0<=j<c['vertex'] for j in cv) and len({cv[j] for j in tc})==c['vertex'],
                  'Wrong topology or unreachable original vertex.')
            check(all(math.isfinite(f) for (f,) in struct.iter_unpack('<f',pos)) and
                  all(abs(math.hypot(*k)-1.0)<1.e-6 for k in struct.iter_unpack('<3f',normal)),
                  'Nonfinite original position or unsupported corner normal.')
            groups.append((g,pos,normal,cv,tc,tf,fa))
        check(used=={v.filename for v in specs},'Unexpected native archive member.')
    return m,actors,groups


def ortho(s):
    p=s['projection_matrix']
    check(s['type']=='ORTHO' and s['raster']==[390,844] and all(
        p[i]==0 for i in (1,2,3,4,6,7,8,9,12,13,14)) and p[15]==1.0 and p[0]>0 and p[5]>0 and p[10]<0,
        'The authored projection cannot be represented as a centered glTF orthographic camera.')
    o={'xmag':1/p[0],'ymag':1/p[5],'znear':(p[11]+1)/p[10],'zfar':(p[11]-1)/p[10]}
    x,y,n,f=(o[k] for k in ('xmag','ymag','znear','zfar'))
    check(0<n<f and x>0 and y>0,'Invalid exact authored frustum.')
    rec=[1/x,0,0,0,0,1/y,0,0,0,0,-2/(f-n),-(f+n)/(f-n),0,0,0,1]
    err=max(abs(a-b) for a,b in zip(rec,p))
    check(err<=1.e-14,'Native camera cannot be carried at exact numeric tolerance.')
    return o,err


def make(source):
    s,actors,groups=source
    doc={'asset':{'version':'2.0','generator':'Anuxeve Maple PO f74 exact native surface handoff'},
         'extensionsUsed':['KHR_materials_unlit'],'scene':0,'scenes':[{'name':'Maple R10 PO f74, complete captured seedling','nodes':[0]}],
         'nodes':[{'name':'Blender metres Z up to glTF Y up','matrix':BASIS,'children':[1,2]},
                  {'name':'Above-grade original living organs','children':[]},
                  {'name':'Subgrade original roots, no soil represented','children':[]}],
         'meshes':[],'materials':[],'accessors':[],'bufferViews':[]}
    buf=bytearray()
    def accessor(raw, count, component, typ, target, endpoints=None):
        check(len(buf)%4==0 and len(raw)>0,'Unaligned portable stream.')
        j=len(doc['bufferViews'])
        doc['bufferViews'].append({'buffer':0,'byteOffset':len(buf),'byteLength':len(raw),'target':target})
        buf.extend(raw)
        buf.extend(b'\0'*(-len(buf)%4))
        d={'bufferView':j,'componentType':component,'count':count,'type':typ}
        if endpoints is not None:d.update(min=endpoints[0],max=endpoints[1])
        doc['accessors'].append(d)
        return len(doc['accessors'])-1
    mids={}
    entries=[]
    for a in actors:
        g,pos,nn,cv,tc,tf,fa=groups[a['mesh']]
        check(a['source_carrier'] is None and a['persistent_id'] is None and len(a['effective_slots'])==1 and
              set(fa)=={0},'Unsupported slot override or non-direct actor.')
        label=a['effective_slots'][0][1]
        check(a['effective_slots'][0][0]=='DATA' and isinstance(label,list) and len(label)==2 and label[1] is None,
              'Wrong native material binding.')
        mi=mids.get(label[0])
        if mi is None:
            mi=len(mids);mids[label[0]]=mi
            doc['materials'].append({'name':label[0],'doubleSided':True,'extensions':{'KHR_materials_unlit':{}},
               'pbrMetallicRoughness':{'baseColorFactor':[0.56,0.56,0.56,1.0],'metallicFactor':0.0,'roughnessFactor':1.0},
               'extras':{'display_only':'neutral gray, no native rendering or sidedness claim','original_slot_label':label[0]}})
        seen={}; outp=bytearray(); outn=bytearray();idx=[]
        for corner,face in zip(tc,(face for face in tf for _ in range(3))):
            v=cv[corner]; nb=nn[12*corner:12*corner+12]
            check(fa[face]==0,'Unexpected face role.')
            k=(v,nb)
            if k not in seen:
                seen[k]=len(seen);outp.extend(pos[12*v:12*v+12]);outn.extend(nb)
            idx.append(seen[k])
        n=len(seen)
        check(n<65536,'uint16 index cap.')
        xyz=list(struct.iter_unpack('<3f',outp))
        bounds=[ [fun(v[k] for v in xyz) for k in range(3)] for fun in (min,max)]
        pa=accessor(outp,n,5126,'VEC3',34962,bounds)
        na=accessor(outn,n,5126,'VEC3',34962)
        ia=accessor(struct.pack('<'+'H'*len(idx),*idx),len(idx),5123,'SCALAR',34963,[[min(idx)],[max(idx)]])
        node=len(doc['nodes']);mesh=len(doc['meshes'])
        name,lib=a['object'];check(lib is None and mesh==a['mesh'],'Unexpected original actor mapping.')
        doc['meshes'].append({'name':g['source_mesh'][0],'primitives':[{'attributes':{'POSITION':pa,'NORMAL':na},
          'indices':ia,'material':mi,'mode':4}]})
        doc['nodes'].append({'name':name,'mesh':mesh,'matrix':matcol(a['matrix_world']),
           'extras':{'original_native_actor_name':name,'original_native_role':a['native_role'],'source_organ_id':a['source_organ_id'],
                     'source_parent_id':a['source_parent_id'],'original_material_slot':label[0]}})
        doc['nodes'][2 if a['native_role']=='subgrade-root' else 1]['children'].append(node)
        entries.append({'node':node,'mesh':mesh,'actor':name,'role':a['native_role'],'matrix_world_native_row_major':a['matrix_world'],
          'source_organ_id':a['source_organ_id'],'source_parent_id':a['source_parent_id'],'material_slot_label':label[0],
          'native_counts':g['counts'],'portable_split_vertices':n,'native_face_material_stream_sha256':g['streams']['face_material_i32']['sha256']})
    check(len(entries)==12 and len(mids)==4 and sum(e['native_counts']['triangle'] for e in entries)==2900,'Wrong total geometry.')
    cam_index=len(doc['nodes']); proj,err=ortho(s['camera'])
    doc['cameras']=[{'name':PO,'type':'orthographic','orthographic':proj,
                     'extras':{'original_raster':[390,844],'exact_native_projection_matrix_row_major':s['camera']['projection_matrix']}}]
    doc['nodes'].append({'name':PO,'camera':0,'matrix':matcol(s['camera']['world_matrix'])})
    doc['nodes'][0]['children'].append(cam_index)
    doc['extras']={'stage':'maple-r10-po-f074','source_archive_sha256':SOURCE_SHA,'scope':'native evaluated whole seedling with separately grouped roots, neutral display only',
                   'source_root_id':ROOT_ID,'scene':SCENE,'view_layer':LAYER,'frame':74,'authored_camera_extras_note':'390x844 author PO; original soil not archived'}
    doc['buffers']=[{'byteLength':len(buf)}]
    j=packed(doc);j+=b' '*(-len(j)%4)
    nbytes=28+len(j)+len(buf)
    check(nbytes<256*1024,'Portable package byte cap.')
    glb=struct.pack('<4sII',b'glTF',2,nbytes)+struct.pack('<I4s',len(j),b'JSON')+j+struct.pack('<I4s',len(buf),b'BIN\0')+buf
    handoff={'schema':'anuxeve.maple.exact-stage-portable.v1','stage':'maple-r10-po-f074','selected_frame':74,'source_scene':SCENE,
       'source_view_layer':LAYER,'source_depsgraph':'VIEWPORT','author_marker':'Cotyledons in the light',
       'exact_archive':{'repository':SOURCE_REPO,'commit':SOURCE_COMMIT,'path':SOURCE_PATH,'bytes':75255,'sha256':SOURCE_SHA,
                        'stage_sha256':STAGE_SHA,'actor_rows_sha256':ROW_SHA,'master_sha256':MASTER_SHA},
       'native_camera':s['camera'],'native_camera_sha256':CAMERA_SHA,'standard_camera_node':cam_index,'camera_projection_max_abs_coefficient_error':err,
       'native_coordinates':s['coordinates'],'root_lock':{'original_organ_id':ROOT_ID,'matrix_world_native_row_major':s['trunk_world_matrix'],'sha256':ROOT_SHA},
       'root_groups':{'above_grade_node':1,'subgrade_node':2,'glTF_basis_parent_node':0},
       'native_triangle_count':2900,'native_vertex_count':1474,'native_prototype_count':12,'draw_count':12,
       'actors':entries,'neutral_material_contract':'exact native slot labels and face assignments, gray presentation without native shader or culling claim',
       'limits':{'only_exact_stage':True,'no_fallback_stage':True,'orientation':'authored PO camera available; no fit/yaw replacement when claiming authored optics',
                 'aspect':[390,844],'no_animation':True,'no_network':True,
                 'unsupported_asset':'do not replace existing Living Tree or the distinct Magnolia specimen',
                 'roots':'retained, separately addressable; original terrain/occlusion not present'},
       'not_established':['device performance, app integration or permission to add a card','native material/lighting', 'rendered appearance or soil/contact',
                          'continuity with another frame', 'native polygons outside the source archive'],
       'glb':{'file':GLB,'bytes':len(glb),'sha256':sha(glb)}}
    return bytes(glb),handoff


def verify(glb, manifest, source):
    # Independent file-direction validator: reconstruct every original ordered
    # triangle corner from decoded GLB streams, not from the packer's vertex map.
    magic,version,declared=struct.unpack_from('<4sII',glb,0)
    jlen,jt=struct.unpack_from('<I4s',glb,12)
    blen,bt=struct.unpack_from('<I4s',glb,20+jlen)
    check((magic,version,declared,jt,bt)==(b'glTF',2,len(glb),b'JSON',b'BIN\0') and
          28+jlen+blen==len(glb) and jlen%4==blen%4==0,'Wrong independent GLB container.')
    g=json.loads(glb[20:20+jlen]);b=memoryview(glb)[28+jlen:]
    s,actors,src_groups=source
    check(len(g['nodes'])==16 and len(g['meshes'])==12 and len(g['materials'])==4 and g['nodes'][0]['matrix']==BASIS and
          g['nodes'][0]['children']==[1,2,15] and g['scenes'][0]['nodes']==[0] and g['buffers']==[{'byteLength':len(b)}],
          'Wrong authored hierarchy or buffer.')
    check(not any(k in g for k in ('images','textures','animations','skins','extensionsRequired')),
          'Unexpected route in standalone GLB.')
    def data(i,comp,typ,size,target):
        x=g['accessors'][i];v=g['bufferViews'][x['bufferView']]
        off=v.get('byteOffset',0);n=v['byteLength']
        check(x['componentType']==comp and x['type']==typ and v['buffer']==0 and
              v['target']==target and off%4==0 and 0<=off<=off+n<=len(b) and n==size*x['count'],
              'Invalid independently decoded accessor.')
        return b[off:off+n]
    count=0;verify_roots=0
    for i,a in enumerate(actors):
        p=g['meshes'][i]['primitives']
        check(len(p)==1 and p[0]['mode']==4,'Wrong exact draw shape.')
        p=p[0];e=manifest['actors'][i];nd=g['nodes'][3+i]
        check(e['node']==3+i and e['mesh']==i and nd['name']==e['actor']==a['object'][0] and nd['mesh']==i and
              nd['matrix']==matcol(a['matrix_world']) and nd['extras']['original_native_role']==a['native_role'] and
              e['material_slot_label']==g['materials'][p['material']]['extras']['original_slot_label']==a['effective_slots'][0][1][0],
              'Independent original transform, identity or effective material mismatch.')
        under=a['native_role']=='subgrade-root';verify_roots+=int(under)
        check(3+i in g['nodes'][2 if under else 1]['children'] and 3+i not in g['nodes'][1 if under else 2]['children'],
              'Wrong explicit root vs above-grade grouping.')
        q,pos,nn,cv,tc,tf,fa=src_groups[i]
        ind=data(p['indices'],5123,'SCALAR',2,34963)
        lp=data(p['attributes']['POSITION'],5126,'VEC3',12,34962)
        ln=data(p['attributes']['NORMAL'],5126,'VEC3',12,34962)
        check(len(ind)==2*len(tc) and len(lp)==len(ln),'Wrong exact triangle or normal lengths.')
        for (v,),c in zip(struct.iter_unpack('<H',ind),tc,strict=True):
            orig=cv[c]
            check(12*v+12<=len(lp) and lp[12*v:12*v+12]==pos[12*orig:12*orig+12] and
                 ln[12*v:12*v+12]==nn[12*c:12*c+12],'Native triangle ordered corner bytes changed.')
            count+=1
        check(set(fa)=={0} and len(tf)*3==len(tc),'Original face slot assignment mismatch.')
    check(count==8700 and verify_roots==8,'Incomplete original whole seedling readback.')
    check(g['nodes'][15]['matrix']==matcol(s['camera']['world_matrix']) and g['nodes'][15]['camera']==0 and
          g['cameras'][0]['extras']['exact_native_projection_matrix_row_major']==s['camera']['projection_matrix'] and
          g['cameras'][0]['orthographic']==ortho(s['camera'])[0],'Original authored camera not retained.')
    check(manifest['glb']=={'file':GLB,'bytes':len(glb),'sha256':sha(glb)},'Wrong standalone model identity.')
    return {'exact_ordered_triangle_corners':count,'decoded_actors':len(actors),'triangle_count':count//3,'zero_changed_corner_bytes':True,
            'separate_original_root_actors':verify_roots,'binary_sha256':sha(glb)}


def main():
    check(len(sys.argv)==3,'usage: pack_maple_po_f074.py <published f074 meshzip> <fresh output directory>')
    source=lock_source(sys.argv[1]); glb,m=make(source)
    m['offline_readback']=verify(glb,m,source)
    dest=Path(sys.argv[2]);dest.mkdir(mode=0o700,exist_ok=False)
    for n,b in ((GLB,glb),(MANIFEST,payload:=json.dumps(m,ensure_ascii=False,indent=2,allow_nan=False).encode()+b'\n')):
        with (dest/n).open('xb') as f:f.write(b)
        print(n,len(b),sha(b),hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest())
if __name__=='__main__':main()
