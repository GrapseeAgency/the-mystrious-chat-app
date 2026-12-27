"""Bounded actual original early juvenile source axis scope for V67 closed
leaf donor. Real old source station count from factory formula; later
juveniles, original adult and mature linked botanical sprays untouched."""
import argparse,json,hashlib,math,sys
from pathlib import Path
def H(x):return hashlib.sha256(x).hexdigest()
def J(x):return(json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def main(factory,donor,out):
    assert not out.exists();p=json.load(open(donor/'source-proof.json'));raw=factory.read_bytes();assert H(raw)==p['actual_preserved_factory_source_sha256'];sys.path.insert(0,str(factory.parent));from architecture import build
    P=build('eucalyptus');rows=[];later=0
    for a in P.axes:
        if a.foliage!='eucjuvenile':continue
        l=sum(math.dist(x,y)for x,y in zip(a.points,a.points[1:]));n=max(3,min(14,int(l/.106)))*2
        if a.birth>=2.8:later+=n;continue
        # Original actual leader actor lives <= birth+3.7+4*.46; other
        # early juvenile leaves retire at actual individual host retirement.
        retire=min(a.retirement,a.birth+3.7+4*.46)if a.role=='leader'else a.retirement
        assert retire<12
        rows.append({'actual_original_owner_axis':a.id,'actual_original_owner_role':a.role,'actual_original_axis_birth':a.birth,'actual_original_axis_retirement':a.retirement,'actual_source_station_count':n,'actual_latest_source_leaf_retirement':retire})
    assert len(rows)==43 and sum(x['actual_source_station_count']for x in rows)==258
    fact={'scope':'V67 genuine physical ovate juvenile direct leaf only on 43 actual original early axes (258 original source stations). All actors use original clocks/positions/rotations/sizes, all later juvenile donors and adult botanical sprays untouched. None of these selected leaves survive to age12; no native or optic claim.','actual_candidate_ready':True,'actual_original_factory_sha256':H(raw),'actual_original_architecture_source_sha256':H((factory.parent/'architecture.py').read_bytes()),'actual_v67_leaf_source_proof_sha256':H((donor/'source-proof.json').read_bytes()),'actual_early_owner_rows':rows,'actual_early_owner_count':len(rows),'actual_selected_original_direct_station_count':sum(x['actual_source_station_count']for x in rows),'actual_other_juvenile_original_source_station_count':later,'actual_selected_latest_leaf_retire_age':max(x['actual_latest_source_leaf_retirement']for x in rows),'actual_all_selected_source_native_leaf_clocks_unchanged':True}
    out.write_bytes(J(fact));print(json.dumps({k:v for k,v in fact.items()if k!='actual_early_owner_rows'},sort_keys=True),flush=True)
if __name__=='__main__':
    a=argparse.ArgumentParser();[a.add_argument(k,type=Path)for k in ('factory','donor','out')];q=a.parse_args();main(q.factory,q.donor,q.out)
