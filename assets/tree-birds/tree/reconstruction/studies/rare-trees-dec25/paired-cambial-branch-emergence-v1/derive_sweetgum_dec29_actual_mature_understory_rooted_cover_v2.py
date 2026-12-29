"""Actual physically rooted open woodland understory on existing Sweetgum
terrain, not a flat backdrop. Source-owned new habitat (not original tree
leaf actors or measured real site). Exact previous terrain/grass/root unchanged.
Compact deterministic new blade records, real curved closed cross sections,
both canonical terrain diagonals checked for each after-root material point."""
import argparse,hashlib,json,math
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def need(x,m):
 if not x:raise RuntimeError(m)
def pin(p,h):need(sha(p)==h,'exact '+p.name);return json.loads(p.read_bytes())
def dig(x,t='<f4'):return hashlib.sha256(np.ascontiguousarray(x,dtype=t).tobytes()).hexdigest()
def grade(x,y,G,Z,d):
 i=np.clip(np.searchsorted(G,x)-1,0,len(G)-2);j=np.clip(np.searchsorted(G,y)-1,0,len(G)-2);u=(x-G[i])/(G[i+1]-G[i]);v=(y-G[j])/(G[j+1]-G[j]);a=Z[j,i];b=Z[j,i+1];c=Z[j+1,i];e=Z[j+1,i+1]
 if d==0:return np.where(u>=v,a+u*(b-a)+v*(e-b),a+v*(c-a)+u*(e-c))
 return np.where(u+v<=1,a+u*(b-a)+v*(c-a),e+(1-v)*(b-e)+(1-u)*(c-e))
def smooth(x):return np.clip(x,0,1)**2*(3-2*np.clip(x,0,1))
def mesh(q,G,Z):
 x,y,heading,h,reach,width,twist,lean=q;d=np.array([math.cos(heading),math.sin(heading)]);u=np.array([-d[1],d[0]]);z0=min(float(grade(x,y,G,Z,k))for k in (0,1))-.0015;rows=[]
 # Root starts below each actual ground diagonal; the living blade then
 # becomes an arch with narrow taper, gradually turning in the prevailing
 # direction. Cross-section is a thin ellipse, not two disconnected cards.
 for t in (0.,.10,.23,.40,.58,.75,.90):
  center=np.array([x,y])+d*reach*t*t+u*lean*math.sin(math.pi*t)*t
  z=z0+h*(math.sin(t*math.pi*.72)/math.sin(math.pi*.72))*(.83+.17*(1-t))
  width0=width*(.52+.48*math.sin(math.pi*t))*(1-t)**.55;thick=max(.00012,width0*.14)
  theta=heading+twist*t;u0=np.array([-math.sin(theta),math.cos(theta)])
  # six physical ring vertices, thin thickness kept distinct from width.
  P=np.array([[center[0]+u0[0]*width0*math.cos(a),center[1]+u0[1]*width0*math.cos(a),z+thick*math.sin(a)]for a in np.arange(6)*math.tau/6.])
  if t>0:
   gg=np.maximum(grade(P[:,0],P[:,1],G,Z,0),grade(P[:,0],P[:,1],G,Z,1));P[:,2]+=max(0.,float(np.max(gg+.001-P[:,2])))
  rows.append(P)
 tip=np.array([x,y])+d*reach;zz=z0+h*.83;zz=max(zz,float(max(grade(tip[0],tip[1],G,Z,0),grade(tip[0],tip[1],G,Z,1)))+.001)
 P=np.vstack([*rows,[tip[0],tip[1],zz]]);F=[list(range(5,-1,-1))]
 for j in range(len(rows)-1):
  for k in range(6):F.append([j*6+k,j*6+(k+1)%6,(j+1)*6+(k+1)%6,(j+1)*6+k])
 for k in range(6):F.append([(len(rows)-1)*6+k,(len(rows)-1)*6+(k+1)%6,len(P)-1])
 return P,F
