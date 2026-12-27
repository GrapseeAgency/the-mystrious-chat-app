"""Comparable f115 portrait source lens using actual visible plant bounds.
Fixed azimuth/elevation, 43mm vertical 24mm sensor, 384x682, no DOF.
Does not alter plant/ground/camera main lifecycle framing or timelines.
"""
import math
FRAME=115
LENS=43.
SENSOR_H=24.
RESOLUTION=(384,682)
FILL=.84
def portrait_fit(points):
 from mathutils import Vector
 assert points
 out=Vector((.275,-.946,.165)).normalized()
 right=Vector((0,0,1)).cross(out).normalized()
 up=out.cross(right).normalized()
 rr=[p.dot(right)for p in points];uu=[p.dot(up)for p in points];dd=[p.dot(out)for p in points]
 ctr=right*((min(rr)+max(rr))*.5)+up*((min(uu)+max(uu))*.5)+out*((min(dd)+max(dd))*.5)
 tv=SENSOR_H/(2*LENS);th=tv*RESOLUTION[0]/RESOLUTION[1]
 dist=max((p-ctr).dot(out)+max(abs((p-ctr).dot(right))/(th*FILL),abs((p-ctr).dot(up))/(tv*FILL))for p in points)
 dist=max(.12,dist)+.009
 pos=ctr+out*dist
 normalized=[(abs((p-ctr).dot(right))/max(.001,(dist-(p-ctr).dot(out))*th),abs((p-ctr).dot(up))/max(.001,(dist-(p-ctr).dot(out))*tv))for p in points]
 assert max(max(v)for v in normalized)<=FILL+1e-6
 return {'location':tuple(pos),'target':tuple(ctr),'lens_mm':LENS,'sensor_height_mm':SENSOR_H,'resolution':RESOLUTION,'max_normalized_horizontal':max(v[0]for v in normalized),'max_normalized_vertical':max(v[1]for v in normalized),'actual_input_point_count':len(points)}
def source_rows(s):
 from animation_plan import scale_rows,visibility_rows,pioneer_rows,upper_individual_leaf_rows,foliage_rows,evaluated_scalar_rows
 kind='upper'if s.get('individual_upper') else 'pioneer'if s.get('interim') else 'foliage'
 rows=scale_rows(upper_individual_leaf_rows(s)if kind=='upper'else pioneer_rows(s)if kind=='pioneer'else foliage_rows(s))
 hidden=next(v for f,v in reversed(visibility_rows(rows))if f<=FRAME)
 return kind,rows,evaluated_scalar_rows(rows,FRAME),hidden
def site_pose(site,offset,phase,roll):
 from mathutils import Vector,Euler,Quaternion
 from animation_plan import wind_samples,wind_bin,evaluated_scalar_rows
 q=[(f,tuple(Euler(x,'XYZ').to_quaternion()))for f,x in wind_samples(wind_bin(phase))]
 delta=Quaternion(tuple(evaluated_scalar_rows([(f,x[j])for f,x in q],FRAME)for j in range(4))).normalized()
 root=Vector((0,0,1)).rotation_difference(Vector(site['tangent']).normalized())
 return Vector(site['point'])+Vector(offset),root@delta@Quaternion((0,0,1),roll)
def visible_core_points(raw,grade):
 from mathutils import Vector
 return [Vector(p)for p in raw if p[2]>=grade.low(p[0],p[1])-.001]
def full_source_f115_fit(cfg,slug,axes,sites,metric_cache,grade,FOL,PIONEER,UPPER,UPPER_FLEX,FOL_FLEX,upper_sites,cam_sigs,rho_sigs,seed,meristem):
 from mathutils import Vector
 from plant_graph import along,length_fraction
 from animation_plan import evaluated_scalar_rows,scale_rows
 from camellia_crown_orientation import camellia_crown_roll
 from rhododendron_crown_orientation import rho_crown_roll
 rho=slug.startswith('rho');raw=metric_cache.shape(FRAME)
 points=visible_core_points(zip(raw[0::3],raw[1::3],raw[2::3]),grade);active=0
 for i,s in enumerate(sites):
  k,rows,w,hidden=source_rows(s)
  if hidden:continue
  v=s['variant'];roll=s['real_leaf_azimuth'] if k=='upper'else (rho_crown_roll(s,rho_sigs[v])if rho else camellia_crown_roll(s,cam_sigs[v]))if k=='foliage'else 0.
  mesh=(UPPER_FLEX[upper_sites[i]]if i in upper_sites else UPPER[v])if k=='upper'else PIONEER[v]if k=='pioneer'else FOL_FLEX.get(i,FOL[v])
  off=dict(metric_cache.owners[i])[FRAME]if i in metric_cache.owners else (0.,0.,0.)
  loc,q=site_pose(s,off,s['phase'],roll)
  points.extend(loc+q@(vert.co*w)for vert in mesh.vertices);active+=1
 assert active==(54 if rho else 55)
 q,t=along(axes[0].points,.0125);rot=Vector((0,0,1)).rotation_difference(Vector(t).normalized());w=evaluated_scalar_rows(scale_rows([(1,.88),(35,1),(102,.77),(151,.00001),(720,.00001)]),FRAME)
 points.extend(Vector(q)+rot@(v.co*w)for v in seed.data.vertices)
 q,t=along(axes[0].points,length_fraction(axes[0],FRAME));rot=Vector((0,0,1)).rotation_difference(Vector(t).normalized());w=evaluated_scalar_rows(scale_rows([(1,.72),(65,1),(axes[0].end-6,1),(axes[0].end+4,.00001),(720,.00001)]),FRAME)
 points.extend(Vector(q)+rot@(v.co*w)for v in meristem.data.vertices)
 fit=portrait_fit(points);fit['actual_active_source_sites']=active
 return fit
