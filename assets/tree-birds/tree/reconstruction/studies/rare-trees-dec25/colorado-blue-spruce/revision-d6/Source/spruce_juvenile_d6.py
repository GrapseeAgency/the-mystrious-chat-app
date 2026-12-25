"""D6 Colorado blue spruce: direct single needle cohorts on actual growing
cambium of the first living leader and young whorl supports. Source-only
reference generation and separately guarded native helper, no native launch.
Exact later D5.1 geometry, linked sprays, clocks and old RNG consumption remain.
"""
import math,random,hashlib,json
from pathlib import Path
import numpy as np
TAU=math.tau
NAMES=('d6_true_surface_thin','d6_true_surface_full','d6_surface_kind','d6_axis_birth')
IDX='d6_needle_station_id';PROIDX='d6_prototype_vertex_index'
def unit(v):
    a=np.asarray(v,dtype=np.float64);return a/max(1e-14,float(np.linalg.norm(a)))
def mix(a,b,u):return np.asarray(a,dtype='f8')*(1-u)+np.asarray(b,dtype='f8')*u
def selected(P,b):
    if b.role=='leader':return b.id in P.main[:7]
    return b.role=='whorl arm' and b.birth<=5.90 and P.axes[b.parent].role=='leader'
def metric_rows(P,B,branch_geometry,b):
    leader=b.role=='leader';origin=np.asarray(P.xyz(b.id),dtype='f8');L=sum(float(np.linalg.norm(np.asarray(a)-np.asarray(z)))for a,z in zip(b.points,b.points[1:]))
    if leader:
        side=32;rr=[j for j,r in enumerate(B['rings'])if r['owner']==b.id]
        assert len(rr)>=3 and all(y==x+1 for x,y in zip(rr,rr[1:]));ts=[B['rings'][j]['t']for j in rr]
        full=B['full'];thin=B['thin'];centers=[B['rings'][j]['p']for j in rr]
        local=lambda v:np.asarray(v,dtype='f8')-origin
        kind=0
    else:
        Q=branch_geometry(P,'spruce',B,b);side=Q['sides'];rr=list(range(Q['rings']));ts=[j/(len(rr)-1)for j in rr]
        full=Q['full'];thin=Q['thin'];centers=Q['centers'];local=lambda v:np.asarray(v,dtype='f8');kind=1
    assert all(y>x for x,y in zip(ts,ts[1:]))and ts[-1]>.95
    rng=random.Random(601955+b.id*91763);count=max(9,min(108,round(L/.00385)))
    rows=[]
    # Keep sites on the true original owned part of the stem; no new axis or
    # hidden larger needle proxy. Continuous spiral stations use real
    # longitudinal mesh edges, not approximate centerline offsets.
    first=max(.16 if b.id==0 else .10,ts[0]+.014);last=min(.97,ts[-1])
    assert first<last
    for j in range(count):
        t=first+(last-first)*(j+.45+rng.uniform(-.13,.13))/count
        i=max(0,min(len(ts)-2,next((k for k in range(len(ts)-1)if ts[k]<=t<=ts[k+1]),len(ts)-2)));u=(t-ts[i])/(ts[i+1]-ts[i]);assert 0<=u<=1
        tangent=unit(np.asarray(b.at(min(.999,t+.013)))-np.asarray(b.at(max(0,t-.013))))
        v=unit(np.cross(tangent,(0.,0.,1.)if abs(tangent[2])<.89 else(0.,1.,0.)));w=unit(np.cross(tangent,v))
        ph=j*2.399963229728653+(b.id*.76491)+rng.uniform(-.22,.22);seek=v*math.cos(ph)+w*math.sin(ph)
        center=mix(centers[i],centers[i+1],u)
        def radial(k):return mix(full[rr[i]*side+k],full[rr[i+1]*side+k],u)-center
        k=max(range(side),key=lambda k:float(unit(radial(k))@seek));ix=rr[i]*side+k;iy=rr[i+1]*side+k
        a=local(mix(thin[ix],thin[iy],u));z=local(mix(full[ix],full[iy],u))
        direction=unit(unit(radial(k))*.96+tangent*rng.uniform(.035,.32))
        # First-year needles are genuine individual short needles, with a
        # modest difference in length and bend; not full mature spray templates.
        size=rng.uniform(.0135,.0265)*(1-.15*max(0.,(t-.83)/.17));birth=b.birth+b.extension*(.12+.73*t)+rng.uniform(.015,.06)
        end=min(b.retirement,birth+rng.uniform(4.7,8.1))
        rows.append(dict(index=len(rows),axis=b.id,kind=kind,wood_index0=ix,wood_index1=iy,edge_fraction=float(u),source_site_t=float(t),thin=a.tolist(),full=z.tolist(),direction=direction.tolist(),length=size,birth=birth,retire=end,tone=rng.uniform(.49,.81),axis_birth=b.birth))
    return rows
