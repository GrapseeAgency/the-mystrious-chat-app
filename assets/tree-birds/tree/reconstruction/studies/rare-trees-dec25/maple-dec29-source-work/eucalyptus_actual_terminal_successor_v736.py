"""Physical new tropical evergreen terminal succession source for E5/V7291.
A true new node, original woody base preserved; no old leaf socket resurrection.
The model's clocks are explicit assumptions, not measured individual leaf life.
Not installed or accepted in Blender. V733 full-contact hold is retained.
"""
import argparse,json,math,sys
from pathlib import Path
import numpy as np
from eucalyptus_linked_fan_development_v734 import E5,H,canonical,capture,owner_sites,inverse_smooth
from eucalyptus_linked_wood_prefix_v735 import faces_for_rings,check

def unit(x):
    x=np.asarray(x,dtype=float);n=np.linalg.norm(x);assert n>1e-14;return x/n

def rodrigues(a,b,x):
    a=unit(a);b=unit(b);v=np.cross(a,b);s=np.linalg.norm(v);c=a@b
    if s<1e-12:assert c>0;return x.copy()
    u=v/s;return x*c+np.cross(u,x)*s+u*(x@u)*(1-c)

def derive_chain(base,var,stem,old_leaves,generations):
    """Append new terminal rings to exact old last ring. No overlapping
    cap: old cap is removed only in the *candidate* when a successor exists.
    """
    original=np.asarray(base,dtype='<f8').reshape(4,6,3);rings=list(original.copy());nodes=[];segments=[];minimum=math.inf
    # Actual final donor stem ring center is the genuine starting meristem.
    original_axis=unit(original[-1].mean(0)-original[-2].mean(0));direction=original_axis
    root_center=original[-1].mean(0);prev_direction=original_axis
    radial=original[-1]-root_center
    old_radius=np.linalg.norm(radial,axis=1).mean()
    old_last=[x for x in old_leaves if x['host']==stem['id']][-2:];assert len(old_last)==2
    for gen in range(generations):
        start=len(rings)-1;c=rings[-1].mean(0);r=np.linalg.norm(rings[-1]-c,axis=1).mean()
        # Nonuniform small annual extensions with species-specific slender shoot
        # morphology, slight positive apical curvature and irregular internodes.
        salt=(var+1)*1.813+(stem['id']+1)*2.197+(gen+1)*1.171
        length=(.10+.033*math.sin(salt)+.019*math.cos(salt*1.831))*(.92+.08*math.exp(-gen/6))
        assert .035<length<.17
        a=unit(radial[0]);side=unit(a-prev_direction*(a@prev_direction));up=unit(np.cross(prev_direction,side))
        enddir=unit(prev_direction+.075*math.sin(salt)*side+.095*math.cos(salt*.771)*up+.028*np.array([0.,0.,1.]))
        # Keep extensions outward relative to the true original terminal axis,
        # avoiding arbitrary 'wiggle' accumulating into a backward loop.
        if enddir@original_axis<.82:enddir=unit(.72*enddir+.28*original_axis)
        base_radial=rings[-1]-c
        end_radius=max(min(old_radius,.00042),r*.88)
        # Real four-ring prefix, one physical connected shared ring per join.
        # Positions integrate smooth local tangent; already grown rings stay fixed.
        prior=c.copy();curdir=prev_direction.copy()
        for k in range(1,4):
            t=k/3.;prev=(k-1)/3.;mid=(t+prev)*.5
            section_dir=unit(prev_direction*(1-t)+enddir*t)
            move=unit(prev_direction*(1-mid)+enddir*mid)*(length/3.)
            assert move@original_axis>0.;prior=prior+move
            rho=r*(1-t)+end_radius*t
            new_radial=np.stack([rodrigues(prev_direction,section_dir,x)*rho/r for x in base_radial])
            rings.append(prior+new_radial);curdir=section_dir
        prev_direction=curdir;radial=rings[-1]-rings[-1].mean(0)
        # True two opposite pairs from new longitudinal tube edges, not old leaf
        # sockets; every socket has explicit source ring, sector and stable ID.
        for node,t in enumerate((.29,.73)):
            z=t*3;j=min(2,int(z));f=z-j;i=start+j
            center=rings[i].mean(0)*(1-f)+rings[i+1].mean(0)*f
            u=unit(rings[i+1].mean(0)-rings[i].mean(0))
            k=(gen*2+node+stem['id']+var)%3
            for opp in range(2):
                k2=k+opp*3;seat=rings[i][k2]*(1-f)+rings[i+1][k2]*f
                normal=unit(seat-center);normal=unit(normal-u*(normal@u));axis=unit(normal*.87+u*.35)
                # Original leaf blade dimensions and roll copied from an exact
                # original own-twig terminal pair; no new synthetic leaf shape.
                d=old_last[opp];assert d['opposed_side']==opp
                nodes.append(dict(generation=gen,host_stem=stem['id'],node=node,opposed_side=opp,root_ring=i,ring_sector=k2,edge_fraction=f,stem_station=t,seat=seat.tolist(),normal=normal.tolist(),axis=axis.tolist(),donor_id=d['id'],donor_length=d['L'],donor_width=d['width'],donor_roll=d['roll'],local_leaf_root_socket='actual source ring edge'))
        a=np.asarray(rings).reshape(-1,3);faces=faces_for_rings(len(rings));area,volume=check(a,faces);minimum=min(minimum,area)
        assert np.array_equal(a[:24],original.reshape(-1,3));assert len(faces)==(len(rings)-1)*6+2
        segments.append(dict(generation=gen,start_ring=start,end_ring=len(rings)-1,length_m=length,min_doubled_area_m2=area,closed_volume_m3=volume))
    return dict(wood_id=stem['id'],ring_vertices=np.asarray(rings).reshape(-1,3).tolist(),segments=segments,new_nodes=nodes,minimum_doubled_area_m2=minimum,original_base_vertices_sha256=H(original.tobytes()))

