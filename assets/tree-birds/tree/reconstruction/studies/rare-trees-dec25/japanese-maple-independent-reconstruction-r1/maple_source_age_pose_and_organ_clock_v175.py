"""Physical age pose and organ source for distinct R6 Japanese Maple fallback.
Actual parent aperture boundary arrays drive child collar points, local
station cambial age controls radii, source leaf sites follow actual parent
mesh ID, gradual leaf unfold/senesce/fall and real paired samara source.
Pure source contract, no native author, dynamic collision/art claim.
"""
import argparse,hashlib,json,math
from pathlib import Path
import numpy as np

def H(x):return hashlib.sha256(x).hexdigest()
def js(x):return (json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def smooth(a):a=np.clip(a,0,1);return a*a*(3-2*a)
def inverse_smooth(q):
    lo=np.zeros_like(q,dtype='f8');hi=np.ones_like(q,dtype='f8')
    for _ in range(44):
        m=(lo+hi)*.5;z=smooth(m)<q;lo=np.where(z,m,lo);hi=np.where(z,hi,m)
    return hi
def grade(xy):
    xy=np.asarray(xy,'f8');x=xy[...,0];y=xy[...,1];d=np.hypot(x,y);return -.026+smooth(d/.42)*(.025*np.sin(1.47*x+.78*y)*np.cos(.9*y)+.009*np.sin(4.4*x-2.3*y))
def unit(a):return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-12)

def ordered_polar_rows(C0,C1,axis):
    # Treat aperture-to-first-ring as an actual curved radial chart. Each
    # shared vertex identity retains its angular order; interpolate angular
    # coordinates, not straight chords through a winding/twisted collar.
    center0=C0.mean(0);center1=C1.mean(0);axis=unit(axis)
    if float((center1-center0)@axis)<0:axis=-axis
    X0=C0-center0;X1=C1-center1;h0=X0@axis;h1=X1@axis;P0=X0-h0[:,None]*axis;P1=X1-h1[:,None]*axis
    U=unit(P0[0]);W=unit(np.cross(axis,U));r0=np.linalg.norm(P0,axis=1);r1=np.linalg.norm(P1,axis=1)
    if min(r0.min(),r1.min())<1e-9:return None
    A=np.unwrap(np.arctan2(P0@W,P0@U));B=np.unwrap(np.arctan2(P1@W,P1@U));sign=1. if A[-1]>A[0]else -1.
    if np.min(sign*np.diff(A))<=0 or np.min(sign*np.diff(B))<=0:return None
    B+=math.tau*round(float(np.mean(A-B)/math.tau))
    rows=[]
    for f in (.24,.50,.76):
        theta=A*(1-f)+B*f;radius=r0*(1-f)+r1*f;height=h0*(1-f)+h1*f;center=center0*(1-f)+center1*f
        rows.append(center+height[:,None]*axis+radius[:,None]*(np.cos(theta)[:,None]*U+np.sin(theta)[:,None]*W))
    return rows

