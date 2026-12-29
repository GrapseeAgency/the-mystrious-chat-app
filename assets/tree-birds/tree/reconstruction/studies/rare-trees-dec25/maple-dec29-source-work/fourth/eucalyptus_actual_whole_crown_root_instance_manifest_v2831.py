"""Actual V7311 source-method root seats for all literal original linked sites,
V743 tropical evergreen state and V742 real new leaf bodies. Source native-ready
instance inputs: exact actual host thin/full longitudinal edge, original
station clocks and native track direction. Rest source envelope only; actual
native wind/roll/cross-instance collision and old prototype held."""
import argparse,base64,hashlib,json,math,sys,zlib
from pathlib import Path
import numpy as np
def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return(json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def unit(v):return v/np.linalg.norm(v)
def section(b,t):
 p=np.asarray(b.at(t),'f8');u=unit(np.asarray(b.at(min(1,t+.017)))-np.asarray(b.at(max(0,t-.017))));v=unit(np.cross(u,[0,0,1]if abs(u[2])<.89 else[0,1,0]));return p,u,v,unit(np.cross(u,v))
def tubular(b):
 S=14 if b.role=='leader'else(4 if 'shoot'in b.role else 8);N=11 if b.role=='leader'else 6;V=[];T=[]
 for j in range(N):
  t=j/(N-1);p,u,v,w=section(b,t);rad=(1-t)*b.r0+t*b.r1
  if j==0:p=p-u*(min(rad,.045)*.16)
  if j==N-1:p=p+u*(min(rad,.045)*.16)
  for i in range(S):
   a=i*math.tau/S+.074*math.sin(t*4+b.id*.07);d=(v*math.cos(a)+w*math.sin(a))*rad*(1+.068*math.sin(3*a+b.id*.19)+.025*math.cos(5*a-2*t));V.append(p+d);T.append(p+d*.018)
 return np.asarray(T,'f8').reshape(N,S,3),np.asarray(V,'f8').reshape(N,S,3)
def main(src,cache,clock,season,leafsource,renew,out):
 p=clock.read_bytes();assert H(p)=='847676ab53b28d229cd8529c190960624c1e6e0eaf1452799ede84ae11322d09';C=json.loads(p);pins=C['source_pins'];assert all(H((src/k).read_bytes())==v for k,v in pins.items());sys.path.insert(0,str(src));from architecture import build
 P=build('eucalyptus');assert len(P.axes)==1336;assert hashlib.sha256(json.dumps(P.ledger(),sort_keys=True,separators=(',',':')).encode()).hexdigest()=='8093f2a2cb65aa96b3cd549bb6ef9c8687d618c7ddddc95d57a0491a4162f479'
 receipt=(cache.parent/'fresh-source-reconstruction-complete.json').read_bytes();assert H(receipt)=='e292b0b9c12c1678d3f4d9f6c5b4f3c975b776b9006acf9fbb53c07394ce16c7';rows={q['stage']+'/'+q['filename']:q for q in json.loads(receipt)['actual_outputs_exact']};b=(cache/'cache/source-expectations.json').read_bytes();assert H(b)==rows['cache/source-expectations.json']['sha256'];E=json.loads(b);assert hashlib.sha256(json.dumps(E['source_ledger'],sort_keys=True,separators=(',',':')).encode()).hexdigest()=='8093f2a2cb65aa96b3cd549bb6ef9c8687d618c7ddddc95d57a0491a4162f479';branches=E['branches'];assert len(branches)==122
 L=leafsource.read_bytes();assert H(L)=='2f4e7bf2ec25d2a9e7d9915f76def603c9cbd71ccbbe30cb950d2d9c5fa0cd94';D=json.loads(L);R=renew.read_bytes();assert H(R)=='133969f467c6534bad62e3e9d1237c28662235a0d2914fb20a177603811cc67e';G=json.loads(R);B=season.read_bytes();seasonal=json.loads(B);proof=json.loads((season.parent/'eucalyptus-actual-evergreen-local-season-payload-v743-proof.json').read_bytes());assert H(B)==proof['actual_source_payload_sha256'];S={(r['host'],r['index']):r for r in seasonal if r['actual_original_age']==27.5 and r['local_weather_day']==203};assert len(S)==2055
 leafspan=[];leafroot=[]
 for v in (0,1):
  leafspan.append(np.asarray([np.max(np.linalg.norm(np.asarray(r['vertices'],'f8'),axis=1))for r in D['templates'][v]]));leafroot.append(np.asarray([r['actual_petiole_root_center']for r in D['templates'][v]],'f8'));assert len(leafspan[-1])==1100
 rec=[];sel=[];bounds=[];counts=np.zeros(3,'i8');hostdata={};max_rooterr=0
 for row in C['sites']:
  host=row['host'];idx=row['index'];b=P.axes[host];site=row['original'];t=site['t'];phi=site['phi'];b0,u,v,w=section(b,t)
  if host not in hostdata:
   if str(host) in branches:
    q=branches[str(host)];N=q['rings'];ns=q['sides'];T=np.asarray(q['thin'],'f8').reshape(N,ns,3);V=np.asarray(q['full'],'f8').reshape(N,ns,3)
   else:T,V=tubular(b)
   hostdata[host]=T,V
  T,V=hostdata[host];N,ns,_=T.shape;side=unit(v*math.cos(phi)+w*math.sin(phi));z=t*(N-1);j=min(N-2,int(z));f=z-j;assert j>=1;cv=V.mean(1);cen=cv[j]*(1-f)+cv[j+1]*f;rr=V[j]*(1-f)+V[j+1]*f-cen;k=max(range(ns),key=lambda k:float(unit(rr[k])@side));thin=T[j,k]*(1-f)+T[j+1,k]*f;full=V[j,k]*(1-f)+V[j+1,k]*f;rad=unit(rr[k]);rad=unit(rad-u*(rad@u));direction=unit(u*site['turn']+rad*.82);g=.26+.74*np.clip((27.5-b.birth)/8,0,1);root=thin+(full-thin)*g;T0=T+(V-T)*g;seat=T0[j,k]*(1-f)+T0[j+1,k]*f;err=float(np.linalg.norm(root-seat));assert err<1e-12;max_rooterr=max(max_rooterr,err);xyz=np.asarray(P.xyz(host),'f8');world=xyz+root;var=row['variant'];assert var==host%2
  rec.append([host,idx,var,j,k,f,*thin,*full,*direction,b.birth,site['scale'],site['birth'],site['retire'],site['tone'],*xyz])
  if (host,idx) not in S:continue
  r=S[host,idx];bits=np.unpackbits(np.frombuffer(bytes.fromhex(r['new_leaf_active_bits']),'u1'),bitorder='little')[:1100].astype(bool);old=np.unpackbits(np.frombuffer(bytes.fromhex(r['old_leaf_active_bits']),'u1'),bitorder='little')[:90].astype(bool);assert len(bits)==1100 and len(old)==90;counts+=int(old.sum()),int(bits.sum()),len(r['new_partial_leaf_opening']);maxspan=float(np.max(leafspan[var][bits]))*site['scale']if bits.any()else 0.;bounds.append([world-maxspan,world+maxspan]);sel.append([host,idx,var,*world,*direction,site['scale'],int(old.sum()),int(bits.sum()),r['older_full_terminal_generations'],r['current_terminal_generation'],r['current_terminal_extension_fraction'],maxspan])
 assert len(rec)==2137 and len(hostdata)==940 and len(sel)==2055;assert counts.tolist()==[21000,189323,4994];A=np.asarray(rec,'<f8');B=np.asarray(sel,'<f8');box=np.asarray(bounds,'f8');out.mkdir(exist_ok=False)
 def enc(x):return base64.b64encode(zlib.compress(x.tobytes(),9)).decode('ascii')
 q=dict(scope='All literal E5/V7311-method true host longitudinal edge source rest root positions/directions using exact recovered source branches and fallback physical tube; V743 current mature tropical evergreen state with V742 actual leaf donor counts. Compact native-ready source instance fields; native actual roll/world wind/contact/optics held.',actual_original_ledger_sha256='8093f2a2cb65aa96b3cd549bb6ef9c8687d618c7ddddc95d57a0491a4162f479',actual_prior_clock_source_sha256=H(p),actual_prior_V743_source_sha256=H(season.read_bytes()),actual_prior_V742_leaf_source_sha256=H(L),actual_original_host_count=len(hostdata),actual_linked_sites=len(rec),actual_root_tuple_schema=['host','station','variant','host_ring','sector','axial_fraction','thin_x','thin_y','thin_z','full_x','full_y','full_z','dir_x','dir_y','dir_z','host_birth','scale','birth','retire','tone','rest_axis_x','rest_axis_y','rest_axis_z'],actual_root_f64_sha256=H(A.tobytes()),actual_root_f64_zlib_base64=enc(A),actual_current_date_schema=['host','station','variant','rest_world_root_x','rest_world_root_y','rest_world_root_z','dir_x','dir_y','dir_z','scale','old_active_count','new_active_count','older_full_generations','current_generation','current_fraction','actual_new_leaf_max_rest_radius_m'],actual_current_date_rows=len(sel),actual_current_date_f64_sha256=H(B.tobytes()),actual_current_date_f64_zlib_base64=enc(B),actual_native_rotation='Vector(dir).to_track_quat("Z","Y") (native actual Euler/roll not run)',actual_rest_root_formula='thin+(full-thin)*(.26+.74*clip((Age-host_birth)/8))',actual_active_local_leaf_counts=counts.tolist(),actual_rest_new_leaf_rotation_independent_conservative_bounds=[box[:,0].min(0).tolist(),box[:,1].max(0).tolist()],actual_root_longitudinal_edge_error_max_m=max_rooterr,prior_V733_hold_preserved=True)
 b=raw(q);(out/'eucalyptus-v2831-whole-crown-root-instance-source.json').write_bytes(b);proof=dict(scope=q['scope'],actual_source_sha256=H(b),actual_source_bytes=len(b),actual_linked_sites=len(rec),actual_original_host_count=len(hostdata),actual_mature_active_sites=len(sel),actual_current_counts=counts.tolist(),actual_root_error_m=max_rooterr,actual_root_all_source_sha256=H(A.tobytes()),actual_active_world_instance_sha256=H(B.tobytes()),actual_rest_new_leaf_conservative_bounds=q['actual_rest_new_leaf_rotation_independent_conservative_bounds'],prior_V733_hold_preserved=True);(out/'eucalyptus-v2831-whole-crown-root-instance-proof.json').write_bytes(raw(proof));print(json.dumps(proof,indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser();[p.add_argument(x,type=Path)for x in ('src','cache','clock','season','leafsource','renew','out')];a=p.parse_args();main(a.src,a.cache,a.clock,a.season,a.leafsource,a.renew,a.out)
