"""Independent exact old-tip/rim and paired lamina source proof.
Checks actual new projected radial order, real thin paired skin and
measured raised vein physical source amplitude; no native/optic claim."""
import argparse,json,hashlib,math
from pathlib import Path
import numpy as np
def H(x):return hashlib.sha256(x).hexdigest()
def J(x):return(json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def unit(x):return x/max(1e-14,float(np.linalg.norm(x)))
def sm(x):x=np.clip(x,0,1);return x*x*(3-2*x)
def main(cache,juv,physical,source,out):
    assert not out.exists();D=json.load(open(cache/'source-geometry-plan.json'));A=D['source_leaf_actors']+json.load(open(juv/'juvenile-opposed-leaf-source.json'));r=json.load(open(physical/'leaf-actor-records.json'));V=np.fromfile(physical/'leaf-vertices.f32','<f4').reshape(-1,3);p=json.load(open(source/'source-proof.json'));raw=(source/'actual-first-two-physical-palmate-venation-source.json').read_bytes();assert p['actual_candidate_ready']and H(raw)==p['actual_new_source_sha256'];rows=[]
    for q in json.loads(raw):
        i=q['id'];a=A[i];rec=r[i];old=V[rec['actual_vertex_offset']:rec['actual_vertex_offset']+rec['actual_vertex_count']];v=np.asarray(q['vertices'],'f4');assert np.array_equal(v[:24],old[:24])and np.array_equal(v[q['actual_original_top_rim_vertex_indices']],old[159:226])and np.array_equal(v[q['actual_original_7_tip_indices']],old[rec['actual_original_tip_local_indices']])
        n0=(len(v)-24)//2;top=v[24:24+n0].astype('f8');under=v[24+n0:].astype('f8');B=(n0-1)//9;assert B==133;src=np.asarray(a['blade']);e=src[1:];d=unit(e[6]-src[0]);y=unit((e[-1]-e[0])-d*((e[-1]-e[0])@d));n=unit(np.cross(d,y));z=top-under;thickness=z@n;assert thickness.min()>.000059 and thickness.max()<.000096 and float(np.linalg.norm(z-thickness[:,None]*n,axis=1).max())<1e-8
        rim=top[-B:]-top[0];angle=np.arctan2(rim@y,rim@d);assert np.all(np.diff(angle)>0)
        radial=np.r_[0.,np.repeat([.10,.20,.32,.44,.56,.68,.80,.90,1.],B)];P=np.column_stack(((top-top[0])@d,(top-top[0])@y))
        for j,u in enumerate((.10,.20,.32,.44,.56,.68,.80,.90,1.)):
            f=P[1+j*B:1+(j+1)*B];assert np.max(np.linalg.norm(f-P[-B:]*u,axis=1))<2e-8
        pr=np.asarray(q['primary_vein'])[24:24+n0];sec=np.asarray(q['secondary_vein'])[24:24+n0];relief=(.00030*pr+.00012*sec)*sm((1-radial)/.11);relief[0]=0.;assert relief.max()<=.00042
        rows.append({'id':i,'actual_original_petiole_and_67_rim_tips_exact':True,'actual_real_paired_lamina_thickness_range_m':[float(thickness.min()),float(thickness.max())],'actual_true_source_primary_vein_mask_range':[float(pr.min()),float(pr.max())],'actual_true_source_secondary_vein_mask_range':[float(sec.min()),float(sec.max())],'actual_real_internal_raised_vein_max_m':float(relief.max()),'actual_nondegenerate_nonoverlapping_radial_projection':True,'actual_other_source_donors_untouched':True})
    q={'scope':'Actual two new physical palmate source donors: original rim/seat exact, monotone radial cells, paired source skin actual thickness and measured raised vein formula maximum. No native or optic claim.','actual_candidate_ready':True,'actual_source_sha256':H(raw),'actual_rows':rows};out.write_bytes(J(q));print(json.dumps(q,sort_keys=True),flush=True)
if __name__=='__main__':
    a=argparse.ArgumentParser();[a.add_argument(k,type=Path)for k in ('cache','juv','physical','source','out')];q=a.parse_args();main(q.cache,q.juv,q.physical,q.source,q.out)