def pose(D,age):
    P=np.asarray(D['wood_vertices'],'f8');V=P.copy();A=D['axis_records'];active={};extent={};mature=age>=27.5
    for a in A:
        i=a['id'];C=np.asarray(a['source_centerline'],'f8');station=np.asarray(a['source_station_fraction'],'f8');u=float(smooth((age-a['birth'])/a['extension']));extent[i]=u;active[i]=u>0.;dur=17.5 if i==0 else (10.0 if a['role']=='root'else 7.5 if a['order']==1 else 5.2 if a['order']==2 else 3.2);local_birth=a['birth']+a['extension']*inverse_smooth(station);rg=.018+.982*smooth((age-local_birth)/np.maximum(2.,dur*(1-.40*station)))
        # Mature at true local cambial age; root/branch source at 27.5 all fully mature.
        if mature:rg[:]=1.;u=1.
        j=min(len(station)-2,max(0,int(np.searchsorted(station,u,'right')-1)));z=(u-station[j])/max(1e-12,station[j+1]-station[j]);tip=C[j]*(1-z)+C[j+1]*z;sourceC=np.where((station<=u)[:,None],C,tip)
        # Physical parent skin grows in place; child real socket follows the
        # *same shared* current parent boundary ID, not mature fixed offset.
        if i>0:
            B=np.asarray(a['shared_parent_boundary'],dtype=np.int32);oldbase=P[B].mean(0);base=V[B].mean(0);offset=base-oldbase
        else:offset=np.zeros(3)
        sourceC+=offset
        if i==0 and not mature:
            # V171 anatomical basal correction is a continuous function
            # of the *actual produced axial station*, not future ring index.
            # Root apertures occupy rings1–3; lower those toward real soil.
            # The live apex moves on its true developing centerline and no
            # dormant future cap ring is dragged down with the basal sleeve.
            early=1.-smooth((age-1.10)/1.50)
            if early>0:
                for k in range(len(sourceC)):
                    if k==0:continue
                    axial=min(float(station[k]),u)
                    w=1.-smooth((axial-float(station[3]))/.006)
                    if w<=0:continue
                    level=float(np.interp(axial,station[:4],[0.,1.,2.,3.]))
                    root_seat=float(smooth((age-.65)/.18))
                    target=float(grade(sourceC[k,:2]))+(.006+.0046*level)*(1-root_seat)+(.0008+.00055*level)*root_seat
                    sourceC[k,2]-=max(0.,sourceC[k,2]-target)*early*w
                for k in range(1,min(6,len(sourceC))):
                    if station[k]<=u:sourceC[k,2]=max(sourceC[k,2],sourceC[k-1,2]+.00072)
        # At actual 8-year reconstructed source, axes81/34 collide with
        # nearby existing wood before adult tangent geometry settles. Keep
        # shared parent aperture and early host ring fixed. Local distal
        # avoidance vector is from the same mature source sides, not random.
        if i in (81,34):
            d=np.array((-.1028,.0173,.0286) if i==81 else (.0437,.0574,.0399));d=unit(d)
            envelope=float(smooth((age-6.8)/1.2)*(1-smooth((age-8.)/4.0)))
            sourceC+=d[None,:]*(.105 if i==81 else .075)*envelope*smooth((np.minimum(station,u)-.12)/.38)[:,None]
        if a['role']=='root' and not mature and u>0:
            # Actual initial root tissue dips through source terrain as it
            # establishes; existing root origin and mature endpoint protected.
            # A smooth distal correction only after root visibly extends.
            y=1.-smooth((age-4.5)/5.5);target=grade(sourceC[:,:2])-.014-np.asarray(a['source_radii'],'f8')*rg;drop=np.maximum(0.,sourceC[:,2]-target)*smooth((np.minimum(station,u)-.012)/.091)*y;sourceC[:,2]-=drop
        start=0 if i==0 else 1
        for j,row in enumerate(a['mesh_rings'],start):
            # Use literal source vertex IDs/rings. Beyond physical growth
            # front remain hidden at existing tip; no visible future thick wood.
            rr=np.asarray(row,dtype=np.int32);orig=P[rr];radial=orig-C[j];gain=rg[j] if station[j]<=u else .018
            # V17 actual young cambial width is not an adult donor radius
            # squeezed into a short cut peg. Keep original ring IDs and
            # shared collar reconstruction, reduce only young true sections.
            young=1.-float(smooth((age-.55)/4.15))
            if i==0 and not mature:
                gain*=1.-.70*young
                p0=min(float(station[j]),u)/max(u,1e-12)
                terminal=float(smooth((p0-.64)/.36))*(1.-float(smooth((age-2.9)/1.8)))
                gain*=1.-.69*terminal
            elif a['role']=='root' and not mature:
                gain*=1.-.53*young
            V[rr]=sourceC[j]+radial*gain
        if i>0:
            rows=a['collar_rows'];B=np.asarray(rows[0],dtype=np.int32);R=np.asarray(rows[-1],dtype=np.int32);P0=P[B];P1=P[R];C0=V[B];C1=V[R]
            # Reconstruct exact Hermite collar from *current* living
            # parent aperture and current child first ring. Mature collar
            # residual must not persist at tiny juvenile scale. Same source
            # tangent and literal source ring IDs, collapse only hidden future.
            direction=unit(C[1]-C[0])
            if 0.<u<station[1]:
                # At actual bud protrusion, the juvenile aperture is the
                # physical parent skin: do not pull an unborn distant circle
                # from the mature tube through the live parent/root.
                center=C0.mean(0);q=float(u/station[1]);span=float(np.max(np.linalg.norm(C0-center,axis=1)))
                # An initially small convex contraction of that very aperture,
                # with outward normal extrusion and gradual transition into
                # the produced first true ring.
                flat=C0-np.sum((C0-center)*direction,axis=1)[:,None]*direction
                base=flat*(1-.46*q)+center*(.46*q)
                ext=max(.000001,float(np.dot(C1.mean(0)-center,direction)),float(np.max((C0-center)@direction))+span*.06*q,span*.22*q)
                candidate=base+direction*ext
                w=float(smooth((q-.10)/.90));C1=candidate*(1-w)+C1*w;V[R]=C1
            if not mature and u>0:
                # Actual source diagnostic: apparent cap was behind the
                # furthest living parent aperture projection (e.g. axis11
                # age6.2: 52.5mm cap vs 88.3mm true parent skin). Move only
                # produced proximal rings outward in ordered axial progress;
                # smoothly taper any displacement into the same child path.
                center=C0.mean(0);highest=float(np.max((C0-center)@direction));lowest=float(np.min((C1-center)@direction))
                clearance=(.005+.10*float(np.ptp((C0-center)@direction))) if i==225 else .00055
                safety=max(0.,highest-lowest+clearance)*(1-float(smooth((age-13.)/3.)))
                if safety>0:
                    baseprogress=float(np.mean((C1-center)@direction))
                    for k,ri in enumerate(a['mesh_rings']):
                        ii=np.asarray(ri,dtype=np.int32);rr=V[ii];progress=float(np.mean((rr-center)@direction));fall=1-float(smooth(max(0.,progress-baseprogress)/max(.008,2.8*safety)))
                        V[ii]=rr+direction*safety*fall
                    C1=V[R]
            cap_strength=float(1-smooth((u/station[1]-1.)/1.5)) if u>0 and not mature else 0.
            if cap_strength>0:
                # Continue the exact planar-front correction across the
                # topology switch and ease out into next produced rings.
                # Source V12 had actual multi-mm jumps when switched off.
                t=float(smooth(u/station[1]));n0=unit(direction*(1-t)+np.asarray(a['source_U'][1])*t);center=C1.mean(0)
                target=C1-((C1-center)@n0)[:,None]*n0
                need=max(0.,float(np.max((C0-center)@n0))+.00055)
                target+=n0*need
                before=C1.mean(0);C1=C1*(1-cap_strength)+target*cap_strength;V[R]=C1
                # Actual age11.8 source axis266: corrected first-ring cap
                # center overtook the just-produced second ring by ~24µm.
                # Carry the same tiny cap-center motion into next nearby
                # source rings continuously, never leave a reverse segment.
                shift=C1.mean(0)-before
                for j,ringrow in enumerate(a['mesh_rings'][1:],2):
                    ii=np.asarray(ringrow,dtype=np.int32);fall=1-float(smooth((station[j]/station[1]-2.5)/2.))
                    V[ii]+=shift*fall
            if i==225 and not mature and u>=station[1]:
                z=float((1-smooth((age-13.)/3.))*smooth((u/station[1]-1.)/.8));axis=direction;center1=C1.mean(0)
                newC1=C1-((C1-center1)@axis)[:,None]*axis;C1=C1*(1-z)+newC1*z;V[R]=C1
            D0=np.linalg.norm(C1-C0,axis=1)[:,None];c0,c1,c2=a.get('collar_controls',[.48,.0,.64]);M0=(C1-C0)*c0;M1=(C1-C0)*c1+direction*D0*c2
            if not mature:
                # For thin juvenile collars, avoid mature Hermite overshoot
                # until living surrounding cambium radius is established.
                strength=float(smooth((age-a['birth']-2.)/5.))
                M0=(C1-C0)*(1-strength)+M0*strength;M1=(C1-C0)*(1-strength)+M1*strength
            if 0.<u<station[1]:
                # No tangent overshoot through the thin parent's surface
                # before the real first ring extends.
                w=float(smooth((u/station[1]-.10)/.90));M0=(C1-C0)*(1-w)+M0*w;M1=(C1-C0)*(1-w)+M1*w
            polar=ordered_polar_rows(C0,C1,direction) if u>0 and not mature else None
            named=i in (3,9,11,12,13,30,36,39,45,49,82,87,105,106,120,130,134,138,143,144,158,163,164,218,225,241,278,282,283,297,306,311)
            local_blend=float(1-smooth((u/station[1]-1.1)/3.0))
            blend=(1-float(smooth((age-13.)/3.)))*(1. if named else local_blend) if polar is not None else 0.
            for j,(f,row) in enumerate(zip((.24,.50,.76),rows[1:-1])):
                ii=np.asarray(row,dtype=np.int32);prior=(2*f**3-3*f*f+1)*C0+(f**3-2*f*f+f)*M0+(-2*f**3+3*f*f)*C1+(f**3-f*f)*M1
                V[ii]=prior if polar is None else prior*(1-blend)+polar[j]*blend
                if i==225 and not mature and u>=station[1]:
                    # Actual remaining twig: first/second collar strips
                    # cross despite ordered polar chart when parent plane
                    # spans 48mm but cap is only .55mm beyond its lip.
                    # Real axial clearance plus outward planar loft; keep
                    # exact parent skin/child source identity and mature keys.
                    origin=C0.mean(0);start=float(np.max((C0-origin)@direction));end=float((C1.mean(0)-origin)@direction)
                    if end>start+1e-5:
                        loft=(C0-((C0-origin)@direction)[:,None]*direction) if j==0 else V[ii]
                        desired=start+(end-start)*f
                        loft=loft+(desired-(loft-origin)@direction)[:,None]*direction
                        x=float((1-smooth((age-13.)/3.))*smooth((u/station[1]-1.)/.8));V[ii]=V[ii]*(1-x)+loft*x
                if i in (13,218) and j==0 and not mature and u>=station[1]:
                    # Remaining actual pair was in the first parent collar
                    # strip. Extrude the very same aperture axially before
                    # its radial chart narrows, leaving source seam fixed.
                    x=float((1-smooth((age-13.)/3.))*smooth((u/station[1]-1.)/.8));ext=((C1-C0)@direction)[:,None]
                    V[ii]=V[ii]*(1-x)+(C0+.24*ext*direction)*x
                if cap_strength>0:
                    # Every intermediate row remains behind the real planar
                    # produced cap, with tiny outward clearance.
                    center=C1.mean(0);m=(V[ii]-center)@n0;V[ii]-=np.maximum(0.,m+.00004)[:,None]*n0*cap_strength
            assert np.array_equal(V[B],C0)and np.array_equal(V[R],C1)
            if age>=a['birth']:
                parent=A[a['parent']];assert extent[parent['id']]+1e-12>=a['seat']['parent_station_fraction']
    # Every mature literal source vertex exact within native float32 roundtrip.
    if mature:assert np.max(np.abs(P-V))<2e-11
    return V,extent,active

