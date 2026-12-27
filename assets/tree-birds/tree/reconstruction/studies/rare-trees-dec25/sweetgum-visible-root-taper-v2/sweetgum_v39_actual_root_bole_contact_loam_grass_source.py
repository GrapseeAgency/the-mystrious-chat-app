"""Actual root-contact near-ground physical texture/vegetation source.
Small broken earth crumbs and irregular grass tufts are seated in exact
new V232 actual inter-root bole and side-root triangulated terrain, candidate footprints conservatively
excluded from actual rooted wood's swept support. No generic decorative
ring or hiding root tips with a material. Actual root-side source contact
locations create broken ecological patches, distant original meadow retained.
Native/material/optical separate; V232 positive exact source required."""
import argparse,json,math,sys
from pathlib import Path
import numpy as np
from root_taper_source import setup,transform,digest,sha,need
from sweetgum_v22_rounded_root_shoulder_source import correct,domains
from sweetgum_v231_gradual_root_grade_recession_source_after_v34 import recess
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'ginkgo-visible-root-taper-v4'))
from ginkgo_v451_physical_root_soil_microterrain_source import makegrid,gradegrid
from ginkgo_v471_recessed_root_variable_contact_soil_source import actual_bank
from sweetgum_v232_actual_recessed_root_interroot_bole_contact_soil_source import pockets,V21,V231,V221
def heights(u,Z,x,y):
 x=np.asarray(x,float);y=np.asarray(y,float);ix=np.clip(np.searchsorted(u,x,side='right')-1,0,len(u)-2);iy=np.clip(np.searchsorted(u,y,side='right')-1,0,len(u)-2);s=(x-u[ix])/(u[ix+1]-u[ix]);t=(y-u[iy])/(u[iy+1]-u[iy]);a=Z[iy,ix];b=Z[iy,ix+1];c=Z[iy+1,ix+1];d=Z[iy+1,ix];h0=np.where(s>=t,(1-s)*a+(s-t)*b+t*c,(1-t)*a+s*c+(t-s)*d);h1=np.where(s+t<=1,(1-s-t)*a+s*b+t*d,(1-t)*b+(s+t-1)*c+(1-s)*d);return np.minimum(h0,h1),np.maximum(h0,h1)
