"""Ginkgo V5's physical short-shoot fan. Original actor/host/clock metadata
stays exact; the repeated coincident old host becomes a separate literal
same-spur material seat used for leaf insertion. No fabricated mesh/guide.
"""
import math
import numpy as np
from living_material_crown import (MaterialFrameCrown,_ring_addresses,_support,actual_frame,source_direction,ground_transform,field_digest)

class GinkgoSpurMaterialCrownV2(MaterialFrameCrown):
    def __init__(self,p,kind,lamina):
        assert kind=='ginkgo'
        self.p=p;self.kind=kind;self.lamina=lamina
        original,self.rep=p.organs();self.original=original
        self.original_hosts=np.asarray([q['host'] for q in original],np.int32)
        self.ids=np.asarray([q['index'] for q in original],np.int32)
        self.branch=np.asarray([q['branch'] for q in original],np.int32)
        assert len(np.unique(self.ids))==len(self.ids)
        w=np.asarray(p.wood(1.),np.float64)
        self.phase=np.asarray([r['phase'] for r in original]);self.birth=np.asarray([r['age'] for r in original]);self.scale=np.asarray([r['scale'] for r in original]);self.nursery=np.asarray([r['spur']==-1 for r in original]);variant=np.asarray([r['variant'] for r in original])
        old=np.asarray([(r['tilt'],r['roll'],r['spin']) for r in original],np.float64)
        old_dir=source_direction(old)
        # Branch order-five is an actual anatomical spur. Original V5 created
        # 3–5 actors at one shared surface address. Preserve that source host as
        # provenance while fitting individual petiole necks to real adjacent
        # angular vertices, using original phase order and true spur ring size.
        seats=self.original_hosts.copy();refs=[];cache={};groups={}
        for i,(q,b) in enumerate(zip(original,self.branch)):
            if p.axes[b].order==5:groups.setdefault((int(b),int(q['spur'])),[]).append(i)
        repaired_groups=0;receded_groups=0;held=[]
        for (b,sp),indices in groups.items():
            ax=p.axes[b];h0=int(seats[indices[0]]);k,j=divmod(int(p._keep[h0])-p.offset[b],ax.sides)
            # Walk only back toward the true adjacent live ring. The exact
            # terminal source can have tip radii quantized to zero; never invent
            # a normal from a zero-radius point. Distinct donors fit real tissue.
            possible=[]
            for ring in range(k,-1,-1):
                pool=_ring_addresses(p,ax,ring,j)
                candidates=[]
                for side,h,d in pool:
                    try:ref=_support(p,h,b)
                    except RuntimeError:continue
                    _,rad,along,tan,ok=actual_frame(w,np.asarray([h]),np.asarray([ref]))
                    if ok[0]:candidates.append((side,h,ref,d))
                if len(candidates)>=len(indices):
                    possible=candidates;chosen_ring=ring;break
            if not possible:
                held.extend(int(self.ids[i]) for i in indices);continue
            # Original spins specify full fan azimuth; preserve that order
            # while choosing unique existing material sectors. For the usual
            # 3/4/5-leaf cluster on six sides every source gets its own neck.
            start=old[indices[0],2]
            avail={q[0]:q for q in possible}
            for i in indices:
                rel=(old[i,2]-start)%(2*math.pi);target=(j+rel*ax.sides/(2*math.pi))%ax.sides
                side=min(avail,key=lambda u:(abs((u-target+ax.sides/2)%ax.sides-ax.sides/2),u))
                _,h,ref,_=avail.pop(side);seats[i]=h;cache[(h,b)]=ref
            repaired_groups+=1;receded_groups+=chosen_ring!=k
        need=lambda ok,m:None if ok else (_ for _ in ()).throw(RuntimeError(m))
        need(not held,f'Actual short spur seats unresolved: {held[:20]} ({len(held)})')
        self.hosts=seats
        for h,b in zip(seats,self.branch):
            key=(int(h),int(b))
            if key not in cache:cache[key]=_support(p,*key)
            refs.append(cache[key])
        self.refs=np.asarray(refs,np.int32)
        pos,rad,axis,side,valid=actual_frame(w,self.hosts,self.refs)
        need(np.all(valid),f'{np.count_nonzero(~valid)} mature true material frames remain degenerate')
        axial=np.sum(old_dir*axis,axis=1);tangential=np.sum(old_dir*side,axis=1)
        self.bias=np.column_stack((np.clip(.62*axial+.13*np.sin(13.7*self.phase),-.74,.74),
                                   np.clip(.70*tangential+.12*np.cos(17.1*self.phase),-.80,.80),
                                   np.clip(old[:,1]*.47,-.32,.32)))
        self.original_radial_dot=np.sum(old_dir*rad,axis=1)
        self.landing,self.ground_euler,self.clearance,self.donor_hashes=ground_transform(pos,self.phase,old[:,2],self.scale,variant,self.nursery,lamina,kind)
        self.rows=[]
        for i,r in enumerate(original):
            q=dict(r);q['material_host']=int(self.hosts[i]);q['material_radial_refs']=self.refs[i,:2].tolist();q['material_axial_refs']=self.refs[i,2:].tolist();q['material_bias']=self.bias[i].tolist();q['supported_ground_seat']=self.landing[i].tolist();q['supported_ground_euler']=self.ground_euler[i].tolist();self.rows.append(q)
        need(all({k:v for k,v in n.items() if k in o}==o for n,o in zip(self.rows,original)),'original fields changed')
        moved=self.hosts!=self.original_hosts
        self.seat_report={'actual_order5_spur_groups':repaired_groups,'actual_receded_order5_tip_groups':receded_groups,
                          'original_source_hosts_retained':True,'distinct_attachment_seats':True,
                          'actor_material_seat_changed_count':int(moved.sum()),
                          'actual_max_new_seat_displacement_m':float(np.linalg.norm(w[self.original_hosts[moved]]-w[self.hosts[moved]],axis=1).max()) if moved.any() else 0.,
                          'material_hosts_sha256':field_digest(self.hosts,'<i4'),'original_hosts_sha256':field_digest(self.original_hosts,'<i4')}
    def audit(self,ages=(.13,.345,.635,1.)):
        r=super().audit(ages);r['physical_short_spur_fan_seats']=self.seat_report
        r['scope']='Distinct Ginkgo V2 exact original full roster, real same-spur material seats and individual ground clearance. Original host remains separately byte-preserved. No complete body-contact or native/artistic acceptance.'
        return r