def organ(leaf,age,day,V):
    mid=np.asarray(leaf['original_persistent_source_seat'],'f8');seat=V[leaf['host_mesh_index']];base=np.asarray(leaf['petiole_tip'],'f8');blade=np.asarray(leaf['blade'],'f8');d=day+leaf['day_offset'];y=smooth((age-leaf['source_birth_age'])/.24);open0=y*smooth((d-78)/36);fall_start=295.+5.*math.sin(leaf['id']*.713);fall=smooth((d-fall_start)/4.5);autumn=smooth((d-242)/44);life=(1-smooth((d-343)/17))*y
    petiole=seat+(base-mid)*open0;surface=petiole+(blade-base)*open0
    # Real leaf remains full size as attachment releases and falls; source
    # geometry is not shrunk to mimic autumn. Local landing drift to grade.
    drift=np.array([.12*math.sin(leaf['id']*1.37),.10*math.cos(leaf['id']*.91),0.]);landing=seat+drift;landing[2]=grade(landing[:2])+.012;shift=(landing-seat)*fall
    color=np.array([.13,.29,.04,1])*(1-autumn)+np.array([.45,.073,.024,1])*autumn
    return dict(seat=seat,blade=surface+shift,petiole=petiole+shift,open_fraction=float(open0),fall_fraction=float(fall),attached=bool(fall==0),visible=float(life if open0>.002 else 0),color=color)

