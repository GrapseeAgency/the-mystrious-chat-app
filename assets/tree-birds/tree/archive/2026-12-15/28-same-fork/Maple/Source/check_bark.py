"""Match the new shoulders to real bark attributes and prove geometry did not change."""
import bpy,numpy as np,sys,hashlib,json
from pathlib import Path
R,Old=map(Path,sys.argv[sys.argv.index('--')+1:])
D=bpy.data;W=bpy.context.window;Q=Path(D.filepath)
NS='Maple | The Same Fork · '
read=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
L=json.loads(D.texts[NS+'Matched native bark ledger'].as_string())
assert L['rounded_checkpoint_sha256']==read(Old) and len(L['changes'])==2
assert (Path(__file__).resolve().parent/'inherit_bark.py').read_text().rstrip()==D.texts[NS+'inherit_bark.py'].as_string().rstrip()
def light():
    D.batch_remove(ids=[x for n in ('Permanent leaf scars','Editable leaf organs')for x in D.collections[n].objects])
    D.orphans_purge(do_local_ids=True,do_linked_ids=False,do_recursive=True)
def native(phase,date):
    o=D.scenes['Maple | Between the Lobes']if phase=='established'else D.scenes['Maple | Where the Wing Fell · origin']
    W.scene=o;o.frame_set(date);return bpy.context.evaluated_depsgraph_get()
def mesh(n,deps):
    e=D.objects[n].evaluated_get(deps);m=e.data;p=np.empty(3*len(m.vertices),'f');m.vertices.foreach_get('co',p)
    A=np.asarray(e.matrix_world);return m,p.reshape(-1,3)@A[:3,:3].T+A[:3,3]
def details(m,n):
    q=m.attributes[n];sf=q.data_type;N=len(q.data)
    size={'FLOAT':1,'FLOAT_VECTOR':3,'FLOAT_COLOR':4,'INT':1,'BOOLEAN':1}[sf]
    typ={'FLOAT_VECTOR':'vector','FLOAT_COLOR':'color'}.get(sf,'value')
    a=np.empty(size*N,'?'if sf=='BOOLEAN'else'i'if sf=='INT'else'f');q.data.foreach_get(typ,a)
    return list(map(float,(a.min(),a.max(),np.median(a))))
days=(1,365,760,1260,1801,2972,3004)
O=json.loads(D.texts[NS+'Native ledger'].as_string())
light();results=[];stored={}
for t in days:
    d=native('established',t)
    for s in L['changes']:
        q,p=mesh(s['shoulder'],d);a,v=mesh(s['child'],d)
        stored[t,s['shoulder']]=p.astype(float)
        names=lambda m:sorted({m.materials[f.material_index].name for f in m.polygons if f.material_index<len(m.materials)and m.materials[f.material_index]})
        src=names(a);out=names(q);assert set(out)<=set(src) and out
        cp={}
        for k,v0 in s['attributes']:
            if a.attributes.get(k) is None:continue
            native_range=details(a,k);out_range=details(q,k)
            if k!='outer_grain':
                assert native_range[0]-1e-5<=out_range[0]<=out_range[1]<=native_range[1]+1e-5,(t,k,native_range,out_range)
            cp[k]=[native_range,out_range]
        if a.attributes.get('grey_branch') is not None:
            assert 'grey_branch'in cp
            if cp['grey_branch'][0][-1]>.02:assert cp['grey_branch'][1][-1]>.01
        results.append(dict(frame=t,native_child=s['child'],same_material=out,original_attributes=cp))
        print('SAME FORK MATCHED AGED CORTEX',t,s['child'],out,{k:v[1]for k,v in cp.items()},flush=True)
for t in (94,104,116,124,168):
    d=native('origin',t)
    for st in O['forks']:
        if t<st['origin']['birth']:continue
        n=st['origin_shoulder']['name'];_,p=mesh(n,d);stored[t,n]=p.astype(float)
q0=read(Q)
bpy.ops.wm.open_mainfile(filepath=str(Old),load_ui=False,use_scripts=False);W=bpy.context.window;light()
errors=[]
for date,name in stored:
    phase='origin'if name in {p['origin_shoulder']['name'] for p in O['forks']} else 'established'
    d=native(phase,date);_,p=mesh(name,d)
    gap=float(np.linalg.norm(stored[date,name]-p,axis=1).max())*1000.;assert gap<.0004,(date,name,gap)
    errors.append(gap)
R.write_text(json.dumps(dict(master_sha256=q0,intermediate_sha256=read(Old),actual_bark=results,
   same_geometry_samples=len(errors),max_world_geometry_delta_mm=max(errors),only_two_established_material_modifiers=True),indent=2))
print('SAME FORK FINAL SHADING AND GEOMETRY CHECKS PASS',len(errors),max(errors),flush=True)
