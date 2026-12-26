"""Read exact original saved-native petals and fold attribute, not a geometry reconstruction.
Pure independent SDNA reader using pinned original V265 reader ABI."""
import sys,os,resource,ast,types,math,json,hashlib,struct,collections
from pathlib import Path
D=Path(__file__).resolve().parent;R=D.parent
sys.path.insert(0,str(R/'floral-v264-rhodo-composable-young-proportion-source'))
from audit_actual_legacy_action_roster import CambialKeys,dna,need,sha,pointer,integer,name,PY
from petal_tissue_fields import actual_fields,fhash,REFERENCES,layouts
def hb(b):return hashlib.sha256(b).hexdigest()
def raw_mesh_data(path,wanted):
 q=CambialKeys.__new__(CambialKeys);q.path=path;raw,sdna=dna(q);meshes={};ma={}
 def collect(c,n,p,t,k,b):
  if t==327:need(n==392 and k==1,'actual native Material layout differs');ma[p]=name(b,40,66)[2:]
  else:
   need(t==328 and n==1712 and k==1,'actual native Mesh layout differs');s=name(b,40,66)[2:]
   if s in wanted:need(s not in meshes,'actual native donor mesh name from exact source duplicate');meshes[s]=b
 q.walk(lambda c,n,p,t,k:t in (327,328),collect);need(set(meshes)==set(wanted),'actual original native donor name source not complete')
 layers={};ptrs=set()
 for nm,b in meshes.items():
  for off in (264,760,1008):p=pointer(b,off);need(p and p not in layers,'actual native old CustomData pointers reused unexpectedly');layers[p]=(nm,off,integer(b,off+220))
  ptrs.update((pointer(b,232),pointer(b,256)))
 ld={}
 q.walk(lambda c,n,p,t,k:p in layers,lambda c,n,p,t,k,b:ld.update({p:b}));need(set(ld)==set(layers),'actual native old original source layer pointers missing');mp=collections.defaultdict(dict)
 for p,b in ld.items():
  nm,o,n=layers[p];need(len(b)==120*n,'actual native old layer array layout differs');ls={name(b,i*120+32,68):(integer(b,i*120),pointer(b,i*120+104))for i in range(n)};expected={264:{'position':48,'closed_bud_position':48},760:{'material_index':11,'sharp_face':50},1008:{'.corner_vert':11}}[o]
  for k,t in expected.items():need(k in ls and ls[k][0]==t and ls[k][1],'actual old original donor attribute identity differs '+k);mp[nm][k]=ls[k][1];ptrs.add(ls[k][1])
 buf={}
 q.walk(lambda c,n,p,t,k:p in ptrs,lambda c,n,p,t,k,b:buf.update({p:b}));need(set(buf)==ptrs,'actual original native donor geometry and material data source pointers differ')
 result={}
 for nm,b in meshes.items():
  l=mp[nm];nv,ne,nf,nc=struct.unpack_from('<4i',b,240);pos=buf[l['position']];fold=buf[l['closed_bud_position']];offs=buf[pointer(b,256)];corn=buf[l['.corner_vert']];mi=buf[l['material_index']];rawsharp=buf[l['sharp_face']];need(len(rawsharp)in(nf,(nf+3)&~3),'actual native sharp-face typed bool block extent differs '+nm);sharp=rawsharp[:nf];nslots=struct.unpack_from('<h',b,1370)[0];mat=buf[pointer(b,232)];need(len(pos)==len(fold)==nv*12 and len(offs)==(nf+1)*4 and len(corn)==nc*4 and len(mi)==nf*4 and len(sharp)==nf and len(mat)==8*nslots and all(v==0 for v in sharp),('actual original native old donor raw position, topology, smoothing/material index size differs',nm,(nv,nf,nc,nslots),(len(pos),len(offs),len(corn),len(mi),len(rawsharp),len(mat),sum(sharp))));off=struct.unpack('<'+'i'*(nf+1),offs);corner=struct.unpack('<'+'i'*nc,corn);midx=list(struct.unpack('<'+'i'*nf,mi));matptr=struct.unpack('<'+'Q'*nslots,mat);need(off[0]==0 and off[-1]==nc and max(corner)<nv and all(0<=q<nslots for q in midx)and all(x in ma for x in matptr),'actual original raw native donor topology/material identities invalid');slots=[ma[x]for x in matptr];rawpin=dict(actual_native_raw_position_sha256=hb(pos),actual_native_raw_closed_bud_position_sha256=hb(fold),actual_native_raw_polygon_offsets_sha256=hb(offs),actual_native_raw_corner_vertex_sha256=hb(corn),actual_native_raw_material_index_sha256=hb(mi),actual_native_raw_sharp_face_sha256=hb(sharp),source_actual_native_sharp_face_block_padding_bytes=len(rawsharp)-nf,actual_native_mesh_material_slots=slots,actual_native_vertex_count=nv,actual_native_face_count=nf,actual_native_corner_count=nc)
  result[nm]=(rawpin,list(struct.iter_unpack('<3f',pos)),list(struct.iter_unpack('<3f',fold)),[tuple(corner[a:b])for a,b in zip(off,off[1:])],midx)
 return result,sdna,raw
