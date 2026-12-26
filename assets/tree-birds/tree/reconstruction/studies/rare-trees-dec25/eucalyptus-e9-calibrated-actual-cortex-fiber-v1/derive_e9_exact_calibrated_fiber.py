"""Material-source closure: physical E8 weather-field high-frequency oxide
fiber, not an invented new exposure clock. Full-height source sampled;
calibrate against actual observed lower bole and verify quantized field
using E9's exact approved modeled recipe over 13 local phases. No native."""
from pathlib import Path
import sys,json
import numpy as np
from scipy.ndimage import gaussian_filter
HERE=Path(__file__).resolve().parent;BASE=HERE.parent;sys.path.insert(0,str(BASE/'eucalyptus-e9-physical-strata-material-source-v1'))
import derive_layered_tissue_not_airbrush as M
E=M.E;P=E.P;F=M.F
RECIPE='3c5fbd949c7a90079ffa18b94d5119cff3cacc696c4d268840818c6f23a37962'
def main(out):
    assert not out.exists();z=E.load();c=z['c'];q=json.loads(P.rd(BASE/'rainbow-eucalyptus/e9-physical-strata-material-expectations-v1/source-proof.json',RECIPE));r=q['actual_recipe'];A,B=c['c']['A'],c['c']['B'];a=F.phase(A)[:620];b=F.phase(B)[:620];w=A[:620,:,2].astype('f4')/255.
    field=c['weather'].astype('f4')/255.;edge,mo,ridge,powder=[field[:620,:,i]for i in range(4)];m=field[:,:,1];rfull=m-gaussian_filter(m,sigma=(1.3,2.8),mode=('nearest','wrap'));lo,hi=np.percentile(rfull[:620],[1.,99.]);norm=np.clip((rfull-lo)/(hi-lo),0.,1.);im=np.round(norm*255).astype('u1');g=im[:620].astype('f4')/255.
    # Recheck model with exact bytes the new native NonColor packed image
    # delivers. Both old baseline and new candidate use native same field.
    oldpal=P.e7module().E7_PALETTE;days=[x['day']for x in q['actual_source_same_13_local_days_model_comparison']];results=[]
    for d in days:
        old=M.metrics(F.rgb_model(d,a,b,w,edge,mo,powder,g,oldpal,False));e8=M.metrics(F.rgb_model(d,a,b,w,edge,mo,powder,g,oldpal,True));e9=M.metrics(M.modeled(d,a,b,w,edge,mo,powder,ridge,g,r)[0]);results.append(dict(day=d,E7=old,E8=e8,E9=e9))
    ratios=[float(np.mean([x['E9']['chromatic_neighbor_difference_p99']/x['E8']['chromatic_neighbor_difference_p99']for x in results])),float(np.mean([x['E9']['chromatic_neighbor_difference_p99']/x['E7']['chromatic_neighbor_difference_p99']for x in results])),float(np.mean([x['E9']['metric_local_fiber_luminance_residual_std']/x['E8']['metric_local_fiber_luminance_residual_std']for x in results])),float(np.mean([x['E9']['large_neighbor_jump_fraction']for x in results]))]
    assert 1.2<ratios[0]<1.4 and ratios[1]<.75 and ratios[2]>1.15 and ratios[3]<.006
    assert im.shape==(3072,768)
    out.mkdir(mode=0o700);f=out/'true-oxide-cortex-fiber-u8.raw';f.write_bytes(im.tobytes());p=out/'source-proof.json'
    p.write_text(json.dumps(dict(scope='Native-ready exact complete calibrated real cortex highpass fibre bytes; lower 620 model checks with exact u8, preserved full old E8 weather maps age/phase, no visual or native acceptance.',source_E8_actual_native_sha256=E.MP,source_E8_actual_f261_native_archive_sha256=E.ARCH,source_exact_E9_model_recipe_proof_sha256=RECIPE,actual_full_atlas_dims=list(im.shape),actual_exact_calibration_percentiles=[float(lo),float(hi)],actual_same_original_phase_and_weather_source_sha256=r['actual_same_existing_weather_atlas_sha256'],actual_quantized_fiber_graph_input_hash=P.disk(f),actual_all_13_days_after_quantized_native_graph_input=results,actual_source_quantized_metrics_ratios=ratios,actual_no_distinct_exposure_clock_or_pigment_map=True,actual_native_or_artistically_accepted=False,local_source_cache=dict(name=f.name,bytes=f.stat().st_size,sha256=P.disk(f))),sort_keys=True,indent=2)+'\n')
    print(P.disk(p),p.stat().st_size,P.disk(f),f.stat().st_size,ratios,flush=True)
if __name__=='__main__':main(Path(sys.argv[1]))
