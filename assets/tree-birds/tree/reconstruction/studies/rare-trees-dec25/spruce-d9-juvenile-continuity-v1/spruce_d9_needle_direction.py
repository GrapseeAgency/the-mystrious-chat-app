"""D9 actual D8 juvenile direct needle directional refinement, source-only.
All 2379 existing own-cambium station IDs, coordinates, growth/retirement
clocks, actual lengths and native 24-vertex tapered four-faced curved needle
prototype remain exactly the same. The old near-perpendicular spoke pattern
is varied through local shoot age and position, never by adding large needles.
"""
import sys,json,hashlib,math,random
from pathlib import Path
import numpy as np
sys.dont_write_bytecode=True
D8='75f98ee20ca77059cf927524cdb1fe6c7e065d4104df4fcb3895260a5b9443af';AUTHOR='f0a6347ceb19788a177f59cca25416e78d63b9c61b0116f025fe3778e7421ef6'
BASE='90e25df770fbc4c04dc12cdd4cfe4ec02faa858c1f2e656705ffbc891d5e14f3';JUV='2b096d6ada50b6a0dbebdf31a86bcd3001de4be9ae543daf29e0b2f3de228c35';CONT='21c7c64120931203a4575d4b6a7b93b1a23a6649e97ea90287cc42d3e73407d8'
PROOF='2853664c1fc92dfab7620c36c3f654a1a1efc9417da7967675e8eeb146333051';EXTRA='e55871590b49851127e492a91a3aeb181f2855598ad5c2a090b4f886cadf12fe'
OPTIC='29f6457f3fc6b017af58c9d0db550722ee5b44a68db4999491df0aab4d0d4242';PNG='3914d97380e84e87f7b43ad2ecd263c7de01a5ef854747b8a39d59c96d31bc76';RGB='17671d77b31b5fb0ea664235cb39bce33253629296f7678a068f31ff2199fce0'
D6='4064163478fd96a444014caab92fc9b41f0da30331f42b1a208e7c9ff318c794'
def H(x):return hashlib.sha256(x).hexdigest()
def disk(p):
    with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def js(x):return json.dumps(x,sort_keys=True,separators=(',',':')).encode()
def unit(v):
    q=np.asarray(v,'f8');a=float(np.linalg.norm(q));assert a>1e-12;return q/a
def pitch(t,d):return float(math.degrees(math.asin(float(np.clip(np.dot(t,d),-1.,1.)))))
def qtile(x):return [float(v)for v in np.percentile(x,[0,10,25,50,75,90,100])]
def new_direction(b,g,q):
    t=float(q['source_site_t']);i=int(q['index']);source=unit(q['direction'])
    tangent=unit(np.asarray(b.at(min(.999,t+.013)))-np.asarray(b.at(max(0.,t-.013))))
    radial=unit(source-tangent*float(source@tangent));assert float(radial@source)>.889
    # Different real positions on each actual young flush: proximal older
    # needles are more laterally spreading; developing tip needles lean
    # outward and along the actual woody axis. Local azimuth is inherited
    # exactly. Angle differences are neither whole-axis shared nor random jumps.
    rng=random.Random(420113+b.id*127987+g*61819+i*6877)
    corr=math.sin(2.0*math.pi*t*1.31+b.id*.381)+.55*math.sin(2.0*math.pi*t*3.10+b.id*.97)
    if b.role=='leader':
        angle=20.+24.*t+7.6*corr+rng.uniform(-14.,14.)
    else:
        # Drooping/lateral needles on the lower side of the same real twig;
        # adaxial light-grown needles more ascending, preserving azimuth.
        z=float(radial[2]);angle=16.+26.*t+8.2*z+5.5*corr+rng.uniform(-18.,18.)
    angle=max(3.,min(62.,angle));a=math.radians(angle)
    new=unit(radial*math.cos(a)+tangent*math.sin(a));assert float(new@radial)>.46
    newrad=unit(new-tangent*float(new@tangent));assert float(newrad@radial)>1.-1e-12 and abs(pitch(tangent,new)-angle)<1e-10
    return new,dict(old_forward_pitch_deg=pitch(tangent,source),new_forward_pitch_deg=angle,old_radial_outward_component=float(source@radial),new_radial_outward_component=float(new@radial),same_original_azimuth_error=1.-float(newrad@radial))