STOCK={
'camellia-japonica':('native-v248-living-shade-understory-clean','Camellia-Japonica-Winter-Rose-v2.4.8-Living-Shade-Understory.blend','41e311496bd821c4c3242a96f7fdef67cf10d58d40f708b47c80360544dc0128'),
'rhododendron-arboreum':('native-v24731-living-cambium-owner-clean','Rhododendron-Arboreum-Crimson-Corymb-v2.4.7.3.1-Living-Cambium-Owner-Continuity.blend','8915716d147a68f3860437f54f823e1d7f5904ecb45470811eb5743293695f4d')}
def source_layout(slug,M):
 J=R/'floral-v24-juvenile-persistence';P=J/'source_only_juvenile_audit.py';need(sha(P)=='661201c7bbeb9ee6983f676d0cedc782ff6f9f408c434883d0277eda956b2c60','exact original pure layout Vec differs')
 a=ast.parse(P.read_text());cl=next(x for x in a.body if isinstance(x,ast.ClassDef)and x.name=='Vec');mod=ast.Module(body=[cl],type_ignores=[]);ast.fix_missing_locations(mod);ctx={'math':math};exec(compile(mod,str(P),'exec'),ctx);m=types.ModuleType('mathutils');m.Vector=ctx['Vec'];sys.modules['mathutils']=m
 for p in (R/'floral-pair-engine-v2.3-root-ribs',J):sys.path.insert(0,str(p))
 from plant_graph import graph
 from organs_traced import rho_truss,cam_flower
 cfg,_,_=graph(slug);return lambda i:rho_truss(cfg,i,M) if slug.startswith('rho')else cam_flower(cfg,i,M)
def main():
 need(len(sys.argv)==2 and sys.argv[1]in STOCK and len(os.sched_getaffinity(0))==1 and sha(Path(sys.executable))==PY and 'bpy'not in sys.modules,'exact single species isolated pure source required')
 slug=sys.argv[1];sub,bn,pin=STOCK[slug];p=R/slug/sub/bn;need(sha(p)==pin,'exact actual original native master differs');resource.setrlimit(resource.RLIMIT_AS,(768*1024**2,768*1024**2));resource.setrlimit(resource.RLIMIT_CPU,(145,145));resource.setrlimit(resource.RLIMIT_CORE,(0,0));resource.setrlimit(resource.RLIMIT_FSIZE,(16*1024**2,16*1024**2))
 names=[slug+' | flower anatomy '+str(i)for i in range(8)];raw,dna_sha,decoded=raw_mesh_data(p,names);M={m:i for i,m in enumerate(raw[names[0]][0]['actual_native_mesh_material_slots'])};source=source_layout(slug,M);rows=[]
 for i,n in enumerate(names):
  ident,pos,fold,faces,mi=raw[n];g=source(i);need(faces==g.f and mi==g.mi and len(pos)==len(g.v)and ident['actual_native_mesh_material_slots']==list(M),'actual native finite shell topology/source material mismatch');old_delta=max(math.dist(a,b)for a,b in zip(pos,g.v));fold_delta=max(math.dist(q,g.folded_v.get(k,g.v[k]))for k,q in enumerate(fold));need(max(old_delta,fold_delta)<3e-7,'actual original source shape differs beyond diagnostic numerical rounding')
  fields,rec=actual_fields(slug,i,pos,fold,faces,mi,M);rows.append(dict(actual_native_mesh_name=n,original_variant=i,actual_original_raw_geometry=ident,actual_metric_tissue_fields_sha256=fhash(fields),actual_native_finite_shell_receipt=rec,diagnostic_original_pure_open_coordinate_delta_m=old_delta,diagnostic_original_pure_folded_coordinate_delta_m=fold_delta));print(slug,i,rec['actual_original_corolla_vertex_count'],rec['actual_original_corolla_material_face_counts'],flush=True)
 out=D/f'v266-actual-native-{slug}-petal-tissue-source-proof.json';need(not out.exists()and sha(p)==pin,'fresh immutable readable source output only')
 m=dict(scope='Exact actual saved-original petal finite tissue coordinates, genuine original open and closed corolla, all noncorolla vertices unmodified. Original raw native geometry/material/smooth/closed attribute byte identities retained. New derived editable shader fields only; no native changes or final art claim.',species=slug,actual_original_native_master_sha256=pin,actual_original_native_raw_sdna_sha256=dna_sha,actual_original_native_decoded_bytes=decoded,actual_original_eight_blossom_donors=len(rows),actual_original_finite_corolla_shell_count=sum(len(v['actual_native_finite_shell_receipt']['real_native_shells'])for v in rows),actual_original_corolla_points=sum(v['actual_native_finite_shell_receipt']['actual_original_corolla_vertex_count']for v in rows),actual_original_whole_face_coarse_fleck_polygons=sum(v['actual_native_finite_shell_receipt']['actual_original_corolla_material_face_counts'].get('rho_fleck',0)for v in rows),actual_primary_species_reference=REFERENCES[slug],actual_native_original_exact_raw_geometry_and_fold_source=True,actual_old_geometry_material_actor_and_clock_unchanged=True,actual_raw_named_flower_donor_and_field_ledger=rows,local_only=True,remote_readback_verified=False)
 out.write_text(json.dumps(m,indent=2,sort_keys=True)+'\n');print('SEALED '+str(out.name)+' '+sha(out)+' '+str(out.stat().st_size),flush=True)
if __name__=='__main__':main()