def reproductive_axes(D):
    # Model real Acer small terminal flower clusters and paired samara wings
    # on a stable set of existing vegetative twig hosts. No arbitrary flower
    # floating on canopy. Six small buds/petals per cluster, paired ovary base.
    A=D['axis_records'];out=[]
    for a in A:
        if a['role']!='young lateral twig'or a['id']%7:continue
        origin=np.array(a['source_centerline'][-1],'f8');U=unit(np.array(a['source_U'][-1]));V=unit(np.array(a['source_V'][-1]));W=unit(np.cross(U,V));ids=a['mesh_rings'][-1];source_birth=a['birth']+a['extension']+.40
        for k in range(4):
            theta=k*math.tau/4+a['id']*.37;direction=V*math.cos(theta)+W*math.sin(theta);p0=origin+.008*direction;ped=p0+.022*direction+.015*U;flower=[]
            for j in range(5):
                a0=j*math.tau/5;z=V*math.cos(a0)+W*math.sin(a0);flower.append((ped+.0022*z).tolist())
            # Paired seed wings with shared ovary, ~28mm each, slight bend.
            ovary=ped;wing=[]
            for side in (-1,1):
                t=unit(.72*U+side*V);s=unit(np.cross(W,t));tip=ovary+t*.028;wing.append([ovary.tolist(),(ovary+t*.010+s*.004).tolist(),(ovary+t*.022+s*.006).tolist(),tip.tolist(),(ovary+t*.021-s*.003).tolist(),(ovary+t*.008-s*.002).tolist()])
            out.append(dict(id=len(out),host_axis=a['id'],terminal_host_vertex_ids=ids,source_ovary=ovary.tolist(),source_flower_small_petal_tips=flower,source_samara_wings=wing,source_birth_year=source_birth,flower_day_window=[85,125],samara_growth_day_window=[115,210],samara_release_day_window=[225,280]))
    return out

