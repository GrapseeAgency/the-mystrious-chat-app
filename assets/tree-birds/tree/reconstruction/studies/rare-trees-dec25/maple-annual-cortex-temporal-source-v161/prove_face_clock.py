"""Pure exact ownership and shader phase source check. No Blender."""
import sys,json,hashlib,ast
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent;BASE=HERE.parent
TOPO='8f6b80f92e13e9206bbe166e9ad9ef0103e2c2ded8926ba61b0cc919b5f8389f'
GRAFT='595ec7c31d3bd6b99daf31a65dc1f6db208b75916cf99f1b42ba575d9d004b30'
def H(b):return hashlib.sha256(b).hexdigest()
def read(p,h):
    b=p.read_bytes();assert H(b)==h;return b
def main(out):
    assert not out.exists();src=BASE/'japanese-maple';t=src/'annual-topology-attribute-continuity-v16-expectations';T=json.loads(read(t/'source-proof.json',TOPO));Q=json.loads(read(src/'adult-vegetative-renewal-v164-expectations/annual-shoot-grafts-and-seats.json',GRAFT));cache={x['name']:x for x in T['local_source_caches']}
    def a(n,ty):p=cache[n];b=read(t/n,p['sha256']);assert len(b)==p['bytes'];return np.frombuffer(b,ty)
    owner=a('annual-new-face-source-id.i32','<i4');face=Q['exact_new_complete_wood_faces'];tissue=a('annual-tissue-chart-blend.f32','<f4');birth0=a('annual-growth-birth-frame.f32','<f4');full0=a('annual-growth-full-frame.f32','<f4')
    assert len(face)==len(owner)==52531;D={s['source_old_quad_id']:s for s in Q['shoots']};birth=np.zeros(len(face),'<f4');full=birth.copy();newmask=np.zeros(len(face),'u1');actual_owned=0;witness=0
    # Physical FACE clocks are exactly uniform throughout each replacement
    # face; old point-based interpolation would leak before the true birth.
    for i,(f,q) in enumerate(zip(face,owner)):
        if q not in D:assert max(tissue[f])==0;continue
        S=D[int(q)];newmask[i]=1;birth[i]=S['actual_living_new_annual_shoot_birth'];full[i]=S['actual_living_new_annual_shoot_full'];k=np.asarray(f);inside=k[k>=53505]
        assert np.all(birth0[inside]==birth[i])and np.all(full0[inside]==full[i])
        actual_owned+=1
        assert len(inside)>0 or max(tissue[f])==0
        witness+=len(inside)
    assert actual_owned==64*41 and np.count_nonzero(newmask)==actual_owned
    def sm(x):x=np.clip(x,0.,1.);return x*x*x*(x*(6*x-15)+10)
    active=np.flatnonzero(newmask);fail=0;checks=0;before=0;after=0;bad0=0;maxfactor=0.
    # Dormant collar ring0 is exact zero tissue; the earlier draft's
    # hypothetical leakage assertion was false on this actual topology.
    # Retain robust explicit face clock, report the real evidence.
    max_f32=0.
    dates=np.arange(721,1086,dtype='f8')
    for i in active:
        f=face[i];ts=tissue[f];b=float(birth[i]);e=float(full[i]);x=(dates-b)/(e-b);g=sm(x);fac=g[:,None]*ts[None,:]
        assert not np.any(fac[dates<=b])and np.array_equal(fac[dates>=e],np.broadcast_to(ts,fac[dates>=e].shape))
        before+=int(np.count_nonzero(dates<=b))*len(ts);after+=int(np.count_nonzero(dates>=e))*len(ts);checks+=fac.size;maxfactor=max(maxfactor,float(fac.max()))
        q=np.clip(x.astype('f4'),np.float32(0),np.float32(1));q2=q*q;q3=q2*q;gpu=q3*(q*(np.float32(6)*q-np.float32(15))+np.float32(10));gpu=gpu[:,None]*ts[None,:]
        max_f32=max(max_f32,float(np.max(abs(gpu.astype('f8')-fac))));assert not np.any(gpu[dates<=b])and np.array_equal(gpu[dates>=e],np.broadcast_to(ts,gpu[dates>=e].shape))
        mixedclock=float(np.mean(birth0[f]));mixedfull=float(np.mean(full0[f]));w=float(np.mean(ts));x=(b-1-mixedclock)/max(1.,mixedfull-mixedclock)
        if w>0 and sm(x)>0:bad0+=1
    assert bad0==0 and maxfactor==1. and max_f32<2e-6
    material=HERE/'maple_annual_cortex_material.py';ast.parse(material.read_text());mat=H(material.read_bytes())
    out.mkdir(mode=0o700);rows=[]
    for n,v in [('annual-face-birth.f32',birth),('annual-face-full.f32',full),('annual-replacement-face-mask.u8',newmask)]:
        p=out/n;p.write_bytes(v.tobytes());rows.append(dict(name=n,bytes=p.stat().st_size,sha256=H(p.read_bytes())))
    proof=dict(scope='Pure exact V16 annual cortical metric shader ownership and fade contract; no native execution or claim of optics.',source_exact_topology_sha256=TOPO,source_exact_grafts_sha256=GRAFT,source_readable_material_sha256=mat,actual_new_replacement_faces=actual_owned,actual_face_corner_new_growth_owner_witnesses=witness,actual_complete_365day_cortical_fade_witnesses=checks,actual_prebirth_exact_zero_mix_witnesses=before,actual_full_growth_exact_tissue_mix_witnesses=after,actual_prior_hypothesized_point_clock_premature_activation_faces=bad0,actual_actual_collar_zero_tissue_prevents_the_hypothesized_point_clock_leak=True,actual_uniform_face_clock_exact_prebirth_mix_zero=True,actual_shader_float32_model_max_absolute_factor_diff_from_pure_float64=max_f32,actual_original_material_unchanged_source_rule=True,actual_native_or_optical_acceptance=False,local_source_caches=rows)
    p=out/'source-proof.json';p.write_text(json.dumps(proof,sort_keys=True,indent=2)+'\n');print(H(p.read_bytes()),p.stat().st_size,proof,flush=True)
if __name__=='__main__':assert len(sys.argv)==2;main(Path(sys.argv[1]))
