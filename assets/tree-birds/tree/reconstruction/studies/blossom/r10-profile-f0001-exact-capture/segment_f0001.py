"""Offline custody for an already sealed, exact whole Yoshino f1 archive. No Blender."""
import ctypes
import hashlib
import json
import math
import os
from pathlib import Path
import re
import stat
import tempfile
import zipfile

CAP = 64 * 1024**2
RAW_CAP = 145 * 1024**2
PART = 1_228_800
SOURCE = '8261639dea8499390d9a2de2b04109e5b2cb45891a07164632e462376375f203'
MARKER = 'Two side shoots'
SCHEMA = 'yoshino-f0001-whole-profile-meshzip-parts-v1'
SHA = re.compile(r'[a-f0-9]{64}\Z')

def need(ok, why):
    if not ok:
        raise ValueError(why)

def digest(data):
    return hashlib.sha256(data).hexdigest()

def original_zip(path, expected_size, expected_hash):
    need(0 < expected_size <= CAP and SHA.fullmatch(expected_hash), 'native seal')
    need(path.stat().st_size == expected_size and not path.is_symlink(), 'native size/path')
    with path.open('rb') as f:
        need(hashlib.file_digest(f,'sha256').hexdigest() == expected_hash, 'native seal mismatch')
    with zipfile.ZipFile(path) as z:
        rows = z.infolist()
        names = [i.filename for i in rows]
        total = sum(i.file_size for i in rows)
        need(0 < total <= RAW_CAP and len(names)==len(set(names)), 'ZIP totals/names')
        need(len(names)<= 80_000 * 16 + 2 and names[-2:]==['actors.ndjson','stage.json'], 'ZIP scope')
        need(all(re.fullmatch(r'mesh/[0-9]+/(?:position\.f32|corner_vertex\.i32|corner_normal\.f32|triangle_corner\.i32|triangle_face\.i32|face_material\.i32|uv[0-9]+\.f32)', n) for n in names[:-2]),'unexpected ZIP member')
        need(z.getinfo('stage.json').file_size <= 16*1024**2, 'stage metadata limit')
        stage=json.loads(z.read('stage.json'))
        need((stage['schema'],stage['frame'],stage['source_sha256'],stage['scene'],
              stage['view_layer'],stage['depsgraph'],stage['authored_marker'])==
             ('yoshino-profile-stage-capture-v1',1,SOURCE,'Fork / Portrait','ViewLayer','VIEWPORT',MARKER),'source stage')
        need(stage['camera']['name']=='Profile | 390 × 844' and stage['camera']['raster_effective']==[390,844], 'authored camera')
        need(stage['trunk_original_id']=='TRUNK' and 0 < stage['roster']['direct_mesh']+stage['roster']['native_instance_mesh']<=80_000,'wood/actors')
        expected=[stage['rows']]
        for proto in stage['prototype_table']:
            expected.extend(proto['streams'].values())
            expected.extend(meta for _,meta in proto['uv_layers'])
        named=[e['path'] for e in expected]
        need(len(named)==len(set(named)) and set(named)==set(names[:-1]),'manifest coverage')
        for e in expected:
            name=e['path']
            need(e['bytes']==z.getinfo(name).file_size and SHA.fullmatch(e['sha256']), 'stream size/digest syntax')
            with z.open(name) as f:
                need(hashlib.file_digest(f,'sha256').hexdigest()==e['sha256'],'stream SHA/CRC')
        return total, stage['roster']

def describe_parts(path, stage_dir, expected_bytes, expected_sha):
    result=[]
    with path.open('rb') as f:
        while data:=f.read(PART):
            h=digest(data); name=f'{len(result):02d}-{h}.part'
            with (stage_dir/name).open('xb') as w:
                w.write(data); w.flush(); os.fsync(w.fileno())
            result.append({'file':name,'bytes':len(data),'sha256':h})
    need(len(result)==math.ceil(expected_bytes/PART), 'wrong part count')
    manifest={'schema':SCHEMA,'frame':1,'authored_marker':MARKER,
              'original_source_sha256':SOURCE,
              'packed_bytes':expected_bytes,'archive_sha256':expected_sha,
              'part_capacity_bytes':PART,'parts':result}
    return manifest

