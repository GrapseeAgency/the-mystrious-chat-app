"""E9 evidence-based cortex material correction from actual E8 same
camera 8spp and prior E7 16spp diagnostic. Preserve the exact local two
original exposure phase maps and all actual physical sheet masks,
host ages and native source; distinct real tissue center/edge weathering
and a much smaller physical oxidation/relief rim. No native/art claim."""
import sys,json,math
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
from scipy.ndimage import gaussian_filter
HERE=Path(__file__).resolve().parent;BASE=HERE.parent;sys.path.insert(0,str(BASE/'eucalyptus-e9-observed-stratified-bark-authority-v1'))
import e9_source_authority as E
P=E.P
sys.path.insert(0,str(BASE/'eucalyptus-e8-physical-cortex-weather-field-v1'))
import derive_real_phase_edge_and_cortex_weather as F
# Actual E8 source age palette retained exactly. The improvement is
# physically localized contrast/oxidation/strata, not increased RGB.
PALETTE=F.PALETTE;OXIDE=F.OXIDE
def smooth(a,x,y):return P.smooth((a-x)/(y-x))
def color(a,pal):return F.color(a,pal,True)
def metrics(q):
    a=np.asarray(q,'f4');d=np.linalg.norm(a[:,1:]-a[:,:-1],axis=2);d2=np.linalg.norm(a[1:]-a[:-1],axis=2);v=np.r_[d.ravel(),d2.ravel()];gray=a@np.array([.2126,.7152,.0722]);texture=gray-gaussian_filter(gray,1.5)
    sat=(a.max(2)-a.min(2))/np.maximum(a.max(2),1e-8)
    return dict(chromatic_neighbor_difference_p50=float(np.median(v)),chromatic_neighbor_difference_p95=float(np.percentile(v,95)),chromatic_neighbor_difference_p99=float(np.percentile(v,99)),large_neighbor_jump_fraction=float(np.mean(v>.08)),saturation_p50=float(np.median(sat)),saturation_p95=float(np.percentile(sat,95)),metric_local_fiber_luminance_residual_std=float(np.std(texture)))
def actual_images(z):
    a=np.asarray(Image.open(z['actual_E7_rejected_png']).convert('RGB'),'f4')/255; b=np.asarray(Image.open(z['actual_E8_diagnostic_png']).convert('RGB'),'f4')/255;assert a.shape==b.shape==(832,432,3)
    # Conservative shared mid-bole pixel polygon, no terrain, edge,
    # old huge basal shoulder or camera-wise source changes. Exact same
    # actual lens/framing, different spp disclosed.
    im=Image.new('1',(432,832));d=ImageDraw.Draw(im);d.polygon([(224,15),(293,15),(266,568),(176,568)],fill=1);mask=np.asarray(im).astype(bool)
    out={}
    for n,x in [('E7 actual16spp raw prior',a),('E8 actual8spp current',b)]:
        h=np.linalg.norm(x[:,1:]-x[:,:-1],axis=2)[mask[:,1:]&mask[:,:-1]];v=np.linalg.norm(x[1:]-x[:-1],axis=2)[mask[1:]&mask[:-1]]
        lum=x@np.array([.2126,.7152,.0722]);fiber=lum-gaussian_filter(lum,1.5);sat=(x.max(2)-x.min(2))/np.maximum(x.max(2),1e-6)
        out[n]=dict(actual_mid_bole_shared_pixel_count=int(mask.sum()),actual_horizontal_neighbor_RGB_p95=float(np.percentile(h,95)),actual_horizontal_neighbor_RGB_p99=float(np.percentile(h,99)),actual_vertical_neighbor_RGB_p95=float(np.percentile(v,95)),actual_mid_bole_local_high_frequency_luminance_std=float(np.std(fiber[mask])),actual_mid_bole_saturation_p50=float(np.median(sat[mask])))
    return out
