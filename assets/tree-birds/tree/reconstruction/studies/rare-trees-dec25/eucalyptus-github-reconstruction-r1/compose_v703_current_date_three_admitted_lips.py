from pathlib import Path
p=Path(__file__).with_name('derive_v702_current_actual_midsurface_normal_transport.py')
s=p.read_text();s=s[:s.index('exec(compile')];exec(s.replace("Path(__file__).with_name('derive_v701_current_actual_isometric_row_strip.py')","Path("+repr(str(p.with_name('derive_v701_current_actual_isometric_row_strip.py')))+")"))
s=s.replace("return {'amplitude':amplitude,","return v,mov,{'amplitude':amplitude,");exec(s);v702=transform
t=p.with_name('derive_v701_current_actual_isometric_row_strip.py').read_text().split('rows=[]')[0];t=t.replace("return {'amplitude':amplitude,","return v,mov,{'amplitude':amplitude,");exec(t);v701=transform
spec={
1001875:(v702,.55,'7074632426794a873d80dbf575d71e76beb0ac3a4bd2ae0932a37e430592377f','current-date-host-adjacent-signed-nonincident-self'),
1002483:(v702,.70,'09e772932d8f26a619c3f1f407190682bcd2889c24f83048997a51a768cc4886','current-date-host-adjacent-signed-nonincident-self'),
1001761:(v702,.55,'02aa05eed70d393188dcf7a1b0098ab5d982a3f9728f7f47d961c563a97fffbd','current-date-host-adjacent-signed-nonincident-self'),
1004161:(v701,1.,'18d0494f7d9b113b60a89052c4666c08c9136ed242121958d655ec6d517a2dfb','local-orientation-edge-only'),
1000884:(v701,.85,'873c7a009b7db9609d2907cbfb47a93d57a53e2b2efaef72049c0ae86f1d356e','local-orientation-edge-only')}
rows=[];allbase=[];allnext=[];alladmitted=[]
for r in olds:
 x=refs[r['patch_id']];bb=basis(r,x);base=bb[3];candidate=base;admitted=base
 if r['patch_id'] in spec:
  fn,amp,want,status=spec[r['patch_id']];candidate,mov,proof=fn(r,x,bb,amp);assert proof['local_candidate_pass'] and proof['candidate_sha256']==want
  if status.startswith('current-date'):admitted=candidate
  rows.append({'patch_id':r['patch_id'],'amplitude':amp,'raw_candidate_sha256':want,'scope':status,'moved_vertex_count':int(np.count_nonzero(np.any(base!=candidate,axis=1))),'vertex_count':len(base)})
 allbase.extend(base);allnext.extend(candidate);alladmitted.extend(admitted)
def hasharr(x):return hashlib.sha256(np.asarray(x,'<f8').tobytes()).hexdigest()
base=np.asarray(allbase,'f8');cand=np.asarray(allnext,'f8');admit=np.asarray(alladmitted,'f8');delta=admit-base
print(json.dumps({'source_rows':len(olds),'full_vertices':len(base),'base_sha256':hasharr(base),'five_candidate_sha256':hasharr(cand),'three_admitted_sha256':hasharr(admit),'three_admitted_delta_sha256':hasharr(delta),'all_five_moved_vertices':int(np.count_nonzero(np.any(base!=cand,axis=1))),'three_moved_vertices':int(np.count_nonzero(np.any(base!=admit,axis=1))),'rows':rows,'day':203,'age':27.5,'frame':423,'native_executed':False,'continuous':False},sort_keys=True))
