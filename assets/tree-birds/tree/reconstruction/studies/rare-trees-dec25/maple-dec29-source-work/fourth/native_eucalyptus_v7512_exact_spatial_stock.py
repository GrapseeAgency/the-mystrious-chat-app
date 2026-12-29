"""ROOT-only independent same actual V7511 master reopen, distinct exact
spatial kernel to preserve all original physical predicates under same cap.
No author, no geometry modification, no native call from source worker.
"""
import argparse,hashlib,importlib.util,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent

def mod(name,path,digest):
 p=HERE/path;assert p.is_file()and not p.is_symlink()and hashlib.sha256(p.read_bytes()).hexdigest()==digest
 s=importlib.util.spec_from_file_location(name,str(p));assert s and s.loader;m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
old=mod('exact_v7511_old_native_source','native_eucalyptus_v7511_actual_host_mapped_seven_papers.py','52586d4189eb37a8f9070e1e1d912a123c530ba07bd279ce8780f812e6e683da')
fast=mod('exact_v7512_spatial_kernel','eucalyptus_actual_exact_spatial_kernel_v7512.py','3783d011095693fe3990e947a18a3a2266cd57dfce38fc63b7c2534cbc047935')
original_kernel=old.kernel

def kernel():
 n=original_kernel();c=n['closest'];sat=n['sat'];n['closest']=lambda P,T:fast.closest_spatial(P,T,c);n['selfcontacts']=lambda V,I,moved:fast.selfcontacts_spatial(V,I,moved,sat);return n
old.kernel=kernel
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('mode',choices=('stock','render'));[p.add_argument(x,type=Path)for x in ('parent','parent_author','parent_stock','master','receipt')];[p.add_argument('--'+x,type=Path)for x in ('author','stock','out')];p.add_argument('--permit',required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);assert a.permit=='ROOT_EUC_V7512_'+a.mode.upper()+'_CHILD_ONLY';old.main(a.mode,a.parent,a.parent_author,a.parent_stock,a.master,a.receipt,a.author,a.stock,a.out)