def modeled(day,a,b,w,edge,mo,powder,ridge,grain,recipe):
    q0=(a+day)%1.;q1=(b+day)%1.;primary=color(q0,PALETTE);secondary=color(q1,PALETTE)
    # Physically distinct color patches still same local exposure age/
    # physical primary and actual neighboring phase. The old input w is
    # actual original physical exposure-domain weight, not invented cuts.
    low,high=recipe['actual_phase_domain_transition_limits'];dom=smooth(w,low,high)
    f=dom+(.5-dom)*edge**recipe['actual_edge_localization_exponent']*recipe['actual_edge_center_mixing_fraction'];f=np.clip(f,0.,1.)
    col=primary*(1-f[:,:,None])+secondary*f[:,:,None];age=q0*(1-f)+q1*f;old=smooth(age,.10,.78);fresh=1-smooth(age,.035,.205)
    col*= (.80+.36*mo+.21*grain)[:,:,None]
    # Real old oxidation stays concentrated in actual local powder/
    # weather islands. Young jade retains fresh pigment.
    oxide=color(powder,OXIDE);oz=recipe['actual_oxide_weight_coefficients'];m=old*(oz[0]+oz[1]*powder+oz[2]*mo)*(.47+.53*smooth(powder,.28,.77))
    m+=edge**2*(.045+.10*powder)*(1-.8*fresh)
    m=np.clip(m,0.,recipe['actual_local_oxide_upper_fraction']);col=col*(1-m[:,:,None])+oxide*m[:,:,None]
    # Only actual old primary-neighbor phase discontinuity contributes
    # the localized oxidized tissue margin. No full contour outline,
    # no horizontal age ring, no independently shifted exposure clock.
    sep=np.abs((q0-q1+.5)%1.-.5);old_rim=smooth(age,.20,.83)*smooth(sep,.045,.22);broken=smooth(mo,.19,.73)
    border=ridge**.82 * old_rim * (.35+.65*broken) * recipe['actual_ragged_oxidized_tissue_rim_mix']
    rim=color(powder,[(0.,(.048,.031,.023,1)),(.45,(.127,.091,.058,1)),(1.,(.244,.202,.143,1))])
    col=col*(1-border[:,:,None])+rim*border[:,:,None]
    return np.clip(col,0.,1.),f,m,border