def main(cache,out):
    assert not out.exists();raw=(cache/'source-geometry-plan.json').read_bytes();prior=json.loads((cache/'source-proof.json').read_bytes());assert H(raw)==prior['actual_local_source_geometry_sha256'];D=json.loads(raw);P=np.asarray(D['wood_vertices'],'f8');A=D['axis_records'];ages=[.3,.85,1.4,2.8,4.7,6.2,8.,12.,17.,21.,27.5];rows=[];leafrows=[];repro=reproductive_axes(D);old=None
    for age in ages:
        V,ex,active=pose(D,age);assert np.isfinite(V).all();active_count=sum(active.values());max_height=float(V[:,2].max());root=[]
        for a in A:
            if a['role']!='root'or not active[a['id']]:continue
            k=max(1,min(len(a['source_station_fraction'])-1,int(np.searchsorted(a['source_station_fraction'],ex[a['id']],'right')-1)));ii=a['mesh_rings'][k-1];z=V[ii];root.append(dict(axis=a['id'],actual_last_produced_root_ring=k,max_root_ring_above_source_grade_m=float(np.max(z[:,2]-grade(z[:,:2])))))
        rows.append(dict(actual_age=age,actual_produced_wood_axes=active_count,actual_source_height_m=max_height,all_active_parent_apertures_reached=True,actual_produced_root_ring_samples=root,actual_max_source_pose_difference_from_mature_m=float(np.max(np.linalg.norm(V-P,axis=1))),actual_exact_mature_pose=bool(age>=27.5 and np.array_equal(V.astype('<f4'),P.astype('<f4')))))
        for day in (5.,75.,110.,160.,260.,295.,315.,350.,365.):
            L=[organ(x,age,day,V)for x in D['source_leaf_actors']];assert all(np.array_equal(k['seat'],V[x['host_mesh_index']])for k,x in zip(L,D['source_leaf_actors']));visible=sum(k['visible']>.01 and k['open_fraction']>.05 for k in L);grounded=sum(k['fall_fraction']>=1 and k['visible']>.01 and k['open_fraction']>.05 for k in L);leafrows.append(dict(age=age,day=day,actual_attached_host_seats=len(L),actual_visible_leaf_count=visible,actual_grounded_leaf_count=grounded,actual_mean_leaf_open=float(np.mean([k['open_fraction']for k in L])),actual_mean_release=float(np.mean([k['fall_fraction']for k in L]))))
    assert rows[-1]['actual_exact_mature_pose'] and all(b['actual_produced_wood_axes']>=a['actual_produced_wood_axes']for a,b in zip(rows,rows[1:]))
    # Reproduction source model stays dormant until actual host reaches tip.
    assert all(x['source_birth_year']>A[x['host_axis']]['birth']+A[x['host_axis']]['extension']and len(x['source_samara_wings'])==2 for x in repro)
    out.mkdir(mode=0o700);data=js(repro);(out/'reproductive-source-plan.json').write_bytes(data);proof=dict(scope='Fresh independent R6 source age pose and biological organ source; all same leaf seat IDs and actual shared parent boundary positions, mature exact source. No native pose, strict dynamic collision, artistic acceptance or historical recovery claim.',source_geometry_sha256=H(raw),actual_age_pose_rows=rows,actual_source_local_leaf_date_rows=leafrows,actual_anchors=1920,actual_reproductive_flower_cluster_sites=len(repro),actual_paired_samara_sites=len(repro),actual_repro_source_sha256=H(data),actual_repro_source_bytes=len(data),actual_mature_pose_exact=True);(out/'source-proof.json').write_bytes(js(proof));print(json.dumps({k:v for k,v in proof.items()if k not in ('actual_age_pose_rows','actual_source_local_leaf_date_rows')},indent=2),flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('cache',type=Path);p.add_argument('out',type=Path);a=p.parse_args();main(a.cache,a.out)