def consume(folder, doc, writer):
    need(doc['schema']==SCHEMA and doc['frame']==1 and doc['authored_marker']==MARKER and
         doc['original_source_sha256']==SOURCE and doc['part_capacity_bytes']==PART,'manifest schema/source')
    need(type(doc['packed_bytes']) is int and 0<doc['packed_bytes']<=CAP and
         type(doc['decoded_bytes']) is int and 0<doc['decoded_bytes']<=RAW_CAP and
         SHA.fullmatch(doc['archive_sha256']),'manifest limits')
    rows=doc['parts']
    need(len(rows)==math.ceil(doc['packed_bytes']/PART),'part count')
    wanted={row['file'] for row in rows}|{'manifest.json'}
    need({p.name for p in folder.iterdir()}==wanted,'extra or missing package files')
    h=hashlib.sha256(); total=0
    for j,row in enumerate(rows):
        n=min(doc['packed_bytes']-total,PART)
        expected=f"{j:02d}-{row['sha256']}.part"
        need(row['file']==expected and SHA.fullmatch(row['sha256']) and row['bytes']==n, 'part descriptor')
        file=folder/expected
        s=file.lstat()
        need(stat.S_ISREG(s.st_mode) and s.st_size==n,'part path or length')
        with file.open('rb') as f:
            data=f.read(n+1)
        need(len(data)==n and digest(data)==row['sha256'],'part readback')
        h.update(data); total+=n
        if writer: writer.write(data)
    need(total==doc['packed_bytes'] and h.hexdigest()==doc['archive_sha256'],'full reassembly SHA')

def dir_move_noreplace(src,dst):
    # Managed Linux atomic promotion, no race can replace an existing package.
    lib=ctypes.CDLL(None,use_errno=True)
    fn=lib.renameat2
    fn.argtypes=[ctypes.c_int,ctypes.c_char_p,ctypes.c_int,ctypes.c_char_p,ctypes.c_uint]
    fn.restype=ctypes.c_int
    if fn(-100,os.fsencode(src),-100,os.fsencode(dst),1):
        err=ctypes.get_errno()
        raise OSError(err,os.strerror(err))

def pack(capture, dest, expected_size, expected_hash):
    need(not os.path.lexists(dest),'package already exists')
    decoded,roster=original_zip(capture,expected_size,expected_hash)
    with tempfile.TemporaryDirectory(prefix='.f0001-private-',dir=dest.parent) as transaction:
        tmp=Path(transaction)/'unadmitted'
        tmp.mkdir(mode=0o700)
        doc=describe_parts(capture,tmp,expected_size,expected_hash)
        doc.update(decoded_bytes=decoded,roster=roster)
        plain=(json.dumps(doc,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
        with (tmp/'manifest.json').open('xb') as f:
            f.write(plain); f.flush(); os.fsync(f.fileno())
        need((tmp/'manifest.json').read_bytes()==plain,'manifest readback')
        consume(tmp,json.loads(plain),None)
        dir_move_noreplace(tmp,dest)
        return doc

def join(folder, dest):
    need(not os.path.lexists(dest),'target already exists')
    mf=folder/'manifest.json'
    st=mf.lstat()
    need(stat.S_ISREG(st.st_mode) and 0<st.st_size<=65536,'manifest custody')
    doc=json.loads(mf.read_bytes())
    with tempfile.TemporaryDirectory(prefix='.f0001-rejoin-',dir=dest.parent) as transaction:
        candidate=Path(transaction)/'unadmitted.meshzip'
        with candidate.open('xb') as f:
            consume(folder,doc,f); f.flush(); os.fsync(f.fileno())
        decoded,_=original_zip(candidate,doc['packed_bytes'],doc['archive_sha256'])
        need(decoded==doc['decoded_bytes'],'decoded count mismatch')
        os.link(candidate,dest)

if __name__=='__main__':
    import sys
    need(len(sys.argv)==3,'usage: python segment_f0001.py MANIFEST_DIRECTORY NEW_ARCHIVE')
    join(Path(sys.argv[1]).resolve(strict=True),Path(sys.argv[2]).absolute())
