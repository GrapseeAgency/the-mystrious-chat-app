"""Source topology/continuous amplitude and lineage eligibility only.
Independent triangle clearance, living seat, neighboring actor contacts,
original host/clock restoration, and native optical acceptance remain held.
"""
from pathlib import Path
import json,hashlib,sys,collections,math
from derive_silk_epigeal_juvenile_donor_reconstruction_dec28_v2 import build_epigeal_candidate, cross,sub,dot,norm
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def check(m):
    rows=[]
    for name,vs,ve,fs,fe in m.groups:
        v=m.vertices[vs:ve];edges=collections.defaultdict(list);volume=0.;minarea=math.inf
        for tri in m.triangles[fs:fe]:
            assert all(vs<=i<ve for i in tri)
            a,b,c=(m.vertices[i] for i in tri)
            area=norm(cross(sub(b,a),sub(c,a)))*.5
            assert area>0 and math.isfinite(area)
            minarea=min(minarea,area)
            volume+=dot(a,cross(b,c))/6
            for a,b in zip(tri,tri[1:]+tri[:1]):edges[tuple(sorted((a,b)))].append((a,b))
        assert len(v)-len(edges)+(fe-fs)==2
        assert all(len(e)==2 and e[0]==e[1][::-1] for e in edges.values())
        assert volume>0,(name,volume)
        rows.append({'name':name,'vertices':ve-vs,'triangles':fe-fs,'signed_volume_m3':volume,'minimum_face_area_m2':minarea})
    return rows

def main(out):
    assert not out.exists()
    source=D/'derive_silk_epigeal_juvenile_donor_reconstruction_dec28_v2.py'
    organ=D/'actual-silk-young-height-organ-affine-source-v1.json'
    seal=D/'ACTUAL-SILK-YOUNG-EARLY-APEX-HEIGHT-FULL-SOURCE-SEAL-v2.json'
    assert sha(organ)=='8827773317c4e948f6b5173623865705047cc3e2e705f3666e05a2e4c05f4cbf'
    assert sha(seal)=='cfb22384b01f4eba3f1cadec7a340ab8d136e45202e048015009267b347c523a'
    src=json.loads(organ.read_bytes());s=json.loads(seal.read_bytes())
    assert src['actual_all_original_organ_clocks_checked']=={'leaf':3081,'flower':1290,'fruit':236}
    ids=[x for x in src['rows'] if x['axis']==0][:4]
    assert [x['actual_early_positive_native_halfdates'] for x in ids]==[440]*4
    rows=[]
    for kind,count in [('cotyledon',1),('first_pinnate',6),('later_bipinnate',24)]:
        assert not build_epigeal_candidate(kind,0).vertices
        for q in (1e-4,.05,.15,.35,.55,.75,1.):
            m=build_epigeal_candidate(kind,q);g=check(m)
            assert len(m.attachments)==count and len([r for r in g if r['name'].endswith('_lamina')])==count
            assert (0,0,0) in m.vertices
            radius=max(norm(v) for v in m.vertices)
            assert radius<.15
            if q==1e-4:assert radius<1e-7
            rows.append(dict(kind=kind,development=q,components=len(g),vertices=len(m.vertices),triangles=len(m.triangles),leaflets=count,all_closed_oriented_Euler2=True,max_radius_m=radius,minimum_face_area_m2=min(r['minimum_face_area_m2']for r in g),positive_petiolule_radius=min(a['finite_petiolule_radius_m']for a in m.attachments)))
    record=dict(status='SOURCE_DONOR_TOPOLOGY_PASS_ONLY_NO_NATIVE_OR_CONTACT_ACCEPTANCE',source_sha256=sha(source),historical_organ_receipt_sha256=sha(organ),historical_young_seal_sha256=sha(seal),actual_historical_f1_young_height_m=s['actual_young_root_first_actual_bud_height_m'],historical_four_old_first_root_leaf_records=ids,actual_donor_topology_samples=len(rows),rows=rows,biological_form='Two separate opposite cotyledons -> first once-pinnate leaf with six leaflets -> later bipinnate donor with four pinnae and 24 leaflets; native clock and living material seat not assigned.',known_unresolved='Current GitHub source does not recover actual owner archive or leaf shape/action binaries. Four original root leaf actors show 440/441 positive halfdates; no new chronological clock or actor is approved by this topology-only donor. Actual source living host/neighbor collisions, candidate sheet self-contact and leaf-closing articulation must pass before applying.')
    out.write_text(json.dumps(record,indent=2,ensure_ascii=False)+'\n')
    print(sha(out),out.stat().st_size)
if __name__=='__main__':main(Path(sys.argv[1]))
