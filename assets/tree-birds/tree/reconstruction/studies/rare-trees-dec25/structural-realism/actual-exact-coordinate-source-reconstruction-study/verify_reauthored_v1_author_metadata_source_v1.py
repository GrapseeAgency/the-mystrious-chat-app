"""Strict non-native content metadata gate for a new complete original-source rebuild.
Original exact v1 .blend identity is NOT claimed: compare every historical
artist author record field except file-name/hash/size, then verify actual new
file SHA and size. Native stock remains mandatory before adaptation.
"""
from pathlib import Path
import hashlib,json,sys
from reconstruct_archived_prior_wood_key_coordinates_v1 import sha
PINS={
"jac":("cerrado-jacaranda-study/cerrado-jacaranda-study-native-v1.author.json","91ff4794d69441980a0984891df403bc5738c7ab352b96eb657d7e3a887c284d","cerrado-jacaranda-study/specimen.json","03dfda00ed5fc1269b7255455e7bd1b78a3453370a2580f85f0e4a139c2620b3"),
"silk":("persian-silk-tree/persian-silk-tree-native-v1.author.json","c065ece8dc5215cfae703eca9badd224e887415637f5acd136326ee9ac2a38cd","persian-silk-tree/specimen.json","33ab9d24ab8fcbfc092c5dd90f73427e82f6cca03d02cd85b7dd24c75d473b67")}
def compare(base,sp,new):
 a,p,q,d=PINS[sp];old=base/a;spec=base/q;assert sha(old)==p and sha(spec)==d
 oldA=json.loads(old.read_bytes());newA=json.loads(new.with_suffix('.author.json').read_bytes())
 assert newA["master"]==new.name and newA["sha256"]==sha(new) and newA["nbytes"]==new.stat().st_size
 invariant={"master","sha256","nbytes"}
 assert set(oldA)==set(newA)
 matches={k:oldA[k]==newA[k] for k in oldA if k not in invariant}
 assert all(matches.values()),[(k,oldA[k] if isinstance(oldA[k],str) else "old multi-row",newA[k] if isinstance(newA[k],str) else "new multi-row")for k in matches if not matches[k]]
 return dict(scope="New deterministic full native original-source reconstruction from original published artist/specimen source. All old author witness fields strictly equal. Local raw native file newly saved; independently reopening and actual source donor/axis/action tests required.",species=sp,expected_historical_master_sha256=oldA["sha256"],new_reconstructed_master_sha256=newA["sha256"],new_reconstructed_master_bytes=newA["nbytes"],new_reconstructed_author_sha256=sha(new.with_suffix('.author.json')),original_author_receipt_sha256=p,exact_specimen_sha256=d,
  original_full_native_master_byte_identical_to_historical=oldA["sha256"]==newA["sha256"],all_original_author_witness_fields_exact=matches,actual_native_author_summary=newA["summary"],independent_actual_stock_pending=True)
if __name__=="__main__":
 sp,new=sys.argv[1:]
 result=compare(Path(__file__).resolve().parents[2],sp,Path(new).resolve())
 print(json.dumps(result,indent=2,ensure_ascii=False))