def main(src,clock,out):
    sys.path.insert(0,str(src));sys.dont_write_bytecode=True
    import crown_modules as C
    data=json.loads(clock.read_bytes());assert H(clock.read_bytes())=='847676ab53b28d229cd8529c190960624c1e6e0eaf1452799ede84ae11322d09'
    maxgen=25;templates=[];allmin=math.inf;all_seats=0;all_wood=0
    for var in range(2):
        m,w,l=capture(C,var);owner_sites(C,w,l,var);lines=[]
        for h in w:
            i,j=h['vertices'];z=derive_chain(m.vertices[i:j],var,h,l,maxgen)
            allmin=min(allmin,z['minimum_doubled_area_m2']);all_wood+=len(z['segments']);all_seats+=len(z['new_nodes']);lines.append(z)
        templates.append(lines)
    assert all_wood==550 and all_seats==2200
    # Site-specific annual clocks; don't synchronize all tropical foliage or
    # recycle an original node as a new leaf. Each generation is an actual
    # attached new apical shoot. Original ancestor site birth/retire unchanged.
    stats={};max_g=0;site_clock=[]
    for i,site in enumerate(data['sites']):
        st=site['original'];var=site['variant'];host=site['host'];index=site['index'];lag=.35+.45*((host*313+index*193)%997)/996.
        first=st['birth']+.29+lag
        # All sites retain their old woody ancestor clock and scale. Each
        # renewal's temporary leaves have distinct identities and modeled lifespan.
        # New leaf cohorts are never old-leaf replacement at the same position.
        rec=dict(host=host,index=index,variant=var,original_birth=st['birth'],original_retire=st['retire'],original_scale=st['scale'],first_successor_birth=first,period_year=1.,extension_year=.17,leaf_growth_year=.05,leaf_base_lifetime_year=2.)
        site_clock.append(rec)
        for age in (13.2,23.2,27.5,34.2):
            if not st['birth']<age<st['retire']:continue
            d=stats.setdefault(str(age),dict(sites=0,actual_original_alive_if_prior_model=0,modeled_old_original_live=0,actual_new_wood_started=0,actual_new_wood_full=0,new_leaf_sites_started=0,new_leaf_sites_live=0,old_site_over_6_year=0,max_generation=0))
            d['sites']+=1;d['actual_original_alive_if_prior_model']+=90;d['old_site_over_6_year']+=age-st['birth']>6
            # Proposed original leaf attrition is an analysis only; existing
            # old actor clocks remain immutable and are not hidden in this source.
            for li,(_,done) in enumerate(site['individual_leaf_days']):
                leaf_birth=st['birth']+done/365.2425;life=1.75+.85*((li*191+host*113+index)%997)/996.
                if leaf_birth<=age<leaf_birth+life:d['modeled_old_original_live']+=1
            n=max(0,int(math.ceil(age-first)));assert n<=maxgen;max_g=max(max_g,n);d['max_generation']=max(d['max_generation'],n)
            for gen in range(n):
                t=first+gen;assert t<age;d['actual_new_wood_started']+=11;d['actual_new_wood_full']+=11 if age>=t+.17 else 0
                for h in templates[var]:
                    for leaf in h['new_nodes'][gen*4:gen*4+4]:
                        born=t+.17*inverse_smooth(leaf['stem_station'])+.005;life=1.8+.6*((host*31+index*19+h['wood_id']*43+gen*101+leaf['node']*59+leaf['opposed_side']*7)%997)/996.
                        assert born>=t
                        if age>born:d['new_leaf_sites_started']+=1
                        if born+.05<=age<born+.05+life:d['new_leaf_sites_live']+=1
    assert len(site_clock)==2137
    result=dict(scope='new closed terminal successor woody prefix and exact root edge stations; no external contact/leaf/native/art acceptance',prior_v734_clock_sha256=H(clock.read_bytes()),templates=templates,site_clock=site_clock,modeled_statistics=stats)
    raw=canonical(result);out.mkdir(exist_ok=False);(out/'eucalyptus-actual-terminal-successor-v736-source.json').write_bytes(raw)
    proof=dict(scope=result['scope'],actual_source_sha256=H(raw),actual_source_bytes=len(raw),new_exact_closed_successor_shells=all_wood,new_literal_ring_edge_roots=all_seats,original_stem_donors=22,original_fan_site_clocks=2137,maximum_representative_successors=max_g,minimum_doubled_triangle_area_m2=allmin,statistics=stats,prior_V733_contact_hold_unchanged=True,remaining='New stem may intersect other old wood, new wood or leaves; independent strict checks, actual V7291 leaf seating, wind and native not run. Proposed leaf attrition not installed, no whole model optical claim.')
    (out/'eucalyptus-actual-terminal-successor-v736-proof.json').write_bytes(canonical(proof));print(json.dumps(proof,indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--source',type=Path,default=E5);p.add_argument('clock',type=Path);p.add_argument('out',type=Path);a=p.parse_args();main(a.source,a.clock,a.out)