def main():
 p=argparse.ArgumentParser();p.add_argument('--workspace',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();W=a.workspace;need(not a.out.exists(),'new ground habitat source')
 yard=pin(D/'Sweetgum-Dec29-Actual-Mature-Full-Rooted-Yard-V2-Source.json','d6ee4c83489bfa0b515077a54faf506170c24b53e2f7a3b1b56ab52284769f9f');actors=pin(D/'Sweetgum-Dec29-Actual-Mature-Irregular-Arch-Actors-Hull-Source.json','08cec48375a17c514904de78ee302f023b70597303b01f0b35bf72448c890de2');G=np.asarray(yard['true_source_ground_grid_axes_m'])
 R=W/'sweetgum-dec29-actual-mature-full-rooted-yard-v2';p0=R/'FullOriginalTerrainVertices.f32le';need(sha(p0)==yard['members'][p0.name]['sha256'],'actual previous native terrain');Q=np.fromfile(p0,'<f4').reshape(-1,3);N=len(G);need(len(Q)==N*N,'actual terrain rectangular stations');Z=Q[:,2].reshape(N,N).astype(float)
 src=W/'Sweetgum-Dec29-Actual-Mature-Irregular-Primary-Arch-Float-Material-Repair.f32le';need(sha(src)==actors['actual_repaired_wood_source_sha256'],'actual current whole tree rooted source');V=np.fromfile(src,'<f4').reshape(-1,3);root=V[V[:,2]<.55];lo=root[:,:2].min(0);hi=root[:,:2].max(0)
 rng=np.random.default_rng(29090117);tufts=[];rows=[];rejects=0;rootgap=100000.;chash=hashlib.sha256();root_clear=[]
 # Patchy real woodland graminoid understory in the open bank. Keep low
 # bole/root envelope, previous grass geometry, and all terrain exact.
 # Sparse gray gaps become clustered blade surfaces, no painted carpet.
 for j in range(2400):
  rr=math.sqrt(rng.uniform(1.9**2,34.**2));a0=rng.uniform(0,math.tau);x=rr*math.cos(a0);y=rr*math.sin(a0);patch=.46+.24*math.sin(.59*x+.31*y)+.18*math.cos(.43*y-.28*x)
  if rng.random()>np.clip(patch,.06,.91):continue
  # Keep actual original root rectangle plus clearance to mature bark,
  # and leave open worn paths as clustered gaps in new cover.
  margin=float(np.linalg.norm(np.maximum(0,np.maximum(lo-[x,y],[x,y]-hi))))
  if margin<.60:rejects+=1;continue
  if any((x-q[1])**2+(y-q[2])**2<.33**2 for q in tufts[-220:]):continue
  cover=smooth((rr-3.)/8.);height=rng.uniform(.12,.29)*(.85+.22*cover);nt=int(rng.integers(5,9));tid=len(tufts);tufts.append([tid,x,y,float(height),nt]);rootgap=min(rootgap,margin)
  for k in range(nt):
   angle=rng.uniform(0,math.tau);offset=rng.uniform(.005,.042);xx=x+offset*math.cos(angle);yy=y+offset*math.sin(angle);size=height*rng.uniform(.65,1.25);reach=size*rng.uniform(.31,.87);width=rng.uniform(.0025,.0060);twist=rng.uniform(-.36,.36);lean=rng.uniform(-.025,.025);q=[xx,yy,angle,float(size),float(reach),float(width),float(twist),float(lean)]
   P,F=mesh(q,G,Z);need(len(P)==43 and len(F)==43,'actual closed living blade');P=P.astype('<f4');clear0=P[:,2]-grade(P[:,0],P[:,1],G,Z,0);clear1=P[:,2]-grade(P[:,0],P[:,1],G,Z,1);need(max(clear0[:6].max(),clear1[:6].max())<0,'root under both terrain surfaces');need(min(clear0[6:].min(),clear1[6:].min())>.00099,'whole above-root physical blade clear both terrain surfaces')
   area=[];edges={}
   for face in F:
    for u,v in zip(face,face[1:]+face[:1]):edges[tuple(sorted((u,v)))]=edges.get(tuple(sorted((u,v))),0)+1
    for i in range(1,len(face)-1):area.append(float(np.linalg.norm(np.cross(P[face[i]]-P[face[0]],P[face[i+1]]-P[face[0]]))))
   need(len(P)-len(edges)+len(F)==2 and set(edges.values())=={2}and min(area)>1e-10,'actual closed blade topology and positive face area')
   gap=float(np.linalg.norm(np.maximum(0,np.maximum(lo-P[:,:2],P[:,:2]-hi)),axis=1).min());need(gap>.33,'actual full blade projected root envelope clearance');root_clear.append(gap)
   norm=float(min(clear0[6:].min(),clear1[6:].min()));chash.update(P.tobytes());rows.append({'tuft':tid,'blade':k,'parameters':q,'material':int(rng.integers(0,5)),'actual_min_terrain_clearance_m':norm,'actual_min_root_envelope_clearance_m':gap})
 # Restrained tissue palette: shaded deep/yellow greens and dry older
 # individual blade tips (visual design values, not measured reflectance).
 palette=[{'lower_linear':[.035,.057,.014],'upper_linear':[.085,.132,.035],'tip_linear':[.13,.16,.053]},{'lower_linear':[.043,.070,.021],'upper_linear':[.115,.18,.051],'tip_linear':[.16,.20,.075]},{'lower_linear':[.032,.05,.016],'upper_linear':[.076,.12,.038],'tip_linear':[.11,.15,.054]},{'lower_linear':[.060,.079,.020],'upper_linear':[.15,.21,.049],'tip_linear':[.25,.24,.077]},{'lower_linear':[.071,.081,.031],'upper_linear':[.18,.21,.078],'tip_linear':[.25,.23,.082]}]
 out={'schema':'anuxeve.sweetgum.dec29.actual.mature.rooted.understory.cover','actual_existing_terrain_sha256':sha(p0),'actual_tree_wood_sha256':sha(src),'actual_original_grass_count_preserved':yard['actual_retained_all_original_yard_blades'],'actual_new_rooted_tufts':len(tufts),'actual_new_closed_blades':len(rows),'actual_root_envelope_rejects':rejects,'actual_new_blade_world_sha256':chash.hexdigest(),'actual_min_new_full_root_clearance_m':min(root_clear),'actual_min_new_above_root_terrain_clearance_m':min(q['actual_min_terrain_clearance_m']for q in rows),'actual_blade_parameter_rows':rows,'actual_tuft_source_rows':tufts,'new_source_visual_material_palette':palette,'scope':'New physical low woodland-like graminoid understorey design, not measured site or original leaf actors. Existing terrain and all original grass kept exactly. Every new closed six-sided living blade root below both actual terrain triangles; all nonroot points clear both diagonals and actual projected low wood envelope. Full peer contacts, dynamic growth/wind and optical acceptance held. Native source author only after root coordinates.'}
 a.out.open('x').write(json.dumps(out,sort_keys=True,indent=2)+'\n');print(sha(a.out),len(tufts),len(rows),out['actual_min_new_full_root_clearance_m'])
if __name__=='__main__':main()
