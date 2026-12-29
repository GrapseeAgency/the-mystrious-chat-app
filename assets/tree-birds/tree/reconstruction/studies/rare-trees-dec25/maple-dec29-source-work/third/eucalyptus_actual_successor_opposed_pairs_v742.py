"""V742 actual residual successor petiole/lamina articulation at same true node.
Fix V740 actual local wood/concurrent leaf conflicts without deleting or
resizing leaves. Both opposite roots rebind to actual same longitudinal ring
sectors together, original donor dimensions and generation/host/station fixed.
Old original V7291 and external V733 contacts not replayed or accepted.
"""
import argparse,hashlib,json,sys,math
from pathlib import Path
import numpy as np

def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return (json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def unit(x):return x/max(1e-14,np.linalg.norm(x))

def main(woodsource,leafsource,leafproof,out):
    here=Path(__file__).resolve().parent;sys.path.insert(0,str(here.parent));from spruce_actual_linked_needle_surface_r577 import tri_hits
    from eucalyptus_linked_wood_prefix_v735 import faces_for_rings
    from maple_actual_decusssate_nodes_v196 import mesh,query
    from eucalyptus_actual_successor_leaf_donors_v740 import leaf_shape
    wb=woodsource.read_bytes();lb=leafsource.read_bytes();p=json.loads(leafproof.read_bytes());assert H(wb)=='133969f467c6534bad62e3e9d1237c28662235a0d2914fb20a177603811cc67e'and H(lb)==p['actual_new_source_sha256']=='3c2a2bcaa945696e27d030c5093c2cb57914beb70061615dd7d02675357a4dbe';W=json.loads(wb);D=json.loads(lb);templates=[];results=[]
    for var in (0,1):
        woodtemp=W['templates'][var];old=D['templates'][var];prior=p['templates'][var];assert len(old)==1100;WV=[];WF=[];owners=[];offset=0;lookup={};woodr=[]
        for w in woodtemp:
            v=np.asarray(w['ring_vertices'],'f8');f=faces_for_rings(len(v)//6);WV.extend(v.tolist());WF.extend(tuple(offset+k for k in z)for z in f);owners.extend([w['wood_id']]*len(f));offset+=len(v);woodr.append(v.reshape(-1,6,3));
            for n in w['new_nodes']:lookup[(n['host_stem'],n['generation'],n['node'],n['opposed_side'])]=n
        wood=mesh(np.asarray(WV),WF);owners=np.asarray(owners);cand=[mesh(np.asarray(x['vertices'],'f8'),[tuple(f)for f in x['faces']])for x in old];oldv=[x['vertices'].copy()for x in cand];gen=np.asarray([x['generation']for x in old]);lo=np.asarray([x['lo']for x in cand]);hi=np.asarray([x['hi']for x in cand]);tests=0;attempts=0;changes=[]
        def checkwood(i,a):
            rr=[];narrow=0
            for d in (0,1):
                X=a['Q'][d];Y=wood['Q'][d];u,v=query(X,Y);narrow+=len(u);own=owners[Y['face'][v]]==old[i]['host_stem'];root=np.isin(X['face'][u],list(range(12))+[156]);ok=~(own&root);u=u[ok];v=v[ok]
                if len(u):
                    z=tri_hits(X['T'][u],Y['T'][v]);
                    if np.any(z):rr.append([d,int(z.sum())])
            return rr,narrow
        def peer(a,b):
            n=0;rr=[]
            if np.any(a['hi']<b['lo'])or np.any(b['hi']<a['lo']):return rr,n
            for d in (0,1):
                X=a['Q'][d];Y=b['Q'][d];u,v=query(X,Y);n+=len(u)
                if len(u):
                    z=tri_hits(X['T'][u],Y['T'][v]);
                    if np.any(z):rr.append([d,int(z.sum())])
            return rr,n
        def allcheck(i,a,skip):
            wh,n=checkwood(i,a);ph=[]
            if wh:return wh,ph,n
            ids=np.flatnonzero((np.abs(gen-gen[i])<=3)&np.all(hi>=a['lo'],axis=1)&np.all(lo<=a['hi'],axis=1));
            for j in ids:
                if j in skip:continue
                rr,m=peer(a,cand[j]);n+=m
                if rr:ph.append([int(j),rr]);break
            return wh,ph,n
        target={i//2*2 for i,r in prior['actual_remaining_new_wood_holds']}|{i//2*2 for x in prior['actual_remaining_concurrent_leaf_holds']for i in x[:2]};woodtarget={i//2*2 for i,r in prior['actual_remaining_new_wood_holds']}
        for base in sorted(target,key=lambda i:(i not in woodtarget,i)):
            wh,ph,n=allcheck(base,cand[base],{base,base+1});tests+=n;ww,pp,n=allcheck(base+1,cand[base+1],{base,base+1});tests+=n;rr,n=peer(cand[base],cand[base+1]);tests+=n
            if not wh and not ph and not ww and not pp and not rr:continue
            best=None
            # Candidate changes the actual same ring side by one/two real
            # side sectors, no free translation, no donor width/length changes.
            for step,tilt,roll in [(k,t,r)for k in (0,1,-1,2,-2,3)for t,r in ((.35,0),(.15,0),(.55,0),(-.15,0),(.35,20),(.35,-20),(.15,25),(.15,-25),(.04,35),(.04,-35))if not(k==0 and t==.35 and r==0)]:
                new=[];meta=[];attempts+=1
                for i in (base,base+1):
                    z=old[i];r=lookup[(z['host_stem'],z['generation'],z['node'],z['opposed_side'])];j=r['root_ring'];f=r['edge_fraction'];k=(r['ring_sector']+step)%6;v=woodr[r['host_stem']];center=v[j].mean(0)*(1-f)+v[j+1].mean(0)*f;root=v[j,k]*(1-f)+v[j+1,k]*f;u=unit(v[j+1].mean(0)-v[j].mean(0));rd=unit(root-center);rd=unit(rd-u*(rd@u));axis=unit(.87*rd+tilt*u);radius=np.linalg.norm(root-center);V,F,seat=leaf_shape(root,rd,axis,r['donor_length'],r['donor_width'],r['donor_roll']+math.radians(roll),radius);m=mesh(V,F);w,p1,n=allcheck(i,m,{base,base+1});tests+=n
                    if w or p1:break
                    new.append(m);meta.append(dict(id=i,old_sector=r['ring_sector'],new_sector=k,old_root=r['seat'],new_root=root.tolist(),actual_petiole_root_center=seat.tolist(),new_axial_petiole_component=tilt,new_lamina_roll_degrees=roll))
                if len(new)!=2:continue
                rr,n=peer(new[0],new[1]);tests+=n
                if rr:continue
                best=(new,meta,step);break
            if best is None:continue
            new,meta,step=best;assert (meta[1]['new_sector']-meta[0]['new_sector'])%6==3
            for i,a,m in zip((base,base+1),new,meta):cand[i]=a;lo[i]=a['lo'];hi[i]=a['hi'];m['pair_step']=step;changes.append(m)
        # Complete local source screen all new bodies and potential concurrent
        # leaf cohorts; preserve explicit actual remaining rows.
        wh=[];ph=[]
        for i,a in enumerate(cand):
            rr,n=checkwood(i,a);tests+=n
            if rr:wh.append([i,rr])
            ids=np.flatnonzero((np.arange(len(cand))>i)&(np.abs(gen-gen[i])<=3)&np.all(hi>=a['lo'],axis=1)&np.all(lo<=a['hi'],axis=1))
            for j in ids:
                rr,n=peer(a,cand[j]);tests+=n
                if rr:ph.append([i,int(j),rr])
        changes={x['id']:x for x in changes};assert all(np.array_equal(cand[i]['vertices'],oldv[i])for i in range(len(old))if i not in changes);assert not any(i in changes for i,r in wh)and not any(i in changes or j in changes for i,j,r in ph)
        rows=[]
        for i,x in enumerate(old):
            q=dict(x);q['vertices']=cand[i]['vertices'].tolist()
            if i in changes:
                z=changes[i];q['prior_root_edge']=q['root_edge'];q['root_edge']=z['new_root'];q['actual_petiole_root_center']=z['actual_petiole_root_center'];q['source_same_node_sector_shift']=z['pair_step'];q['source_axial_petiole_component']=z['new_axial_petiole_component'];q['source_lamina_roll_degrees']=z['new_lamina_roll_degrees']
            rows.append(q)
        templates.append(rows);results.append(dict(variant=var,actual_original_source_new_leaf_actors=len(rows),actual_whole_opposite_pair_reseated=len(changes)//2,actual_reseated_actors=list(changes.values()),actual_remaining_new_wood_holds=wh,actual_remaining_concurrent_leaf_holds=ph,actual_narrow_triangle_candidates=tests,actual_candidate_attempts=attempts,actual_source_f64_vertices_sha256=H(np.concatenate([x['vertices']for x in cand]).astype('<f8').tobytes())));print('variant',var,'changed pairs',len(changes)//2,'remaining wood',len(wh),'peer',len(ph),flush=True)
    b=raw(dict(scope='actual local successor complete physical leaves same-node pairs',prior_leaf_source_sha256=H(lb),templates=templates));out.mkdir(exist_ok=False);(out/'eucalyptus-actual-successor-opposed-pairs-v742-source.json').write_bytes(b);q=dict(scope='actual full local successor source same-node whole opposite pair and physical petiole/lamina articulation repair. Old original V7291/direct-linked/external V733 and wind/native/artist held.',actual_prior_wood_source_sha256=H(wb),actual_prior_leaf_source_sha256=H(lb),actual_new_source_sha256=H(b),actual_new_source_bytes=len(b),templates=results,prior_external_V733_hold_unchanged=True);(out/'eucalyptus-actual-successor-opposed-pairs-v742-proof.json').write_bytes(raw(q));print(json.dumps({k:v for k,v in q.items()if k!='templates'},indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();[p.add_argument(k,type=Path)for k in ('woodsource','leafsource','leafproof','out')];a=p.parse_args();main(a.woodsource,a.leafsource,a.leafproof,a.out)
