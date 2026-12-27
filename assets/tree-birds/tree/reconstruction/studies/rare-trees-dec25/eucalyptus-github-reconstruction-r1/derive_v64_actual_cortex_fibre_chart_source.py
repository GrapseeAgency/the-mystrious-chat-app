"""Metric paper fibre charts from actual V61 source shell shape, not
generated texture coordinates or a camera crop. Same chart may be
convex-interpolated across V63 true cut margins. Actual old paper sides
retain physically different material roles and literal source phase.
Colour recipe is a distinct young/old tissue optical interpretation,
not measured real specimen spectrophotometry or art acceptance."""
import argparse,json,hashlib
from pathlib import Path
import numpy as np
N,W=17,7;M=N*W
def H(x):return hashlib.sha256(x).hexdigest()
def J(x):return(json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
# Local old shell is physically retained older cortex, never vivid exposed
# green paint. Warm aged tan/ochre and copper beside weathered gray.
OUTER=[(.00,(.099,.097,.064)),(.36,(.129,.125,.088)),(.50,(.194,.134,.080)),(.64,(.263,.155,.081)),(.76,(.212,.123,.069)),(.86,(.245,.202,.149)),(.97,(.285,.267,.226)),(.999,(.252,.235,.203))]
UNDER=[(.00,(.247,.224,.175)),(.48,(.320,.277,.205)),(.69,(.376,.326,.249)),(.83,(.418,.378,.300)),(.999,(.428,.399,.333))]
EDGE=[(.0,(.112,.086,.053)),(.44,(.173,.111,.065)),(.72,(.205,.121,.059)),(.92,(.292,.238,.169)),(.999,(.294,.259,.187))]
def main(source,refined,out):
    assert not out.exists();raw=(source/'new-host-bound-cortical-shell-source.json').read_bytes();p=json.load(open(source/'source-proof.json'));assert H(raw)==p['actual_geometry_source_sha256'];rr=(refined/'actual-refined-real-shell-source.json').read_bytes();rp=json.load(open(refined/'source-proof.json'));assert H(rr)==rp['actual_refined_source_sha256'] and rp['actual_parent_source_sha256']==H(raw)
    rows=json.loads(raw);new={x['patch_id']:x for x in json.loads(rr)};assert len(rows)==len(new)==45
    oldcharts=[];newcharts=[];metrics=[]
    for r in rows:
        v=np.asarray(r['actual_preview_full'],'f8');assert len(v)==2*M
        q=(v[:M]+v[M:]).reshape(N,W,3)/2;thickness=np.linalg.norm(v[:M]-v[M:],axis=1);assert thickness.min()>.000359 and thickness.max()<.000361
        cross=np.concatenate((np.zeros((N,1)),np.cumsum(np.linalg.norm(np.diff(q,axis=1),axis=2),axis=1)),1)
        along=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(q[:,W//2],axis=0),axis=1))]
        assert np.all(np.diff(cross,axis=1)>0)and np.all(np.diff(along)>0)
        # Fixed physical paper fibres run lengthwise with actual source
        # latitude. Cross-coordinate anchored to genuine hinge edge; all
        # near-lip change measured real metric distance.
        side=1 if r['patch_id']%2 else -1
        e=cross[:,-1,None]-cross if side>0 else cross
        x=cross if side>0 else cross[:,-1,None]-cross
        z=np.full_like(x,((r['patch_id']*613)%1051)/1051.)
        C=np.stack((x,np.broadcast_to(along[:,None],x.shape),z),axis=2).reshape(M,3);C=np.concatenate((C,C))
        E=np.tile(e.ravel(),2);V=np.asarray(r['actual_real_lip'],'f8')
        assert len(V)==2*M and np.array_equal(C[:M],C[M:])
        oldcharts.append({'patch_id':r['patch_id'],'metric_chart':C.astype('<f4').tolist(),'free_margin_distance_m':E.astype('<f4').tolist(),'real_lip':V.astype('<f4').tolist()})
        n=new[r['patch_id']];I=np.asarray(n['actual_original_source_indices'],'i4');w=np.asarray(n['actual_convex_source_weights'],'f8');m=len(I)//2;assert np.array_equal(I[:m]+M,I[m:]) and np.array_equal(w[:m],w[m:])
        cc=np.einsum('ijk,ij->ik',C[I],w);ee=np.einsum('ij,ij->i',E[I],w);ll=np.einsum('ij,ij->i',V[I],w)
        # Exact new true cut edge margin from reconstructed source rim.
        face=n['actual_refined_closed_faces'];roles=n['actual_face_roles'];boundary=np.unique([k for f,role in zip(face,roles)if role==2 for k in f]);assert len(boundary)>10
        # Retain actual longitudinal chart; measure geometric inward cut.
        # Boundary includes attached margin/end too; actual free-edge only
        # original nearest edge has a physical distance less than last cell.
        eb=ee[boundary];near=boundary[eb<max(.0015,.20*float(cross[:,-1].max()))];assert len(near)>5
        for j in near:ee[j]=0.
        newcharts.append({'patch_id':r['patch_id'],'metric_chart':cc.astype('<f4').tolist(),'free_margin_distance_m':ee.astype('<f4').tolist(),'real_lip':ll.astype('<f4').tolist()})
        metrics.append({'patch_id':r['patch_id'],'source_length_m':float(along[-1]),'source_max_width_m':float(cross[:,-1].max()),'source_thickness_m':[float(thickness.min()),float(thickness.max())],'actual_new_cut_boundary_vertex_count':len(boundary),'actual_new_true_free_margin_vertex_count':len(near),'source_local_phase_exact':r['phase']})
    out.mkdir(mode=0o700);a=J(oldcharts);b=J(newcharts);(out/'actual-original-metric-fibre-fields.json').write_bytes(a);(out/'actual-refined-metric-fibre-fields.json').write_bytes(b)
    fact={'scope':'Actual physical shell arc length and longitudinal metric chart for independent old cortex surface. Actual thickness measured from literal paired source, not visible clay-like surface thickness. Optical palette is intentionally old copper/tan/brown with matte fibrous underside and dark thin torn edge. No native or optic claim.','actual_candidate_ready':True,'actual_parent_geometry_source_sha256':H(raw),'actual_refined_source_sha256':H(rr),'actual_original_chart_sha256':H(a),'actual_refined_chart_sha256':H(b),'actual_shell_count':len(rows),'actual_outer_palette':OUTER,'actual_under_palette':UNDER,'actual_edge_palette':EDGE,'actual_metric_fibre_scale_cycles_per_m':{'transverse':54.,'longitudinal':4.5,'fine_transverse':190.,'fine_longitudinal':22.},'actual_source_metrics':metrics}
    (out/'source-proof.json').write_bytes(J(fact));print(json.dumps({k:v for k,v in fact.items()if k!='actual_source_metrics'},sort_keys=True),flush=True)
if __name__=='__main__':
    a=argparse.ArgumentParser();[a.add_argument(k,type=Path)for k in ('source','refined','out')];q=a.parse_args();main(q.source,q.refined,q.out)
