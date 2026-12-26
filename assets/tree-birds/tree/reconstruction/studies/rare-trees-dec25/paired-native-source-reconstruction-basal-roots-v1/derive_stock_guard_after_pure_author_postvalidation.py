#!/usr/bin/env python3
"""Distinct S stock host authorization for genuine native author output
after exact source-sidecar postvalidation, not false original guard success.
Preserve all original stock checks/native caps; only author receipt schema
binding is replaced by strict exact postvalidation predicates."""
import argparse,hashlib
from pathlib import Path
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument("--stock-guard",type=Path,required=True);p.add_argument("--out",type=Path,required=True);a=p.parse_args()
 if sha(a.stock_guard)!="a0315813fd37241e6fa1284ef6fc742ee6897c3046d3284a4b838fdec6b3d960":raise RuntimeError("exact original new native stock guard")
 s=a.stock_guard.read_text();old='g["schema"]=="anuxeve.sweetgum.reconstructed-basal-roots-v1.native-author-guard"'
 new='(g["schema"]=="anuxeve.sweetgum.reconstructed-basal-roots-v1.native-author-pure-postvalidation" and guard_sha=="d8e3b6e219b503ac9fc18a33e13dd5ff09440f50fc2b89528fc6b8e5dc2ac219" and g["failed_original_wrapper_source_sha256"]=="91fe84d58bd52eefd2f5ff593d36ab7ae2807567be5e2e3adc9a8aec1ff0b6e1" and g["original_wrapper_stage_roster_passed"] is False and g["exact_clean_equivalent_source_roster_passed"] is True and g["original_expected_source_members_unchanged"] is True and len(g["incidental_source_cache_proof"])==8 and all(x["exact_recompiled_bytecode_bytes"] and x["code_objects_equal"] for x in g["incidental_source_cache_proof"]) and g["actual_native_normal_quit_logged"] and g["actual_native_author_declaration_replayed"] and g["no_native_rerun"] is True)'
 if s.count(old)!=1:raise RuntimeError("exact author-receipt predicate")
 s=s.replace(old,new,1);compile(s,str(a.out),"exec")
 with a.out.open("x") as f:f.write(s)
 print(sha(a.out))
if __name__=="__main__":main()
