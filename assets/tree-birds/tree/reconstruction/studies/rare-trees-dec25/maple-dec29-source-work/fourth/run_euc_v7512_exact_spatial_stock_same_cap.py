#!/usr/bin/python3
"""Root-only independent existing exact V7511 master/author; preserve actual
prior capped stock log. Distinct equivalent source kernel, SAME 120s/180s cap.
No new author or geometry, no retry same original route, no GitHub/PC/Library.
"""
import argparse,fcntl,hashlib,importlib.util,json,os,struct,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.dont_write_bytecode=True
sys.path.insert(0,str(HERE));import run_euc_v7511_root_only_same_caps as v
old=v.old;oldO=v.O;oldS=v.S;oldSL=v.SL;oldSS=v.SS;oldM=v.M2;oldA=v.A;oldAS=v.AS;oldAL=v.AL;original_check=v.check
O=old.W/'euc-dec29-v7512-exact-spatial-independent-stock-v1';E=HERE/'native_eucalyptus_v7512_exact_spatial_stock.py';S=O/'stock.json';SL=O/'stock.log';SS=O/'stock-seal.json';RO=O/'matched-close';RL=O/'matched-close.log';RR=RO/'receipt.json';PNG=RO/'actual.png';RS=O/'matched-close-seal.json'
PINS={E:'eab7e26177948caa862770840dce88a94c214af52d64c3405d87410853f02687',HERE/'eucalyptus_actual_exact_spatial_kernel_v7512.py':'3783d011095693fe3990e947a18a3a2266cd57dfce38fc63b7c2534cbc047935',HERE/'eucalyptus_v7512_exact_kernel_source_equivalence.py':'0f8cd32fed1890131ac09c23f90607d25364aa91e70cfedc74e9942531566dc7',HERE/'eucalyptus-v7512-exact-kernel-source-equivalence.json':'ded4e50d58870a1b2f13404c54f11cc0f40e20105f49269c2a213109f4337b05',HERE/'run_euc_v7511_root_only_same_caps.py':'3fe7530d33f511c05951a18f66bdab9084c790aa1c202337aa0197a2e1d6ad3d'}
MH='007cdf6c354df9249c8c218e9b1574dfe1a89690adfd88bf9e9b0715ef1e2099';AH='c338320e289bbd2cd02031e4f622db4dcb1a69921faad983107327df7b81c092';HELD='957f4cc88e47a3589169dab51a1beea54fe69b6790e89f1d16cdd1dcf8c0a2e9'
PERMIT={m:'ROOT_COORDINATED_EUC_V7512_'+m.upper()+'_ONCE'for m in ('stock','render')}
def check():
 c=original_check();old.exact(oldM,MH);old.exact(oldAS,AH);old.exact(oldSL,HELD);old.require(not oldS.exists()and not oldSS.exists(),'original capped stock held unchanged');a=json.loads(oldAS.read_bytes());old.require(a['source_closure']==c and a['actual_master_sha256']==MH and a['actual_native_author_pass'],'exact old actual author');old.exact(oldA,a['author_receipt_sha256']);old.exact(oldAL,a['author_log_sha256'])
 for p,h in PINS.items():old.exact(p,h)
 proof=json.loads((HERE/'eucalyptus-v7512-exact-kernel-source-equivalence.json').read_bytes());old.require(len(proof['actual_results'])==7 and all(len(r['closest'])==2 and all(x['all_original_indices_normals_points_byte_exact']for x in r['closest'])for r in proof['actual_results'])and proof['new_wall_s']<proof['old_wall_s'],'actual source numerical equality and actual speed improvement')
 old.require(v.CAP['stock']==120 and v.CAP['render']==180,'original caps');return dict(original_actual_author_source_closure=c,actual_author_seal_sha256=AH,actual_master_sha256=MH,original_stock_hold_log_sha256=HELD,exact_spatial_source_pins={p.name:h for p,h in PINS.items()},same_date_only=True,art_accepted=False)
def main():
 old.require(sys.flags.isolated and not sys.flags.optimize,'use python3 -I -B');p=argparse.ArgumentParser();p.add_argument('mode',choices=PERMIT);p.add_argument('--permit',required=True);a=p.parse_args();old.require(a.permit==PERMIT[a.mode],'distinct root permit');os.umask(0o077);check()
 # Reuse old exact native launcher, only source child and fresh paths changed.
 # Original hard native caps and shared lock are unchanged.
 v.O=O;v.E=E;v.M2=oldM;v.A=oldA;v.S=S;v.RO=RO
 # Old run embeds V7511 child permit; equivalent new exact child accepts only
 # distinct V7512 permit, so alter literal token in isolated source function.
 import inspect
 code=inspect.getsource(v.run);needle='ROOT_EUC_V7511_';old.require(code.count(needle)==1,'exact prior launcher permit literal');code=code.replace(needle,'ROOT_EUC_V7512_');ns=dict(v.__dict__);exec(compile(code,str(HERE/'run_euc_v7511_root_only_same_caps.py'),'exec'),ns);run=ns['run']
 with open('/tmp/anuxeve-native.lock','a+')as lane:
  try:fcntl.flock(lane,fcntl.LOCK_EX|fcntl.LOCK_NB)
  except BlockingIOError:raise SystemExit('HELD: shared native lane busy')
  c=check();q=json.loads(oldA.read_bytes())
  if a.mode=='stock':
   old.fresh(O);O.mkdir(mode=0o700);old.fresh(S,SL,SS);r=run('stock',S,SL,c);old.require(v.equal(q,r),'actual native independent exact original all values');old.exact(oldM,MH);check();old.write(SS,dict(actual_independent_stock_pass=True,actual_master_sha256=MH,author_seal_sha256=AH,stock_receipt_sha256=old.H(S),stock_log_sha256=old.H(SL),source_closure=c,same_date_only=True,art_accepted=False));print(json.dumps(dict(actual_independent_stock_pass=True,actual_master_sha256=MH,stock_seal_sha256=old.H(SS)),sort_keys=True));return
  old.require(SS.is_file()and not SS.is_symlink(),'distinct independent actual stock required');s=json.loads(SS.read_bytes());old.require(s['actual_independent_stock_pass']and s['source_closure']==c and s['actual_master_sha256']==MH and s['author_seal_sha256']==AH,'same exact stock');old.exact(S,s['stock_receipt_sha256']);old.exact(SL,s['stock_log_sha256']);old.fresh(RO,RL,RS);RO.mkdir(mode=0o700);r=run('render',RR,RL,c);old.require(v.equal(q,r)and r['actual_native_render_completed']and not r['actual_denoising']and r['actual_stock_receipt_sha256']==old.H(S),'actual same camera render');old.exact(PNG,r['actual_image_sha256'],r['actual_image_bytes']);h=PNG.read_bytes()[:33];old.require(h[:8]==b'\x89PNG\r\n\x1a\n'and struct.unpack('>II',h[16:24])==(432,832)and h[24:26]==b'\x08\x02','actual render format');old.exact(oldM,MH);check();old.write(RS,dict(actual_native_matched_draft_pass=True,actual_master_sha256=MH,stock_seal_sha256=old.H(SS),draft_receipt_sha256=old.H(RR),draft_log_sha256=old.H(RL),draft_png_sha256=old.H(PNG),same_date_only=True,art_accepted=False));print(json.dumps(dict(actual_matched_draft_sha256=old.H(PNG),render_seal_sha256=old.H(RS)),sort_keys=True))
if __name__=='__main__':main()
