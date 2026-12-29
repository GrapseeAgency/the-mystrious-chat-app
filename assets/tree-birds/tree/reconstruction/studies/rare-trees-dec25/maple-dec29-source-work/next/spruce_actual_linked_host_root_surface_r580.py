"""R580: actual D6 linked crown carriers on their original living host skin.
All external 5,488 station clocks, ownership, scale and phyllotactic phase
remain exact original D6. Only root position/direction re-bound to the true
current thin/full longitudinal source edge. Local R579 mesh stays unchanged.
No full-body or cross-crown acceptance, no Blender launch.
"""
import argparse,hashlib,json,math,sys
from pathlib import Path
import numpy as np
D6=Path('/workspace/shared/rare-trees-dec25/colorado-blue-spruce/revision-d6/Source')

def H(b):return hashlib.sha256(b).hexdigest()
def raw(v):return (json.dumps(v,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def unit(v):
    v=np.asarray(v,float);n=np.linalg.norm(v);assert n>1.e-12;return v/n

def section(b,t):
    p=np.asarray(b.at(t));u=unit(np.asarray(b.at(min(1,t+.017)))-np.asarray(b.at(max(0,t-.017))));v=unit(np.cross(u,[0,0,1]if abs(u[2])<.89 else[0,1,0]));return p,u,v,unit(np.cross(u,v))

def tubular(b):
    assert b.role!='leader';sides=8;N=6;V=[];T=[]
    for j in range(N):
        t=j/(N-1);p,u,v,w=section(b,t);r=(1-t)*b.r0+t*b.r1
        if j==0:p=p-u*(min(r,.045)*.16)
        if j==N-1:p=p+u*(min(r,.045)*.16)
        for i in range(sides):
            q=i*math.tau/sides+.074*math.sin(t*4+b.id*.07);d=(v*math.cos(q)+w*math.sin(q))*r*(1+.068*math.sin(3*q+b.id*.19)+.025*math.cos(5*q-t*3));V.append((p+d).tolist());T.append((p+d*.018).tolist())
    f=[(j*sides+i,j*sides+(i+1)%sides,(j+1)*sides+(i+1)%sides,(j+1)*sides+i)for j in range(N-1)for i in range(sides)];f.extend((tuple(range(sides-1,-1,-1)),tuple((N-1)*sides+i for i in range(sides))))
    return np.asarray(T),np.asarray(V),f,sides

def site_source(b,row,T,V,S):
    N=len(V)//S;t=row['t'];center,u,v,w=section(b,t);side=unit(v*math.cos(row['phi'])+w*math.sin(row['phi']));q=t*(N-1);j=min(N-2,int(q));f=q-j
    fullc=V.reshape(N,S,3).mean(1);c=fullc[j]*(1-f)+fullc[j+1]*f;radials=[V[S*j+k]*(1-f)+V[S*(j+1)+k]*f-c for k in range(S)]
    k=max(range(S),key=lambda k:unit(radials[k])@side);i0=j*S+k;i1=(j+1)*S+k
    thin=T[i0]*(1-f)+T[i1]*f;full=V[i0]*(1-f)+V[i1]*f;rad=unit(radials[k]);rad=unit(rad-u*(rad@u));direction=unit(u*row['turn']+rad*.66)
    oldseat=center+side*(b.r0*(1-t)+b.r1*t)*.16;olddir=unit(u*row['turn']+side*.66)
    assert rad@direction>.5 and (unit(radials[k])@side)>.80
    return dict(thin=thin.tolist(),full=full.tolist(),source_edge=[i0,i1],edge_fraction=f,source_ring=j,source_side=k,sides=S,actual_full_radial=rad.tolist(),actual_direction=direction.tolist(),original_seat=oldseat.tolist(),original_direction=olddir.tolist(),original=row)

def face_contact(row,T,V,S,b,age):
    g=.26+.74*np.clip((age-b.birth)/8,0.,1.);X=T+(V-T)*g;i,j=row['source_edge'];u=row['edge_fraction'];p=np.asarray(row['thin'])+(np.asarray(row['full'])-np.asarray(row['thin']))*g;actual=X[i]*(1-u)+X[j]*u
    err=float(np.linalg.norm(p-actual));assert err<1e-12
    k=row['source_side'];ring=row['source_ring'];ns=S;direction=np.asarray(row['actual_direction']);dots=[]
    for prev in ((k-1)%S,k):
        ix=[ring*S+prev,ring*S+(prev+1)%S,(ring+1)*S+(prev+1)%S,(ring+1)*S+prev];Q=X[ix]
        # Both exact diagonal choices contain the literal longitudinal edge.
        # Test both actual adjoining triangles, not just a fitted cylinder.
        for tris in (((0,1,2),(0,2,3)),((0,1,3),(1,2,3))):
            found=False
            for tri in tris:
                vtx=[ix[n]for n in tri]
                if i in vtx and j in vtx:
                    a,c,d=Q[list(tri)];normal=unit(np.cross(c-a,d-a));dots.append(float(normal@direction));found=True
            assert found
    return err,min(dots),float(np.linalg.norm(np.asarray(row['full'])-np.asarray(row['original_seat'])))

def main(src,r579,out):
    sys.path.insert(0,str(src));sys.dont_write_bytecode=True
    import architecture as A,crown_modules as C,continuity_wood as W,spruce_bark_maturity as SB
    p=json.loads(r579.read_bytes());assert p['source_sha256']=='662300b03a6c20a3a4f28976cdc78265f54af39212ad104c963a80660d954f7b';assert all(not x['actual_wood_hold_rows']and not x['actual_peer_hold_rows']for x in p['templates'])
    P=A.build('spruce');B=W.blueprint(P,'spruce');branches={}
    for b in P.axes:
        if W.integrated_support(P,b):branches[b.id]=W.branch_geometry(P,'spruce',B,b,branches.get(b.parent))
    host_stocks={};rows=[];total=0;stats={};mindot=1.;maxmove=0.;maxerr=0.;positive=0;held=[]
    for b in P.axes:
        ss=C.stations('spruce',b)
        if not ss:continue
        if b.id in branches:
            x=branches[b.id];T=np.asarray(x['thin']);V=np.asarray(x['full']);F=x['faces'];S=x['sides']
        else:T,V,F,S=tubular(b)
        host_stocks[b.id]=dict(thin_sha256=H(T.astype('<f8').tobytes()),full_sha256=H(V.astype('<f8').tobytes()),faces_sha256=H(raw(F)),sides=S,vertices=len(V))
        for k,original in enumerate(ss):
            row=site_source(b,original,T,V,S);row.update(host=b.id,local_site=k,template_variant=b.id%2,axis_birth=b.birth)
            rows.append(row);assert row['original']==original
            for age in (6.2,13.2,23.2,34.2):
                if not original['birth']<age<original['retire']:continue
                error,dot,move=face_contact(row,T,V,S,b,age);total+=1;maxerr=max(maxerr,error);mindot=min(mindot,dot);maxmove=max(maxmove,move);z=stats.setdefault(str(age),[0,0,0]);z[0]+=1
                # Near tangent may be actual outward incident face ambiguous;
                # preserve exact roots while explicitly holding orientation.
                if dot>0.:positive+=1;z[1]+=1
                else:z[2]+=1;held.append(dict(host=b.id,site=k,age=age,minimum_incident_normal_direction_dot=dot))
    assert len(rows)==5488 and total==sum(x[0]for x in stats.values())
    srcpins={n:H((src/n).read_bytes())for n in ('architecture.py','crown_modules.py','build_tree.py','continuity_wood.py','spruce_bark_maturity.py')};d=raw(dict(scope='actual original external root position source and direction witness only; no linked full body, cross-crown, native or optic',base_source_pins=srcpins,blueprint_sha256=B['report']['geometry_sha256'],actual_original_R579_local_source_sha256=p['source_sha256'],host_stocks=host_stocks,sites=rows));out.mkdir(exist_ok=False);(out/'spruce-actual-linked-host-root-surface-r580-source.json').write_bytes(d)
    q=dict(scope='actual original external root surface and local outward direction witness only; full body, cross-crown, wind, native/optic held',new_source_sha256=H(d),new_source_bytes=len(d),source_pins=srcpins,actual_original_R579_local_source_sha256=p['source_sha256'],actual_original_blueprint_sha256=B['report']['geometry_sha256'],actual_hosts=len(host_stocks),actual_original_linked_sites=len(rows),actual_integrated_branch_stocks=len(branches),actual_root_edge_contact_witnesses=total,actual_positive_incident_normal_direction_states=positive,actual_orientation_hold_rows=held,actual_site_state_counts=stats,maximum_exact_current_root_error_m=maxerr,minimum_incident_direction_dot=mindot,maximum_root_displacement_from_buried_original_m=maxmove,original_D6_site_ownership_and_clocks_unchanged=True)
    (out/'spruce-actual-linked-host-root-surface-r580-proof.json').write_bytes(raw(q));print(json.dumps({k:v for k,v in q.items()if k!='actual_orientation_hold_rows'},indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--source',type=Path,default=D6);p.add_argument('r579',type=Path);p.add_argument('out',type=Path);a=p.parse_args();main(a.source,a.r579,a.out)
