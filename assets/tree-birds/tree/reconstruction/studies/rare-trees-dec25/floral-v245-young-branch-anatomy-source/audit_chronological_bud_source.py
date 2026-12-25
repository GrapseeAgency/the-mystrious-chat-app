"""Pure actual-source-bound chronological bud correction proof."""
import hashlib,json,sys,bisect,collections
from pathlib import Path
R=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(R/'floral-pair-engine-v2.3-root-ribs'))
from plant_graph import graph,reach_frame
from animation_plan import flower_rows,flower_schedule,scale_rows
from chronological_flower_bud_source import corrected_flower_rows
from graph_text_codec import encode_graph
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
H={'camellia-japonica':'d766dabef9e8b4c14e3895c58c64d9acec03bbad85ec55b0158463015f076fe1','rhododendron-arboreum':'e144b2393243b2eeb969f1c085da29b211709bff2c6aea33d3489af148ce88d5'}
def series(rows):
 r=scale_rows(rows);ff=[f for f,v in r];out=[]
 for f in range(1,721):
  k=bisect.bisect_right(ff,f)-1
  if k<0:out.append(r[0][1])
  elif k>=len(r)-1:out.append(r[-1][1])
  else:
   a,b=r[k];c,d=r[k+1];out.append(b+(d-b)*(f-a)/(c-a))
 return out
def scan(slug):
 rho=slug.startswith('rho');p=R/slug/'native-v2441-limit-surface-clean-reopen/native-reopen-receipt.json';assert sha(p)==H[slug];stock=json.loads(p.read_text())
 cfg,axes,sites=graph(slug);s,proof=encode_graph(cfg,axes,sites);assert proof==stock['complete_stored_graph_proof']
 rows=[];old_count=collections.Counter();new_count=collections.Counter();wc=0
 for i,q in enumerate(sites):
  if not q['flower']:continue
  a=axes[q['axis']];reached=reach_frame(a,q['station']);assert q['birth']>=reached
  old,cor,fruit,end=flower_rows(q,rho);new,cor2,fruit2,end2=corrected_flower_rows(q,rho)
  assert cor==cor2 and fruit==fruit2 and end==end2 and old[2:]==new[2:]
  x,y=series(old),series(new);start,peak,end,return_start,return_peak,sh=flower_schedule(q,rho)
  # No authored visible tissue can be in space on a branch which hasn't
  # arrived. All second season and late end-of-first-season states exact.
  assert max(y[:q['birth']])<=.0000100000001
  assert x[end+6:]==y[end+6:]
  wc+=720-end-6
  for f in (140,180,205,258,300,335,365,390,407,533,648,720):
   v,w=x[f-1],y[f-1]
   for thresh,key in ((.05,'visible'),(.45,'substantial'),(.99,'full')):
    old_count[(f,key)]+=v>thresh;new_count[(f,key)]+=w>thresh
  pre=[f for f in range(1,q['birth']+1)if x[f-1]>.05]
  if pre or x!=y:
   rows.append(dict(site=i,source_axis=q['axis'],actual_source_terminal_reach_frame=reached,actual_source_site_birth_frame=q['birth'],source_site_m=q['point'],old_held_zero_frame=old[1][0],new_physically_valid_zero_frame=new[1][0],unchanged_first_swell_frame=new[2][0],unchanged_first_open_frame=start,old_premature_visible_frames=len(pre),old_premature_first_last=(pre[0],pre[-1])if pre else None,old_f180_scale=x[179],new_f180_scale=y[179],new_premature_frames=0,old_invalid_late_zero_anchor=old[1][0]>=old[2][0],second_season_exact=True))
 d=[q for q in rows if q['old_f180_scale']>.05 and q['actual_source_site_birth_frame']>180]
 assert len(d)==(8 if rho else 36) and all(q['new_f180_scale']<=.00001 for q in d)
 counts={str(f):{k:dict(old=old_count[f,k],corrected=new_count[f,k])for k in ('visible','substantial','full')}for f in (140,180,205,258,300,335,365,390,407,533,648,720)}
 return dict(species=slug,actual_v2441_stock_sha256=H[slug],exact_actual_complete_graph_source=True,original_flower_sites=sum(q['flower']for q in sites),original_corolla_fruit_schedule_exact=True,original_first_swell_and_all_later_raw_bud_anchors_exact=True,actual_native_second_season_original_source_all_integer_samples_exact=wc,old_premature_visible_sites=sum(q['old_premature_visible_frames']>0 for q in rows),old_invalid_reordered_zero_anchor_sites=sum(q['old_invalid_late_zero_anchor']for q in rows),new_premature_unseated_visible_sites=0,actual_f180_old_wrong_future_bud_count=len(d),new_f180_wrong_future_bud_count=0,old_actual_f180_wrong_future_maximum_source_seat_z_m=max(q['source_site_m'][2]for q in d),current_and_corrected_source_bud_stage_census=counts,actual_corrected_per_site_source=rows)
if __name__=='__main__':
 p=Path(__file__).with_name('corrected-flower-bud-source-proof.json');assert not p.exists()and 'bpy'not in sys.modules
 doc=dict(scope='Exact source chronology proof against actual independently reopened stock graph. No bpy/native execution; candidate source only. Corrects previously actual floating premature buds, all original corolla, fruit and second-season timing held.',species=[scan(s)for s in H])
 p.write_text(json.dumps(doc,indent=2)+'\n');print(p.name,p.stat().st_size,sha(p))