def prepare(P,B,branch_geometry):
    result={b.id:metric_rows(P,B,branch_geometry,b)for b in P.axes if selected(P,b)}
    assert len(result)>15 and set(P.main[:7])<=set(result)
    return result
def state(row,age):
    a=min(1.,max(0.,age/34.2));gain=a*(.60+.40*a)if row['kind']==0 else .26+.74*min(1.,max(0.,(age-row['axis_birth'])/8))
    x=min(1.,max(0.,(age-row['birth'])/.32));opening=x*x*x*(x*(6*x-15)+10)
    return mix(row['thin'],row['full'],gain),opening*row['length'],row['birth']<age<row['retire']
def pure_proof(P,B,branch_geometry,rows):
    ids=sorted(rows);counts=[]
    for age in (.85,2.8,6.2,13.2,23.2,34.2):
        live=[(r,state(r,age))for k in ids for r in rows[k]if state(r,age)[2]]
        lengths=[q[1]for r,q in live];counts.append(dict(age_years=age,source_active_direct_single_needles=len(live),visible_opening_count=sum(x>.006 for x in lengths),longest_opened_needle_m=max(lengths+[0.])))
    assert counts[0]['visible_opening_count']>=18 and counts[1]['visible_opening_count']>=95 and counts[-1]['source_active_direct_single_needles']==0
    # Actual previous bug verified directly from source radius/claimed normal
    # length scale: old leader needle positions were central, not the real
    # growing surface. Report the live field, never hide it with a bigger leaf.
    b=P.axes[0];g=(2.8/34.2)*(.6+.4*(2.8/34.2));old_seat=b.r0*.008;real=float(np.linalg.norm(mix(B['thin'][0],B['full'][0],g)-np.asarray(B['rings'][0]['p'])))
    assert old_seat<real*.25
    z=json.dumps({str(k):v for k,v in rows.items()},sort_keys=True,separators=(',',':')).encode()
    return dict(scope='Pure D6 juvenile direct foliage site correction; same exact D5.1 old wood/crown source. Native and optical checks separately required.',selected_existing_axes=ids,source_new_actual_single_needle_sites=sum(len(v)for v in rows.values()),source_sites_sha256=hashlib.sha256(z).hexdigest(),same_adult_linked_sprays=5488,old_juvenile_leader_station_radial_m=old_seat,actual_2p8y_basal_radius_source_m=real,local_living_seat_states=counts,normal_single_needle_length_range_m=[min(r['length']for v in rows.values()for r in v),max(r['length']for v in rows.values()for r in v)],new_foliage_is_local_stem_growth_not_adult_padded_sprays=True)
def prototype(bpy,original,material,source,ob):
    data=original.data.copy();data.name='D6 same genuine single needle, exact prototype vertex IDs'
    mat=material.copy();mat.name='D6 individually opened glaucous early needles'
    at=[n for n in mat.node_tree.nodes if n.type=='ATTRIBUTE'and n.attribute_name=='crown_tone'];assert len(at)==1;at[0].attribute_type='GEOMETRY'
    assert any(n.type=='ATTRIBUTE'and n.attribute_name=='crown_tone'and n.attribute_type=='INSTANCER'for n in material.node_tree.nodes)
    data.materials[0]=mat
    a=data.attributes.new(PROIDX,'INT','POINT');a.data.foreach_set('value',list(range(len(data.vertices))))
    o=ob('D6 locally realized genuine needle prototype',data,source);o.location=(0.,0.,0.);o.hide_render=True;o.hide_set(True)
    assert len(data.vertices)==len(original.data.vertices)and [tuple(q.co)for q in data.vertices]==[tuple(q.co)for q in original.data.vertices]and [tuple(q.vertices)for q in data.polygons]==[tuple(q.vertices)for q in original.data.polygons]
    return o
