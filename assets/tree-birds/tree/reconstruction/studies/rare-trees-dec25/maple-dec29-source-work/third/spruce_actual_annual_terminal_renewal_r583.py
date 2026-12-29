"""R583 Blue Spruce true annual terminal renewal on exact original R579 wood.
A subset of actual vigorous old shoot terminals continues perennial extension;
new needle roots on real new woody ring edges, not old dead needle sockets.
Native/wider leaf contacts held; old D6 source unchanged. Year timing modeled.
"""
import argparse,hashlib,json,math,sys
from pathlib import Path
import numpy as np
D6=Path('/workspace/shared/rare-trees-dec25/colorado-blue-spruce/revision-d6/Source')
def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return (json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def unit(x):return x/max(1e-14,np.linalg.norm(x))
def rodr(a,b,x):
    a=unit(a);b=unit(b);v=np.cross(a,b);s=np.linalg.norm(v);c=a@b
    if s<1e-12:assert c>0;return x.copy()
    u=v/s;return x*c+np.cross(u,x)*s+u*(x@u)*(1-c)

def main(src,old,root,out):
    here=Path(__file__).resolve().parent;sys.path.insert(0,str(here.parent));from spruce_actual_linked_needle_surface_r577 import capture,tri_hits
    from eucalyptus_linked_wood_prefix_v735 import faces_for_rings,check
    from maple_actual_decusssate_nodes_v196 import mesh,query,overlap,tri
    sys.path.insert(0,str(src));sys.dont_write_bytecode=True
    import crown_modules as C
    a=old.read_bytes();b=root.read_bytes();assert H(a)=='662300b03a6c20a3a4f28976cdc78265f54af39212ad104c963a80660d954f7b' and H(b)=='2c164c7c5fdf582c333c68019fb6a4753e9fce5425d24dbabf743830fb9040ba';D=json.loads(a);S=json.loads(b)['sites'];templates=[];res=[];global_min=1.;maxerr=0.;NGEN=32;totalroots=0
    for var in (0,1):
        m,w,l=capture(C,var);old_donors=D['templates'][var]['donors'];assert len(w)==12
        # Actual strongest physical old terminal shoots (length and apical
        # calibre). Seven continue, short narrower others naturally age out.
        vigor=[(C.path_length(h['path'])*math.sqrt(h['r1']/.001),h['id'])for h in w];productive=sorted(i for _,i in sorted(vigor,reverse=True)[:7]);stock=[];rows=[];minimum=math.inf;rootmin=1.;holds=[]
        for h in w:
            i=h['id'];j,k=h['vertex'];base=np.asarray(m.vertices[j:k],'f8').reshape(4,6,3);rings=list(base.copy());nodes=[];seg=[]
            assert np.array_equal(base.reshape(-1,3),np.asarray(D['templates'][var]['vertices'])[i*24:(i+1)*24]);c=rings[-1].mean(0);original_axis=unit(rings[-1].mean(0)-rings[-2].mean(0));direction=original_axis;old_radius=np.linalg.norm(rings[-1]-c,axis=1).mean();old_local=[q for q in old_donors if q['host']==i];assert old_local
            if i in productive:
                serial=0
                for gen in range(NGEN):
                    salt=(var+1)*1.73+(i+1)*2.01+(gen+1)*.919;length=.030+.0065*math.sin(salt)+.0035*math.cos(salt*.771);assert .018<length<.043
                    start=len(rings)-1;c=rings[-1].mean(0);radial=rings[-1]-c;r=np.linalg.norm(radial,axis=1).mean();u=unit(radial[0]-direction*(radial[0]@direction));w0=unit(np.cross(direction,u));target=unit(direction+.06*math.sin(salt)*u+.07*math.cos(salt)*w0+.018*np.array([0.,0.,1.]))
                    if target@original_axis<.88:target=unit(.66*target+.34*original_axis)
                    rr=max(min(old_radius,.00032),r*.93);p=c.copy();nextdir=direction
                    for jj in range(1,4):
                        t=jj/3.;mid=(jj-.5)/3.;nextdir=unit(direction*(1-t)+target*t);p+=unit(direction*(1-mid)+target*mid)*length/3.;q=r*(1-t)+rr*t;rings.append(p+np.stack([rodr(direction,nextdir,x)*q/r for x in radial]))
                    direction=nextdir;n=max(6,int(length/.0027));assert 6<=n<=16
                    for k0 in range(n):
                        t=.07+.87*(k0+.5)/n;z=t*3;j=min(2,int(z));f=z-j;idx=start+j;center=rings[idx].mean(0)*(1-f)+rings[idx+1].mean(0)*f;axis=unit(rings[idx+1].mean(0)-rings[idx].mean(0));v0=unit(rings[idx][0]-rings[idx].mean(0));v0=unit(v0-axis*(v0@axis));w1=unit(np.cross(axis,v0));phi=serial*2.399963+(.21*math.sin(salt+serial*.71));side=v0*math.cos(phi)+w1*math.sin(phi);R=[rings[idx][k]*(1-f)+rings[idx+1][k]*f-center for k in range(6)];k=max(range(6),key=lambda k:unit(R[k])@side);seat=rings[idx][k]*(1-f)+rings[idx+1][k]*f;rd=unit(R[k]-axis*(R[k]@axis));d=unit(.95*rd+.25*axis);srcleaf=old_local[(serial*17+gen*13)%len(old_local)];nodes.append(dict(generation=gen,host_stem=i,node_serial=serial,station=t,root_ring=idx,ring_sector=k,edge_fraction=f,seat=seat.tolist(),normal=rd.tolist(),direction=d.tolist(),original_same_stem_needle_donor_id=srcleaf['id'],original_needle_length=srcleaf['length'],original_needle_radius=srcleaf['radius']));serial+=1
                    vv=np.asarray(rings).reshape(-1,3);f=faces_for_rings(len(rings));area,vol=check(vv,f);minimum=min(minimum,area);assert np.array_equal(vv[:24],base.reshape(-1,3));seg.append(dict(generation=gen,start_ring=start,end_ring=len(rings)-1,annual_actual_length_m=length,new_needle_count=n,closed_positive_volume_m3=vol))
            vv=np.asarray(rings).reshape(-1,3);F=faces_for_rings(len(rings));stock.append(mesh(vv,F));root_checks=[]
            for z in nodes:
                j=z['root_ring'];k=z['ring_sector'];f=z['edge_fraction'];p=np.asarray(z['seat']);err=float(np.linalg.norm(p-(vv[6*j+k]*(1-f)+vv[6*(j+1)+k]*f)));assert err==0.;maxerr=max(maxerr,err);d=np.asarray(z['direction']);dots=[]
                for kk in ((k-1)%6,k):
                    ix=[j*6+kk,j*6+(kk+1)%6,(j+1)*6+(kk+1)%6,(j+1)*6+kk];Q=vv[ix]
                    for tris in (((0,1,2),(0,2,3)),((0,1,3),(1,2,3))):
                        for t in tris:
                            if 6*j+k in [ix[p]for p in t]and 6*(j+1)+k in [ix[p]for p in t]:
                                a,b,c=Q[list(t)];dots.append(float(unit(np.cross(b-a,c-a))@d))
                assert len(dots)==4;dot=min(dots);global_min=min(global_min,dot);rootmin=min(rootmin,dot);totalroots+=1
                if dot<=0:holds.append([i,z['generation'],z['node_serial'],dot])
            rows.append(dict(wood_id=i,productive=i in productive,original_ring_sha256=H(base.astype('<f8').tobytes()),wood_vertices=vv.tolist(),segments=seg,new_needle_roots=nodes))
        # Exact actual completed local wood across all original+successor stems,
        # using actual shared old interface exemption only (both old face rows).
        tests=0;woodholds=[];selfholds=[]
        for i,X in enumerate(stock):
            for j,Y in enumerate(stock):
                if j<=i or not overlap(X,Y):continue
                ev=[]
                for d in (0,1):
                    U=X['Q'][d];W=Y['Q'][d];a,b=query(U,W);tests+=len(a);f=U['face'][a];g=W['face'][b];newa=(f>=18)&(f!=len(X['faces'])-2)&(i in productive);newb=(g>=18)&(g!=len(Y['faces'])-2)&(j in productive);sel=newa|newb;a=a[sel];b=b[sel]
                    if len(a):
                        z=tri_hits(U['T'][a],W['T'][b]);
                        if np.any(z):ev.append([d,int(z.sum())])
                if ev:woodholds.append([i,j,ev])
            if i not in productive:continue
            for d in (0,1):
                U=X['Q'][d];T,_=tri(X['faces'],d);a,b=query(U,U);tests+=len(a);f=U['face'][a];g=U['face'][b];newa=(f>=18)&(f!=len(X['faces'])-2);newb=(g>=18)&(g!=len(X['faces'])-2);sel=(a<b)&(newa|newb)&~np.any(T[a,:,None]==T[b,None,:],axis=(1,2));a=a[sel];b=b[sel]
                if len(a):
                    z=tri_hits(U['T'][a],U['T'][b]);
                    if np.any(z):selfholds.append([i,d,int(z.sum())])
        templates.append(rows);res.append(dict(variant=var,actual_productive_original_terminal_ids=productive,actual_original_stems=len(rows),actual_new_closed_terminal_generations=sum(len(x['segments'])for x in rows),actual_new_needle_root_sites=sum(len(x['new_needle_roots'])for x in rows),actual_min_positive_double_area_m2=minimum,actual_min_root_outward_direction_dot=rootmin,actual_root_orientation_holds=holds,actual_new_wood_cross_holds=woodholds,actual_new_wood_self_holds=selfholds,actual_aabb_triangle_candidates=tests));print('variant',var,'productive',productive,'new wood holds',len(woodholds),'root holds',len(holds),flush=True)
    # Actual original site phase, new distinct local annual node clocks. Keep
    # the original source site clocks; modeled new spring onset occurs after
    # the original fan first extension completes. No needle reuse/regenerating
    # old root. Exact new root clocks derived from actual new segment station.
    stats={};rost=[];maxgen=0
    for site in S:
        r=site['original'];host=site['host'];idx=site['local_site'];var=site['template_variant'];first=float(math.floor(r['birth']+.29)+1+.17+.055*((host*97+idx*131)%997)/996.);row=dict(host=host,site=idx,variant=var,original_birth=r['birth'],original_retire=r['retire'],original_scale=r['scale'],first_successor_spring_year=first,annual_period_year=1.,new_shoot_extension_year=.11,needle_open_duration_year=.055,needle_lifespan_model_years=[4.7,8.1]);rost.append(row)
        for age in (6.2,13.2,23.2,34.2):
            if not r['birth']<age<r['retire']:continue
            q=stats.setdefault(str(age),dict(active_original_sites=0,actual_new_wood_generations_started=0,new_needle_nodes_started=0,new_needle_nodes_model_live=0));q['active_original_sites']+=1;n=max(0,int(math.ceil(age-first)));assert n<=NGEN;maxgen=max(maxgen,n);q['actual_new_wood_generations_started']+=n*7
            for h in templates[var]:
                for leaf in h['new_needle_roots']:
                    gen=leaf['generation']
                    if gen>=n:break
                    born=first+gen+.11*leaf['station']+.003;life=4.7+3.4*((host*97+idx*157+leaf['node_serial']*389)%997)/996.
                    if age>born:q['new_needle_nodes_started']+=1
                    if born+.055<=age<born+.055+life:q['new_needle_nodes_model_live']+=1
    source=raw(dict(scope='actual local spruce annual terminal source and new physical needle root nodes, no body/contact native claim',prior_R579_source_sha256=H(a),prior_R580_source_sha256=H(b),templates=templates,original_site_clocks=rost));out.mkdir(exist_ok=False);(out/'spruce-actual-annual-terminal-renewal-r583-source.json').write_bytes(source);q=dict(scope='actual local spruce annual terminal wood stock, literal new needle root surface and source modeled seasonal clocks. No needle body/external/wind/native or artist claim.',actual_source_sha256=H(source),actual_source_bytes=len(source),actual_original_linked_sites=len(S),maximum_representative_annual_generation=maxgen,actual_new_root_witnesses=totalroots,actual_max_root_edge_error_m=maxerr,min_actual_root_outward_direction_dot=global_min,templates=res,statistics=stats,old_R579_local_geometry_and_R580_roots_unchanged=True)
    (out/'spruce-actual-annual-terminal-renewal-r583-proof.json').write_bytes(raw(q));print(json.dumps({k:v for k,v in q.items()if k!='templates'},indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--source',type=Path,default=D6);[p.add_argument(k,type=Path)for k in ('old','root','out')];a=p.parse_args();main(a.source,a.old,a.root,a.out)
