"""Cohesive shade-loam from existing actual V1752 habitat, no new actors,
no position or grade changes. Source particle density and actual terrain
depression yield coherent damp organic/mineral contexts, while isolated
pale/green grains blend into damp soil instead of artificial confetti."""
import argparse,json,hashlib
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter
from derive_maple_v175_actual_seedling_microhabitat import actual_soil
def H(x):return hashlib.sha256(x).hexdigest()
def J(x):return(json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def sm(x,a,b):u=np.clip((x-a)/(b-a),0,1);return u*u*(3.-2*u)
def luma(rgb):return np.asarray(rgb)@np.array([.2126,.7152,.0722])
def main(hab,out):
    assert not out.exists();p=json.load(open(hab/'source-proof.json'));raw=(hab/'actual-seedling-microhabitat-source.json').read_bytes();assert p['actual_candidate_ready']and H(raw)==p['actual_microhabitat_source_sha256'];rows=json.loads(raw);assert len(rows)==920
    N=256;span=.48;axis=np.linspace(-span/2,span/2,N,endpoint=True);X,Y=np.meshgrid(axis,axis);xy=np.column_stack((X.ravel(),Y.ravel()));z=actual_soil(xy).reshape(N,N);step=span/(N-1)
    # Actual local grade depression across a ~19mm physical radius.
    lower=gaussian_filter(z,sigma=10.,mode='nearest')-z;scale=max(1e-7,float(np.percentile(abs(lower),90)));moist=sm(lower/scale,-.22,.66)
    fields=np.zeros((3,N,N),'f8')
    # Actual existing physical actor distribution, not newly generated
    # texture random noise; coherent catchments arise from local material
    # context and actual terrain. All actor raw source geometry stays exact.
    for r in rows:
        x,y,zz=r['actual_local_ground_seat_m'];v=np.asarray(r['actual_vertices']);radius=float(np.max(np.linalg.norm(v[:,:2]-np.array([x,y]),axis=1)));k=r['kind'];sigma=(.006 if k==0 else .012 if k==1 else .015)+radius*.40;ix=int(np.searchsorted(axis,x));iy=int(np.searchsorted(axis,y));R=int(np.ceil(3*sigma/step));sx=slice(max(0,ix-R),min(N,ix+R+1));sy=slice(max(0,iy-R),min(N,iy+R+1));d=((X[sy,sx]-x)**2+(Y[sy,sx]-y)**2)/(2*sigma*sigma);fields[k,sy,sx]+=np.exp(-d)*min(1.5,.65+radius/.003)
    mineral=sm(fields[0],.45,3.0);organic=sm(fields[1]+fields[2]*.85,.35,2.8);moss=sm(fields[2],.35,1.80)
    moisture=sm(.57*moist+.32*organic+.11*moss,.18,.83)
    # Blend local matte brown loam and leaf humus only where supported by
    # original physical organic clusters. Moisture tracks actual grade.
    texture=np.rint(np.stack((moisture,organic,mineral,moss),axis=-1)*255).astype('u1')
    def sample(x,y):
        i=np.clip(np.searchsorted(axis,x)-1,0,N-2);j=np.clip(np.searchsorted(axis,y)-1,0,N-2);u=(x-axis[i])/step;v=(y-axis[j])/step
        return (texture[j,i]*(1-u)*(1-v)+texture[j,i+1]*u*(1-v)+texture[j+1,i]*(1-u)*v+texture[j+1,i+1]*u*v)/255.
    result=[];metrics=[]
    for r in rows:
        x,y,_=r['actual_local_ground_seat_m'];m,o,s,g=sample(x,y);old=np.asarray(r['actual_material_rgb']);k=r['kind'];soil=(1-m)*np.array([.096,.066,.038])+m*np.array([.050,.036,.022]);soil=soil*(1-.18*o)
        # Preserve brighter mineral only within real mineral-rich cluster;
        # isolated greens become damp moss browns only when existing local
        # physical moss support is weak. No added fake shade layer.
        if k==0:mix=.18+.37*s
        elif k==1:mix=.22+.32*o
        else:mix=.15+.46*g
        new=soil*(1-mix)+old*mix;rough=float(.89+.06*m-.04*s);assert np.all(new>=0)and np.all(new<=old+.03)
        result.append({'id':r['id'],'actual_original_kind':k,'actual_original_rgb':old.tolist(),'actual_new_coherent_rgb':new.tolist(),'actual_local_damp':float(m),'actual_local_organic':float(o),'actual_local_mineral':float(s),'actual_local_moss_cluster':float(g),'actual_roughness':rough,'actual_original_geometry_and_burial_clock_sha256':H(J({q:r[q]for q in ('actual_vertices','actual_faces','actual_burial_start_age','actual_burial_end_age','actual_burial_depth_m')}))})
        metrics.append((k,abs(float(luma(old)-luma(soil))),abs(float(luma(new)-luma(soil))),mix))
    assert [x['id']for x in result]==list(range(920));M=np.asarray(metrics);assert np.all(M[:,2]<=M[:,1]+1e-12)
    out.mkdir(mode=0o700);a=J(result);b=texture.tobytes();(out/'actual-existing-actor-coherent-loam-material-source.json').write_bytes(a);(out/'actual-source-local-coherent-loam-field.raw').write_bytes(b)
    fact={'scope':'Actual existing 920 physical microhabitat actor exact geometry and burial clocks, no extra particles or moving root/soil. Actual local grade depression and original mineral/organic density define coherent soil moisture/organic field and lower isolated particle optical contrast. Source only, no native or art acceptance.','actual_candidate_ready':True,'actual_parent_microhabitat_geometry_sha256':H(raw),'actual_parent_microhabitat_proof_sha256':H((hab/'source-proof.json').read_bytes()),'actual_existing_actor_count':len(rows),'actual_no_new_actor_or_geometry':True,'actual_original_terrain_grade_unchanged':True,'actual_particle_material_source_sha256':H(a),'actual_packed_local_field_source_sha256':H(b),'actual_field_size':[N,N],'actual_field_span_m':span,'actual_local_field_metres_per_texel':step,'actual_mean_old_particle_contrast_to_damp_loam':float(M[:,1].mean()),'actual_mean_new_particle_contrast_to_damp_loam':float(M[:,2].mean()),'actual_categories':[{'kind':k,'count':int((M[:,0]==k).sum()),'actual_old_mean_contrast':float(M[M[:,0]==k,1].mean()),'actual_new_mean_contrast':float(M[M[:,0]==k,2].mean())}for k in (0,1,2)]}
    (out/'source-proof.json').write_bytes(J(fact));print(json.dumps(fact,sort_keys=True),flush=True)
if __name__=='__main__':
    a=argparse.ArgumentParser();[a.add_argument(k,type=Path)for k in ('hab','out')];q=a.parse_args();main(q.hab,q.out)