def derive(base):
    base=Path(base);s=base/'colorado-blue-spruce';r=s/'revision-d6';m=r/'checks/source-checkpoint.json'
    assert disk(m)==D6;manifest=json.loads(m.read_bytes());assert len(manifest['paths'])==15
    for q in manifest['paths']:
        p=r/q['path'];assert p.is_file()and not p.is_symlink()and disk(p)==q['sha256']and p.stat().st_size==q['bytes']
    sys.path.insert(0,str(r/'Source'));from architecture import build
    import continuity_wood as W,spruce_juvenile_d6 as JR
    P=build('spruce');B=W.blueprint(P,'spruce');assert len(P.axes)==3110 and B['report']['geometry_sha256']=='65421a994fa57605676a74f84980d86cf3ec974c4e7f773517891e816e90cd5f'
    prior=s/'native-author-guarded-d8';verify=s/'native-reopen-guarded-d8-import-fixed';expect=s/'d8-native-expectations';optic=s/'native-structural-scout-d8-ancestry-fixed/young-anatomy-matched-d8-f43'
    for p,h in ((prior/'Colorado-Blue-Spruce-Native-D8.blend',D8),(prior/'author-proof.json',AUTHOR),(verify/'native-reopen-base.json',BASE),(verify/'juvenile-native-proof.json',JUV),(verify/'continuity-receipt.json',CONT),(expect/'source-proof.json',PROOF),(expect/'additive-single-needle-sites.json',EXTRA),(optic/'native-exposures.jsonl',OPTIC),(optic/'young-anatomy-matched-d8-f43-f0043.png',PNG)):
        assert disk(p)==h
    old=JR.prepare(P,B,W.branch_geometry);oldproof=JR.pure_proof(P,B,W.branch_geometry,old)
    assert oldproof==json.loads((r/'checks/juvenile-source-proof.json').read_bytes())['juvenile_actual_source_proof']
    extra={int(k):v for k,v in json.loads((expect/'additive-single-needle-sites.json').read_bytes()).items()};assert set(old)==set(extra) and sum(map(len,old.values()))==744 and sum(map(len,extra.values()))==1635
    A=json.loads((prior/'author-proof.json').read_bytes());J=json.loads((verify/'juvenile-native-proof.json').read_bytes());assert J['verified'] and J['native_sha256']==D8 and J['actual_744_original_direct_sites']==744 and J['actual_1635_new_true_direct_sites']==1635 and J['actual_old_linked_sprays']==5488
    records={};flat=[];prior_rows={}
    for g,collection in enumerate((old,extra)):
        for i,rows in sorted(collection.items()):
            if not rows:continue
            key=f'{g}:{i}';prior_rows[key]=rows;values=[]
            for q in rows:
                assert q['axis']==i and q['kind']==(0 if P.axes[i].role=='leader'else 1)
                new,proof=new_direction(P.axes[i],g,q);v=dict(q,direction=new.tolist());assert {k:x for k,x in q.items()if k!='direction'}=={k:x for k,x in v.items()if k!='direction'}
                values.append(dict(source=q,new_direction=new.tolist(),pitch=proof));flat.append((q,proof))
            records[key]=values
    before=[];after=[]
    for row in J['actual_growth_and_season_observations']:
        age=row['actual_age_years'];live=[(q,p)for q,p in flat if JR.state(q,age)[2]]
        assert len(live)==row['actual_old_direct_needles']+row['actual_new_direct_needles']
        if not live:before.append(dict(frame=row['frame'],age_years=age,active_sites=0));after.append(before[-1]);continue
        op=[p['old_forward_pitch_deg']for q,p in live];npitch=[p['new_forward_pitch_deg']for q,p in live];lens=[JR.state(q,age)[1]for q,p in live]
        before.append(dict(frame=row['frame'],age_years=age,active_sites=len(live),actual_source_pitch_distribution_deg=qtile(op),actual_source_opening_length_bounds_m=[min(lens),max(lens)]))
        after.append(dict(frame=row['frame'],age_years=age,active_sites=len(live),actual_source_pitch_distribution_deg=qtile(npitch),actual_source_opening_length_bounds_m=[min(lens),max(lens)],actual_source_forward_pitch_standard_deviation_deg=float(np.std(npitch)),actual_source_same_length_and_azimuth=True,actual_source_minimum_radial_outward_component=min(p['new_radial_outward_component']for q,p in live)))
    a=next(x for x in before if x['frame']==43);b=next(x for x in after if x['frame']==43);assert a['active_sites']==b['active_sites']==533 and 13.<a['actual_source_pitch_distribution_deg'][3]<15. and b['actual_source_pitch_distribution_deg'][3]>30. and b['actual_source_pitch_distribution_deg'][6]>50. and b['actual_source_pitch_distribution_deg'][0]<15.
    assert all(x['actual_source_minimum_radial_outward_component']>.46 for x in after if x['active_sites'])
    assert len(flat)==2379 and len(records)>30
    assert max(abs(p['same_original_azimuth_error'])for q,p in flat)<1e-12
    body=(json.dumps(records,sort_keys=True,separators=(',',':'))+'\n').encode()
    receipt=dict(scope='Pure source directional refinement for same actual D8 juvenile tree, no root revision or native art claim. Existing original 24-vertex curved needle and actual lengths untouched.',source_D8_native_sha256=D8,source_D8_author_sha256=AUTHOR,source_D8_independent_base_sha256=BASE,source_D8_independent_juvenile_sha256=JUV,source_D8_actual_continuity_sha256=CONT,source_D8_pure_sha256=PROOF,source_D8_actual_supplementary_sites_sha256=EXTRA,source_D8_actual_optic_sha256=OPTIC,source_D8_actual_png_sha256=PNG,source_D8_actual_RGB_sha256=RGB,source_D6_manifest_sha256=D6,all_2379_actual_direct_station_source_fields_except_only_direction_exact=True,actual_existing_3110_axes_5488_later_sprays_unchanged=True,actual_original_site_and_axial_azimuth_unchanged=True,actual_D8_source_pitch_before=before,actual_D9_candidate_pitch_after=after,source_original_all_2379_site_rows_sha256=H(js(prior_rows)),actual_direction_records_by_carrier={k:len(v)for k,v in records.items()},actual_direction_cache_sha256=H(body),actual_direction_cache_bytes=len(body))
    return receipt,body
if __name__=='__main__':
    assert len(sys.argv) in (2,3)
    base=Path(sys.argv[1]);r,b=derive(base)
    if len(sys.argv)==3:
        out=Path(sys.argv[2]);assert out==base/'colorado-blue-spruce/d9-direct-needle-expectations' and not out.exists();out.mkdir(mode=0o700)
        p=out/'direction-records.json';p.write_bytes(b);assert disk(p)==r['actual_direction_cache_sha256']
    print(json.dumps(r,sort_keys=True,indent=2))
