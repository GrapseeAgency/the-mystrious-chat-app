"""Current actual rooted33/239 Camellia architecture, original parent79
and all four living tertiary branches80..83. Original hidden terminal
donor81 stays hidden; other three original visible evergreen sprays
mounted to actual current terminal cap, true living radius support.
All existing geometry and source identities immutable."""
import ast,hashlib,json,math
from pathlib import Path
import numpy as np
from plant_graph import ArcPath
from animation_plan import branch_rows,evaluated_scalar_rows
from floral_ap3_camellia_parent193_crown_source_dec29 import ray_hits,unit,annulus
from floral_ap3_camellia_rooted33_239_compact_v2_dec29 import source as rooted
from floral_ap3_camellia_typed_crown140_compact_exact_dec29 import rooted as base_root,load,make_context,donor,phash,fhash
from floral_ap3_camellia_typed_crown_native_fields_dec29 import fields
from floral_ap3_camellia_terminal_woody_neck_dec28 import taper_existing_tube
from floral_ap3_rhodo_axis2779_contact_deflection_dec29 import source_ring_plan
D=Path(__file__).resolve().parent
P=D/'floral_ap3_camellia_parent193_crown_source_dec29.py';assert hashlib.sha256(P.read_bytes()).hexdigest()=='f757970f76baab2eb7206beeb33ba16dbfd97576d816cac04876b4239bfb1429'
NODE=next(x for x in ast.parse(P.read_text()).body if isinstance(x,ast.FunctionDef)and x.name=='attach')
text=ast.unparse(NODE).replace('a.parent == 193','a.parent == 79').replace('actual_parent=193','actual_parent=79');assert 'a.parent == 79' in text and 'actual_parent=79' in text
exec(compile(text,'<exact developmental annulus template parent79>','exec'),globals())
def source():
 C,H,prior,held,oldmeta,notes=rooted();V0,F0,groups,m0,base=base_root();assert np.array_equal(C[:len(V0)],V0)
 cfg,axes,sites,skin,att,d=fields(V0,F0,base);_,_,_,_,M,org,rotation=make_context();own=att['source_axis_id'];station=att['original_material_station'];idx=np.flatnonzero(own==79);assert len(idx)>32 and (len(idx)-1)%16==0
 ring=idx[:-1].reshape(-1,16);us=[float(station[row[0]])for row in ring];assert all(np.all(station[row]==s)for row,s in zip(ring,us)) and station[idx[-1]]==us[-1]==1.
 path=ArcPath(axes[79].points,axes[79].radii);assert max(np.linalg.norm(C[row].mean(0)-np.asarray(path.at(s)[0]))for row,s in zip(ring,us))<1e-10
 # Extend exact owner map for old already qualified 72 tertiary branches;
 # all appended first16 actual annulus vertices belong to parent72.
 hostown=list(map(int,own))
 for q in oldmeta:
  uu=source_ring_plan(axes,q);hostown.extend([72]*16+[q['original_axis']]*(16*len(uu)+1))
 assert len(hostown)==len(C)
 A=(80,81,82,83);size=len(C);parts=[C];G=[];removed=set();meta=[];tags=[];ringmap={}
 for aid in A:
  Z,J,R,m=attach(C,H,axes,aid,ring,us,188);assert not R&removed and np.array_equal(C,Z[:len(C)]),('actual new parent79 material overlap',aid)
  shift=size-len(C);parts.append(Z[len(C):]);G.extend(tuple(i if i<len(C)else i+shift for i in f)for f in J);size+=len(Z)-len(C);removed|=R;meta.append(m)
  uu=source_ring_plan(axes,m);n=len(uu);start=len(C)+16;ringmap[aid]=(uu,Z[start:start+16*n].reshape((-1,16,3)));ann=m['actual_exact_boundary_edges'];assert len(J)==ann+16+16*(n-1)+16;tags.extend([79]*ann+[aid]*(len(J)-ann))
 V=np.concatenate(parts);F=[f for j,f in enumerate(H)if j not in removed]+G;hosts=[{hostown[i]for i in f}for j,f in enumerate(H)if j not in removed]+[{i}for i in tags];assert len(hosts)==len(F)and np.array_equal(C,V[:len(C)])
 census=load('floral-ap3-camellia-typed-remaining-actors-dec29-proof.json','072ed4f6d7f879b2800f59ea84f1ae48960df1c8e12318bd44fe0e29e345e1fe');old={};new={};mounts={};hidden=[]
 for i,s in enumerate(sites):
  if s['axis'] not in A:continue
  q=donor(org,cfg,sites,M,i,188,rotation)
  if q is None:hidden.append(dict(site=i,axis=s['axis'],birth=s['birth'],original_station=s['station'],actual_source_hidden=True));continue
  g,L,k,w=q;x=next(q for q in census['actors']if q.get('site')==i);n=x['name'];P=L+np.asarray(s['point']);assert k=='foliage' and s['station']==1. and phash(P)==x['original_world_sha256']==x['candidate_world_sha256'] and fhash(g.f)==x['faces_sha256'];old[n]=dict(points=P,faces=g.f);uu,R=ringmap[s['axis']];assert uu[-1]==1.;center=R[-1].mean(0);T=unit(center-R[-2].mean(0));rad=float(np.linalg.norm(R[-1]-center,axis=1).max());Q,factor=taper_existing_tube(P,rad);pivot=Q[:8].mean(0);sr=float(np.linalg.norm(Q[:8]-pivot,axis=1).max());delta=center-T*min(.00065,.35*rad,.75*sr)-pivot;Q+=delta;new[n]=dict(points=Q,faces=g.f,neck_roles=list(range(32)));mounts[n]=dict(original_site=i,original_axis=s['axis'],original_station=s['station'],original_birth=s['birth'],original_scale=w,actual_parent_cap_radius_m=rad,actual_neck_factor=factor,actual_rigid_translation_m=delta.tolist())
 assert len(new)==3 and any(x['axis']==81 for x in hidden)
 assert len(prior)==239 and len(held)==10;prior.update(held)
 return C,H,V,F,G,removed,hosts,old,new,mounts,meta,prior,hidden