def main():
 p=argparse.ArgumentParser()
 for n in ('cache','oldroot','root','soil','out','proof'):p.add_argument('--'+n,type=Path,required=True)
 p.add_argument('--soil-sha',required=True)
 a=p.parse_args();need(not a.out.exists()and not a.proof.exists()and sha(a.oldroot)==V21 and sha(a.root)==V231 and sha(a.soil)==a.soil_sha,'actual exact positive V231/V232 refined root and ground authority')
 old=json.loads(a.oldroot.read_text());rp=json.loads(a.root.read_text());sp=json.loads(a.soil.read_text());need(not rp['held_new_root_crossings_or_floating']and not sp['held_new_possible_floating_or_unburied_tips']and sp['actual_source_v231_recessed_root_proof_sha256']==V231 and sp['actual_previous_v221_physical_soil_proof_sha256']==V221,'exact pre-existing positive actual rooted source and soil grade')
 roots,ages,keys,used,tri,role,fids,rings=setup(a.cache);need(roots==old['root_plan'],'exact original physical root axes');tr,trids,_=domains(a.cache,roots,used);bt=tri[np.all(np.isin(used[tri],trids),axis=1)];need(len(bt)==sp['actual_source_low_bole_triangle_count'],'actual same exact V232 low bole source triangles');u=makegrid();X,Y,z=gradegrid(u);J=[];W=[]
 for i,(age,V)in enumerate(zip(ages,keys)):
  q=recess(correct(transform(V,age,roots),age,roots,tr,trids),age,roots);need(digest(q)==rp['source_key_rows'][i]['source_v23_full_sha256'],'actual exact refined physical root shape');w=q[used];base,_,marks=actual_bank(u,roots,rings,w,age);rr=tr[0];center=q[rr[rr>=0]].astype(float).mean(0);h,_,_=pockets(u,roots,w,bt,center,marks,age,base);Z=(z+h).astype(np.float32);need(digest(np.stack((X,Y,Z),axis=-1).astype(np.float32))==sp['actual_new_soil_shape_keys'][i]['actual_new_soil_xyz_sha256'],'actual exact V232 source root and bole contact terrain geometry');W.append(w);J.append(Z.astype(float))
 # Exact both endpoint source root triangle AABB sweep. Max projected
 # displacement margin conservative for fine grass/crumbs around ground
 # (root Z low; source root wood wind negligible but margin retained).
 scopes=[]
 for i in range(len(ages)-1):
  v=np.concatenate((W[i][tri],W[i+1][tri]),axis=1).astype(float);lo=v[:,:,:2].min(1)-.012;hi=v[:,:,:2].max(1)+.012;top=v[:,:,2].max(1)+.003;scopes.append((lo,hi,top,np.minimum(J[i],J[i+1])))
 def clear(x,y,r):
  for lo,hi,top,Z in scopes:
   ok=np.all((lo<=np.asarray([x+r,y+r]))&(hi>=np.asarray([x-r,y-r])),axis=1)
   if not ok.any():continue
   # Soil minimum at candidate footprint bounds, conservative broad.
   xx=np.asarray([x-r,x-r,x+r,x+r,x]);yy=np.asarray([y-r,y+r,y-r,y+r,y]);h=heights(u,Z,xx,yy)[0];i0=max(0,int(np.searchsorted(u,x-r)-1));i1=min(len(u)-1,int(np.searchsorted(u,x+r)+1));j0=max(0,int(np.searchsorted(u,y-r)-1));j1=min(len(u)-1,int(np.searchsorted(u,y+r)+1));floor=min(float(h.min()),float(Z[j0:j1+1,i0:i1+1].min()))
   if float(top[ok].max())>=floor-.0015:return False
  return True
 rng=np.random.default_rng(8820163);contacts=np.asarray([r['actual_side_grade_contact_xy_m']for r in sp['actual_new_soil_shape_keys'][-1]['actual_side_contacts']]+[r['actual_pocket_xy_m']for r in sp['actual_new_soil_shape_keys'][-1]['actual_interroot_bole_contact_pockets']],float);need(len(contacts)>0,'actual mature side root contact source points')
 clods=[];grass=[];cells=set();reject={'clod':0,'grass':0}
 # Broken nonconcentric clusters follow actual root-side intersections.
 # Very fine near-contact earth fragments plus irregular broader ground.
 for i in range(2200):
  if i<1550:
   p=contacts[int(rng.integers(len(contacts)))];xy=p+rng.normal(0,.09+ .035*(i%4),2)
  else:xy=rng.uniform(-1.65,1.65,2)
  x,y=map(float,xy);rad=float(rng.uniform(.004,.017));h=float(rad*rng.uniform(.18,.6));cell=(round(x/.009),round(y/.009))
  if cell in cells or (x*x+y*y<.055)or not clear(x,y,rad*1.45):reject['clod']+=1;continue
  cells.add(cell);phase=float(rng.uniform(0,math.tau));v=[float(rng.uniform(.70,1.25))for _ in range(7)];clods.append({'xy':[x,y],'radius_m':rad,'height_m':h,'phase':phase,'edge_radius_variation':v,'soil_material_index':int(rng.choice(5,p=[.22,.31,.27,.14,.06]))})
  if len(clods)>=680:break
 for i in range(2200):
  x,y=map(float,rng.uniform(-1.8,1.8,2));r=math.hypot(x,y)
  # Smaller actual earth patches bank between true roots, grass density
  # increases irregularly into old meadow; avoid root mantle cover.
  prob=.18+.65*float(np.clip((r-.38)/.88,0,1));prob*=.78+.22*math.sin(8.2*x+6.5*y)
  if rng.random()>prob:continue
  rad=float(rng.uniform(.012,.032));h=float(rng.uniform(.027,.079));phase=float(rng.uniform(0,math.tau));lean=float(rng.uniform(.013,.045))
  if not clear(x,y,rad+lean+.008):reject['grass']+=1;continue
  grass.append({'xy':[x,y],'tuft_radius_m':rad,'height_m':h,'lean_m':lean,'phase':phase,'blade_count':int(rng.integers(2,5)),'grass_material_index':int(rng.integers(5))})
  if len(grass)>=420:break
 need(len(clods)>=120 and len(grass)>=100,'actual candidate ecological near-ground detail population outside swept wood')
 faces=[];materials=[];objrows=[];ptr=0
 # Derive real irregular soil crumb with lower ring embedded into both
 # actual source triangle choices and irregular shallow crown.
 for r in clods:
  F=[];n=7
  for j in range(n):
   k=(j+1)%n;F.extend(((j,k,n+k,n+j),(n+j,n+k,2*n)))
  faces.extend([[ptr+x for x in f]for f in F]);materials.extend([r['soil_material_index']]*len(F));objrows.append({'type':'clod','first_vertex':ptr,'vertex_count':15,**r});ptr+=15
 for r in grass:
  n=r['blade_count']
  for j in range(n):
   k=ptr+j*5;faces.extend(((k,k+1,k+2,k+3),(k+2,k+4,k+3)));materials.extend([5+r['grass_material_index']]*2)
  objrows.append({'type':'grass','first_vertex':ptr,'vertex_count':n*5,**r});ptr+=n*5
 def geo(Z,age):
  out=[];maxbase=0.;mintop=math.inf
  for r in objrows:
   P=np.asarray(r['xy']);ph=r['phase']
   if r['type']=='clod':
    A=ph+np.arange(7)*math.tau/7;dir=np.c_[np.cos(A),np.sin(A)];rad=r['radius_m']*np.asarray(r['edge_radius_variation']);lo=P+dir*rad[:,None];up=P+dir*.66*rad[:,None];l0,l1=heights(u,Z,lo[:,0],lo[:,1]);z0,z1=heights(u,Z,up[:,0],up[:,1]);h=r['height_m'];V=np.vstack((np.c_[lo,l0-.0012],np.c_[up,z1+h*(.46+.18*np.sin(A*2.+ph))],np.r_[P,heights(u,Z,P[0],P[1])[1]+h]))
    mintop=min(mintop,float((V[7:14,2]-z1).min()));maxbase=max(maxbase,float((V[:7,2]-l0).max()));out.extend(V)
   else:
    for j in range(r['blade_count']):
     a0=ph+j*2.399963229;d=np.array([math.cos(a0),math.sin(a0)]);side=np.array([-d[1],d[0]]);c=P+d*r['tuft_radius_m']*.43;wid=.0021+.0022*(.5+.5*math.sin(a0*1.3));h=r['height_m']*(.76+.24*math.sin(a0*2.1))*(.78+.22*float(np.clip(age/.35,0,1)));lean=r['lean_m'];xy0=c+side*wid;xy1=c-side*wid;z0=heights(u,Z,xy0[0],xy0[1])[1];z1=heights(u,Z,xy1[0],xy1[1])[1];zt=heights(u,Z,c[0],c[1])[1];out.extend((np.r_[xy0,z0-.0003],np.r_[xy1,z1-.0003],np.r_[c-side*wid*.48+d*lean*.34,zt+h*.65],np.r_[c+side*wid*.48+d*lean*.34,zt+h*.65],np.r_[c+d*lean,zt+h]))
  return np.asarray(out,np.float32),maxbase,mintop
 samples=[]
 for age,Z in zip(ages,J):
  V,b,t=geo(Z,age);need(len(V)==ptr and np.isfinite(V).all()and b<=0 and t>0,'actual source clods embedded and crown above true terrain');samples.append({'age':age,'actual_ground_detail_shape_sha256':digest(V),'actual_max_clod_base_above_lower_terrain_m':b,'actual_min_clod_crown_height_above_upper_terrain_m':t})
  print(age,len(V),flush=True)
 doc={'schema':'anuxeve.sweetgum.v39-actual-root-and-bole-contact-earth-crumbs-grass-source-plan','actual_root_source_sha256':V231,'actual_soil_source_sha256':a.soil_sha,'actual_source_crumbs':len(clods),'actual_source_grass_tufts':len(grass),'actual_population_rejected_by_swept_root_or_duplicate':reject,'actual_source_object_rows':objrows,'actual_faces':faces,'actual_material_indices':materials,'actual_artist_material_palette_srgb':[[75,53,36],[108,77,49],[130,97,63],[149,120,82],[117,105,91],[92,117,63],[119,132,73],[134,137,87],[147,139,91],[104,124,66]],'actual_artist_material_roughness':[.98,.96,.95,.93,.91,.78,.80,.81,.83,.77],'actual_reference_earth_contact_side_count':len(contacts),'actual_source_vertices':ptr,'actual_source_shape_key_rows':samples,'scope':'Real fine irregular near-root earth crumbles and grass tuft geometry on exact V232 physical actual soil both diagonals, actual complete swept root mesh conservative exclusion. Ancillary real native material and exact evaluated source/age independently pending.'};a.out.write_text(json.dumps(doc,sort_keys=True,separators=(',',':'))+'\n');q={'schema':'anuxeve.sweetgum.v39-actual-root-and-bole-contact-earth-crumbs-grass-source-proof','actual_plan_sha256':sha(a.out),'actual_crumbs':len(clods),'actual_grass_tufts':len(grass),'actual_source_vertices':ptr,'actual_source_faces':len(faces),'actual_swept_source_root_triangle_count':len(tri),'actual_swept_age_intervals':len(scopes),'actual_max_base_above_terrain_m':max(x['actual_max_clod_base_above_lower_terrain_m']for x in samples),'actual_min_crown_above_terrain_m':min(x['actual_min_clod_crown_height_above_upper_terrain_m']for x in samples),'scope':doc['scope']};a.proof.write_text(json.dumps(q,indent=2,sort_keys=True)+'\n');print(sha(a.out),sha(a.proof),len(clods),len(grass),flush=True)
if __name__=='__main__':main()