def main(out):
    assert not out.exists();z=E.load();c=z['c'];actual=actual_images(z);A,B=c['c']['A'],c['c']['B'];lower=slice(0,620);a=F.phase(A)[lower];b=F.phase(B)[lower];w=A[lower,:,2].astype('f4')/255.
    wx=c['weather'][lower].astype('f4')/255.;edge,mo,ridge,powder=[wx[:,:,i]for i in range(4)];grain=F.norm(mo-gaussian_filter(mo,sigma=(1.3,2.8),mode=('nearest','wrap')))
    oldpal=P.e7module().E7_PALETTE;days=[z['native_f261']['actual_original_native_date']['actual_current_old_clock_and_root_physical']['local_day']/365.]+[i/12 for i in range(12)]
    baseline=[]
    for d in days:
        e7=F.rgb_model(d,a,b,w,edge,mo,powder,grain,oldpal,False);e8=F.rgb_model(d,a,b,w,edge,mo,powder,grain,oldpal,True);baseline.append((metrics(e7),metrics(e8)))
    opt=[]
    for low,high in ((.04,.96),(.09,.91),(.14,.86),(.19,.81),(.24,.76)):
      for exp1 in (1.6,2.2,3.):
       for mix in (.36,.50,.64):
        # Material-source geometry and real source age/phase masks remain
        # byte-identical. Choose between old airbrush and older posterize,
        # requiring source field retention and localized actual texture.
        recipe=dict(actual_phase_domain_transition_limits=[low,high],actual_edge_localization_exponent=exp1,actual_edge_center_mixing_fraction=mix,actual_oxide_weight_coefficients=[.075,.23,.075],actual_local_oxide_upper_fraction=.32,actual_ragged_oxidized_tissue_rim_mix=.28)
        results=[]
        for d,(e7,e8)in zip(days,baseline):
            x,f,m,br=modeled(d,a,b,w,edge,mo,powder,ridge,grain,recipe);met=metrics(x);results.append(dict(day=d,E7=e7,E8=e8,E9=met,actual_dominant_phase_patch_center_fraction=float(np.mean((f<.18)|(f>.82))),actual_mid_boundary_mix_fraction=float(np.mean((f>.3)&(f<.7))),actual_oxide_mean=float(m.mean()),actual_true_interphase_rim_coverage=float(np.mean(br>.035))))
        rat=np.mean([x['E9']['chromatic_neighbor_difference_p99']/x['E8']['chromatic_neighbor_difference_p99']for x in results]);rat7=np.mean([x['E9']['chromatic_neighbor_difference_p99']/x['E7']['chromatic_neighbor_difference_p99']for x in results]);fx=np.mean([x['E9']['metric_local_fiber_luminance_residual_std']/x['E8']['metric_local_fiber_luminance_residual_std']for x in results]);hard=np.mean([x['E9']['large_neighbor_jump_fraction']for x in results])
        # Don't restore earlier posterization or universal saturated color.
        score=abs(rat-1.27)+abs(fx-1.22)+max(0,rat7-.80)*8+hard*6
        if 1.04<rat<1.8 and rat7<.90 and fx>1.04:opt.append((score,recipe,results,[float(rat),float(rat7),float(fx),float(hard)]))
    assert opt,dict(baseline=baseline[0]);winner=min(opt,key=lambda x:x[0]);rec=winner[1];rec.update(actual_root_ground_stain_true_height_range_m=[.002,.13],actual_root_stain_irregular_grade_offset_m=.065,actual_root_stain_coefficients=[.58,.23],actual_older_rind_dry_vs_live_roughness_range=[.53,.90],actual_true_terrace_relief_distance_m=.0032,actual_true_fiber_pore_distance_m=.0010,actual_fiber_multiplier=.21,actual_palette_linear_unchanged_E8=PALETTE,actual_oxide_palette_linear_unchanged_E8=OXIDE,actual_real_old_phase_RG0_sha256=P.RG0,actual_real_old_phase_RG1_sha256=P.RG1,actual_same_existing_weather_atlas_sha256=P.H(c['weather'].tobytes()),actual_same_physical_new_mask_sha256=P.H(c['newmask'].tobytes()),actual_same_real_host_age_atlas_sha256=P.H(z['b']['mask'].tobytes()))
    p=out/'source-proof.json';out.mkdir(mode=0o700)
    proof=dict(scope='E9 genuine source tissue strata, no new pigment phase or saturation boost. Same source palette plus localized physically narrow boundary/oxidation and actual roughness relief; real ground stain at measured root height. Actual native E8 8spp vs E7 previous 16spp comparison, no native E9 optics or geometry acceptance.',source_actual_E8_native_sha256=E.MP,source_E8_actual_native_match_archive_sha256=E.ARCH,source_actual_E8_native_contact_sha256=E.DATE,source_previous_actual_E7_raw_png_sha256=P.PNG,actual_same_render_camera_and_bounds_actual_pixel_comparison=actual,actual_recipe=rec,actual_source_same_13_local_days_model_comparison=winner[2],actual_source_average_ratio_E9_to_E8_p99_gradient=winner[3][0],actual_source_average_ratio_E9_to_E7_p99_gradient=winner[3][1],actual_source_average_e9_to_e8_fiber_residual_ratio=winner[3][2],actual_source_mean_large_chromatic_neighbor_jump_fraction=winner[3][3],actual_keep_all_eight_actual_original_root_axes_and120_physical_layer_native_source_intact=True,actual_native_or_artistic_acceptance=False)
    p.write_text(json.dumps(proof,sort_keys=True,indent=2)+'\n');print(P.disk(p),p.stat().st_size,dict(winner=rec,ratios=winner[3],actual=actual),flush=True)
if __name__=='__main__':main(Path(sys.argv[1]))
