"""Verify mixed original-six-frame and new three-frame evidence, not assemble.
The failed logical chunk37 is excluded from both sources and is a deliberate
hard gap. The unchanged original assembler cannot accept half receipts; a future
separate review must resolve the gap before full-film assembly.
"""
import argparse,hashlib,json,sys
from pathlib import Path
BASE=Path(__file__).resolve().parent
if hashlib.sha256((BASE/'camellia_film_split_receipts.py').read_bytes()).hexdigest()!='121cb851db1fa6c5a9e91ef1f32cc7008a7f52bfb3ab7796ea4c03509ceeb5f0':raise RuntimeError('split verifier changed')
sys.path.insert(0,str(BASE));import camellia_film_split_receipts as S
C=S.C
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--legacy-safe-chunks',required=True);p.add_argument('--split-safe-halves');p.add_argument('--output');a=p.parse_args()
old=Path(a.legacy_safe_chunks);C.need(old.is_dir() and not old.is_symlink() and {q.name for q in old.iterdir()}=={'chunk-%02d'%c for c in range(37)},'all previously sealed legacy chunks00–36 required; nothing else permitted')
frames={};units=[];complete=list(range(37))
def add(d,c,h=None):
 f,r=S.verify_safe_unit(d,c,h);C.need(not set(f).intersection(frames),'duplicate exact source frame');frames.update(f);units.append(r);return r
for c in range(37):add(old/('chunk-%02d'%c),c)
if a.split_safe_halves:
 new=Path(a.split_safe_halves);C.need(new.is_dir() and not new.is_symlink() and new.resolve()!=old.resolve() and new.resolve() not in old.resolve().parents and old.resolve() not in new.resolve().parents,'separate exact safe halves directory')
 names={q.name for q in new.iterdir()};allowed={S.half_name(c,h) for c in range(38,60) for h in range(2)};C.need(names<=allowed,'unattempted safe half inventory invalid')
 for c in range(38,60):
  n0,n1=(S.half_name(c,h) for h in range(2));C.need(n1 not in names or n0 in names,'second half without first successful half')
  if n0 in names:r0=add(new/n0,c,0)
  if n1 in names:
   r1=add(new/n1,c,1);C.need(r0['native_bytes']+r1['native_bytes']<=120*1024**2,'paired logical chunk exceeded original aggregate cap');complete.append(c)
all_frames=set(range(1,720,2));gap=set(C.frames_for(37));C.need(not set(frames)&gap and set(frames)<=all_frames,'held chunk37 must not enter a verified timeline')
rec=dict(species='camellia-japonica',scene_sha256=C.SCENE_SHA,reopen_sha256=C.REOPEN_SHA,accepted_scout_sha256=C.SCOUT_SHA,render_settings=dict(width=360,height=640,samples=24,camera='Main fixed root portrait',native_binary_sha256=C.NATIVE_SHA),verified_native_frame_count=len(frames),required_native_frame_count=360,complete_logical_chunks=complete,verified_source_frames=sorted(frames),held_chunk37_source_frames=sorted(gap),missing_guarded_source_frames=sorted(all_frames-set(frames)),ordered_verified_native_sha256=C.h(''.join(frames[k]['native_sha256'] for k in sorted(frames)).encode('ascii')),ordered_verified_clean_sha256=C.h(''.join(frames[k]['clean_sha256'] for k in sorted(frames)).encode('ascii')),ordered_verified_filtered_pixels_sha256=C.h(''.join(frames[k]['filtered_pixel_sha256'] for k in sorted(frames)).encode('ascii')),unit_receipts=units,full_film_eligible=False,scope='Actual complete unit receipts only, with exact gap and verified source IDs. No partial output promoted, no synthetic full or stitched native-complete receipt, no assembled video. The prior original assembler remains unchanged.')
if a.output:
 out=Path(a.output);C.need(not out.exists() and out.parent.is_dir(),'fresh mixed coverage receipt output');out.write_text(json.dumps(rec,indent=2)+'\n');C.safe_json(out);print('VERIFIED_MIXED_COVERAGE_ONLY',len(frames),out.stat().st_size,C.fh(out))
else:print(json.dumps(rec,indent=2))
