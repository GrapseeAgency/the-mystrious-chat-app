"""Check independent calendar reconstruction against actual Windrow instances.
Run after reopening the saved file. Keep a witness at both sides of the year boundary.
"""
import bpy,sys,json,numpy as np,hashlib
from pathlib import Path
from mathutils.kdtree import KDTree
from mathutils import Vector as V
from math import floor
here=Path(__file__).resolve().parent
sys.dont_write_bytecode=True
sys.path.insert(0,str(here))
from shelter import read,smooth
s=bpy.context.scene;D=bpy.data;g=bpy.context.evaluated_depsgraph_get()
out=Path(sys.argv[-1]);out.mkdir(exist_ok=True,parents=True)
ledger=json.loads(D.texts['Windrows | from a socket to turf'].as_string())
cohorts={D.objects[n]:{k:read(D.objects[n],k).astype('f') for k in ('variant','chord_m','first_flush','last_flush',
    'abscission','float_days','wr_touch','wr_slide','wr_age_limit','ground_facing')} for n in ledger['stations']}
assert sum(len(d['variant'])for d in cohorts.values())==s['carried_leaves']
flat=D.collections['21 | In the litter · nineteen folded fans']
fan=sorted(flat.objects,key=lambda q:q['variant_id'])
def topology(m):
    a=np.empty(len(m.loops),'i');m.loops.foreach_get('vertex_index',a);return hashlib.sha256(a.tobytes()).hexdigest()
for j,blade in enumerate(fan):
    assert blade['variant_id']==j and blade['from_lamina']==ledger['variant'][j]
    assert topology(blade.data)==topology(D.objects[blade['from_lamina']].data)
def expected(m,t):
    local=np.float32(t-1800.)
    age=(local+np.float32(51.)-(m['abscission']+m['float_days']))%np.float32(180.)
    born=local-age-m['float_days']
    left=m['wr_age_limit']-age
    idx=np.flatnonzero((born>m['first_flush'])&(born<m['last_flush'])&(left>0))
    x=age[idx];r=m['wr_age_limit'][idx];q=m['wr_touch'][idx].copy()
    q+=m['wr_slide'][idx]*smooth(x/2.19)[:,None]
    y=smooth(x/.49)*(1.-smooth((x-.49)/(1.93-.49)))
    q[:,2]+=.189*m['chord_m'][idx]*y-.119*(1.-smooth((r-x)/np.minimum(17.,.59*r)))
    return idx,q,x,born[idx],left[idx]
# This check reconstructs every expected origin separately from the
# network. No camera culling, screenshots or object bounding boxes.
frames={};books={}
for t in (1,100,118,128,146,170,494,837,1374,1735,2189,2265,2447,2596,2609,2618,2628,2636,2645,2648.875,2649.125,2669,2704,2742):
    s.frame_set(floor(t),subframe=t-floor(t));actual={o:[]for o in cohorts}
    copies=0;live=0
    for row in g.object_instances:
        if not row.is_instance:continue
        name=row.object.name
        if name.startswith('Windrow ·'):
            M=row.matrix_world
            actual[row.parent.original].append((M.translation[:],M.col[0].xyz.length,int(name[-2:])))
            copies+=1
        elif name.startswith('Leaf ·') and row.matrix_world.translation.z>.1:live+=1
    count=0;last=0;off=0.;size=0.;wrong=0;unmatched=0;lost=0;multiple=0;ongoing=0;loft=0;summary={}
    for o,m in cohorts.items():
        idx,p,age,birth,left=expected(m,t)
        if o.hide_viewport and o.hide_render:idx=idx[:0];p=p[:0];age=age[:0];birth=birth[:0]
        count+=len(idx)
        if len(idx)==0:
            unmatched+=len(actual[o]);continue
        size0=m['chord_m'][idx];var=m['variant'][idx]
        resting=(age>2.19)&(left>np.minimum(17.,m['wr_age_limit'][idx]*.59))
        last+=int(np.sum(np.floor((birth+51.)/180.)<np.floor((t+51.-1800.)/180.)))
        ongoing+=int(np.sum(resting))
        index=KDTree(len(p))
        for j,pt in enumerate(p):index.insert(V(pt),j)
        index.balance()
        seen=set()
        for pos,chord,kind in actual[o]:
            _,j,dist=index.find(V(pos))
            if j in seen:multiple+=1
            seen.add(j)
            off=max(off,dist);size=max(size,abs(float(size0[j])-chord))
            wrong+=int(round(float(var[j]))!=kind)
            if pos[2]>.1:loft+=1
            if t in (2648.875,2649.125,2669) and resting[j]:summary[(o.name,int(idx[j]))]=(pos,kind)
        lost+=len(idx)-len(seen)
    frame=dict(expected=count,observed=copies,past_year=last,resting=ongoing,
        raised_live_leaf_origins=live,worst_pos_mm=off*1000,worst_chord_mm=size*1000,variant_mismatch=wrong,
        not_matched=unmatched,missing=lost,duplicate=multiple,lofted_above_10cm=loft)
    frames[t]=frame
    if summary:books[t]=summary
    print('LEDGER',t,frame,flush=True)
assert all(r['observed']==r['expected'] and r['not_matched']==r['missing']==r['duplicate']==r['variant_mismatch']==r['lofted_above_10cm']==0 for r in frames.values())
assert max(r['worst_pos_mm']for r in frames.values())<.15
assert max(r['worst_chord_mm']for r in frames.values())<.01
assert frames[2645]['observed']>2000 and frames[2645]['raised_live_leaf_origins']==0
assert frames[2669]['past_year']>1000 and frames[2669]['raised_live_leaf_origins']>20000
common=set(books[2648.875])&set(books[2649.125])&set(books[2669])
assert len(common)>500
peak=max(np.linalg.norm(np.subtract(books[2648.875][k][0],books[2669][k][0]))for k in common)
assert peak<.000003
lineage=hashlib.sha256(json.dumps(sorted(common),ensure_ascii=False).encode()).hexdigest()
records=dict(master=hashlib.sha256(Path(D.filepath).read_bytes()).hexdigest(),variants=len(fan),leaf_stations=s['carried_leaves'],fields=ledger['stations'],
    scope='Per-field expected positions, scale and prototype verified against actual instances at saved animation poses. No claim of continuous collision, cultivar rates or exact moisture simulation.',
    in_place_across_winter=len(common),station_set_sha256=lineage,max_position_change_mm=1000.*float(peak),frames=frames)
(out/'windrows.json').write_text(json.dumps(records,indent=2,ensure_ascii=False))
print('PASS WINDROWS',len(common),len(frames),sum(r['observed']for r in frames.values()),flush=True)

