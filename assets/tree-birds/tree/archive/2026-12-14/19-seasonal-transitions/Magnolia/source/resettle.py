"""Account for narrow fibres that miss the surface on an outer edge.
Run against the first Unfurl in its own folder. Writes a *new* file.
The shared original leaf cage, transforms and material slots do not change.
"""
import runpy,sys,bpy,time,hashlib,json,numpy as np,collections
from pathlib import Path
D=Path(sys.argv[sys.argv.index('--')+1]).resolve()
out=Path(sys.argv[sys.argv.index('--')+2]).resolve()
out.mkdir(parents=True,exist_ok=True)
assert not (out/'Magnolia-Unfurl.blend').exists()
base=Path(bpy.data.filepath)
assert D!=out and D==base.parent
sc=next(q for q in bpy.data.scenes if q.name.startswith('01'))
bpy.context.window.scene=sc
assert sc['Edition'].startswith('Unfurl')
bpy.context.preferences.edit.use_global_undo=False
bpy.context.preferences.filepaths.save_version=0
m=runpy.run_path(str(Path(__file__).resolve().with_name('fibres.py')),run_name='fibre_readback')
h=m['H'];K=m['K']
t0=time.time()
def log(*v):print('FIT',round(time.time()-t0,2),*v,flush=True)
def observe():
    absent=collections.Counter();p=0
    for fr in (1285,1319,1434):
        sc.frame_set(fr);dg=bpy.context.evaluated_depsgraph_get()
        for i in range(16):
            o=bpy.data.objects['Blade %02d • lamina and veins'%i].evaluated_get(dg)
            rec=m['tessellated'](o)
            p+=rec['fibres'];absent.update(rec['missing'])
        log(fr,'surfaces',p,'remaining contacts to fit',sum(absent.values()))
    return absent,p
missed,observed=observe()
log('Original exceptions',dict(missed))
assert 0<len(missed)<K*.1
# Use a physically adjacent shared edge with two supporting sides.
# Leave the form, the direction and the taper of each fibre unchanged.
sc.frame_set(1319)
blade=bpy.data.objects['Blade 11 • lamina and veins'].evaluated_get(bpy.context.evaluated_depsgraph_get())
tree=blade.data
old=(m['field'](tree,'Unfurl underside')<.5)&(m['field'](tree,'Unfurl hair')<.5)
pts=m['arr'](tree.vertices)[old]
a=m['field'](tree,'Axil tissue')[old]
inverse=np.full(len(old),-1,'i');inverse[old]=np.arange(len(pts))
r=np.empty(len(tree.edges)*2,'i');tree.edges.foreach_get('vertices',r)
r=r.reshape(-1,2);edges=inverse[r[old[r].all(1)]]
edges=edges[(a[edges]<.5).all(1)]
freq=collections.Counter()
for poly in tree.polygons:
    q=inverse[np.asarray(poly.vertices)]
    if min(q)<0 or max(a[q])>=.5:continue
    for i,v in enumerate(q):freq[tuple(sorted(map(int,(v,q[i-1]))))]+=1
assert set(freq.values())=={1,2}
deep={i for e in freq if freq[e]==1 for i in e}
interior=np.asarray([e for e in freq if freq[e]==2 and not set(e)&deep])
assert len(interior)>500
def nearest(root):
    x=pts[interior[:,0]]
    dx=pts[interior[:,1]]-x
    f=np.clip(np.sum(dx*(root-x),axis=1)/np.sum(dx**2,axis=1),.14,.86)
    offset=x+dx*f[:,None]-root
    d=np.linalg.norm(offset,axis=1)
    j=int(np.argmin(d))
    return [int(interior[j,0]),int(interior[j,1]),float(f[j])],float(d[j]*1000.),offset[j]
ob=bpy.data.objects[h['down']['reference']];carrier=ob.data
anchors=m['field'](carrier,'Unfurl anchor').reshape(-1,5,3)
xyz=m['arr'](carrier.vertices).reshape(-1,5,3)
adj=[]
for i in sorted(missed):
    old=anchors[i,0].copy()
    u,v=map(int,old[:2]);f=old[2]
    pt=pts[u]*(1.-f)+pts[v]*f
    result,mm,vec=nearest(pt)
    anchors[i,:]=np.asarray(result)
    xyz[i]+=vec
    adj.append(dict(fibre=i,old=old.tolist(),new=result,old_adjoining_faces=freq[tuple(sorted((u,v)))],
                    prior_misses=missed[i],movement_in_reference_mm=mm))
carrier.attributes['Unfurl anchor'].data.foreach_set('vector',anchors.astype('f').ravel())
carrier.vertices.foreach_set('co',xyz.astype('f').ravel())
carrier.update();ob.update_tag();bpy.context.view_layer.update()
after,n=observe()
log('Post-fit',dict(after))
check=dict(scope='Three poses for 16 donors: tested every tapered strip at most once per donor-date using native triangles. Re-seat only the few attachments lacking a visible intersection on one or more of the 48 donor-frames. Lengths are donor millimetres before scaling.',
    dates=[1285,1319,1434],observations=observed,modified_fibres=len(adj),missing_before=sum(missed.values()),missing_after=sum(after.values()),corrections=adj)
(out/'edge-fit.json').write_text(json.dumps(check,indent=2)+'\n')
assert observed==n and not after,check
h['down']['inner_anchors']=adj
s=bpy.data.texts['Unfurl / organ register'];s.clear();s.write(json.dumps(h,ensure_ascii=False,indent=2))
bpy.context.window.scene=sc;sc.frame_set(1319)
(out/'unfurl.json').write_text(json.dumps(h,indent=2,ensure_ascii=False)+'\n')
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Magnolia-Unfurl.blend'),compress=True)
log('Saved',len(adj),'re-seated fibres and unchanged trajectories.')