def fields(mesh,rows,floatattr,vecattr):
    assert len(mesh.vertices)==len(rows)
    vecattr(mesh,NAMES[0],[q['thin']for q in rows]);vecattr(mesh,NAMES[1],[q['full']for q in rows]);floatattr(mesh,NAMES[2],[q['kind']for q in rows]);floatattr(mesh,NAMES[3],[q['axis_birth']for q in rows])
    for name,vals in (('d6_wood_edge_first',[q['wood_index0']for q in rows]),('d6_wood_edge_second',[q['wood_index1']for q in rows])):
        aa=mesh.attributes.new(name,'INT','POINT');aa.data.foreach_set('value',vals)
    floatattr(mesh,'d6_wood_edge_fraction',[q['edge_fraction']for q in rows]);return
def bud_proto(mesh,material,source):
    mat,_,_=material('D6 papery young vegetative bud scales',(.133,.073,.032,1),.68);V=[];F=[];N=8
    for j in range(6):
        t=j/5.;r=.32*(1-t)**.66+.016
        for k in range(N):
            a=k*TAU/N;V.append((r*math.cos(a),r*math.sin(a),t))
    for j in range(5):
        for k in range(N):F.append((j*N+k,j*N+(k+1)%N,(j+1)*N+(k+1)%N,(j+1)*N+k))
    F.extend((tuple(range(N-1,-1,-1)),tuple(5*N+i for i in range(N))))
    # Thin actual overlapping pointed papery scales around the bud body.
    for j in range(4):
        z=.03+j*.16
        for k in range(5):
            a=(k*TAU/5+j*1.76);r=.32*(1-z)**.66
            i=len(V);L=.37-.047*j
            V.extend(((r*.97*math.cos(a-.23),r*.97*math.sin(a-.23),z),
                       (r*.97*math.cos(a+.23),r*.97*math.sin(a+.23),z),
                       (r*1.12*math.cos(a+.14),r*1.12*math.sin(a+.14),z+L*.51),
                       (r*1.03*math.cos(a),r*1.03*math.sin(a),min(.99,z+L)),
                       (r*1.12*math.cos(a-.14),r*1.12*math.sin(a-.14),z+L*.51)))
            F.append((i,i+1,i+2,i+3,i+4))
    o=mesh('D6 actual juvenile vegetative bud · spiral papery scales',V,F,source,mat);o.hide_render=True;o.hide_set(True);return o
def bud_instance(b,P,base,proto,ob,leaves,driver,VA):
    from mathutils import Vector
    if b.role!='leader' or b.id not in P.main[:7]:return
    i=P.main.index(b.id);after=P.axes[P.main[i+1]]
    birth=b.birth+b.extension-.075;retire=after.birth+.12;size=.0064+.00057*i
    o=ob('D6 actual terminal vegetative bud %03d'%b.id,proto.data,leaves);o.parent=base
    o.location=b.at(1.);d=Vector(b.at(1.))-Vector(b.at(.90));o.rotation_mode='XYZ';o.rotation_euler=d.to_track_quat('Z','Y').to_euler()
    o['d6_early_vegetative_bud_axis']=b.id;o['d6_bud_birth']=birth;o['d6_bud_retire']=retire;o['d6_bud_length_m']=size
    z=f'min(1,max(0,(a-{birth:.6f})/.16))*min(1,max(0,({retire:.6f}-a)/.16))'
    for k in range(3):driver(o,'scale',f'{size:.7f}*({z})',VA,k)
    for k in ('hide_render','hide_viewport'):driver(o,k,f'max(a<={birth:.6f},a>={retire:.6f})',VA)
