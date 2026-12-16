"""Age-aware portrait in world units; a new lens, never a new plant."""
import math,numpy as np
from mathutils import Vector
import bpy
D=bpy.data
NS='Maple | In the Same Clearing · '
ASPECT=844./390.
locked=2480
AZ=math.radians(3.0)
def clamp(x,a=0.,b=1.):return min(b,max(a,x))
def easing(t,a,b):
 s=clamp((t-a)/(b-a));return s*s*(3.-2.*s)
def axes(e):
 h=math.radians(e)
 back=Vector((math.sin(AZ)*math.cos(h),-math.cos(AZ)*math.cos(h),math.sin(h)))
 Q=(-back).to_track_quat('-Z','Y')
 return Q,Q@Vector((1.,0.,0.)),Q@Vector((0.,1.,0.)),back
def fit_pts(pts,e):
 Q,x,y,z=axes(e);A=np.asarray(pts)
 G=A@np.asarray((tuple(x),tuple(y),tuple(z))).T
 return (G[:,0].min(),G[:,0].max(),G[:,1].min(),G[:,1].max(),G[:,2].max())
def settled_lens(d):
 std=fit_pts([p for t,q in d.items()if t>=locked for p in q['all']],11.8)
 x0,x1,y0,y1,_=std
 return max((x1-x0+.085)/.923,(y1-y0+.09)/(ASPECT*.455))
def elevation(t):return 14.-2.2*easing(t,180,locked)
def min_lens(t):return .905+.045*easing(t,212,495)
def position(q,e,l,*,window=None):
 Q,x,y,b=axes(e)
 bounds=window or fit_pts(q['all'],e)
 x0,x1,y0,y1,z1=bounds
 r=np.asarray(q['root'])
 root_x=float(r@np.array(x));root_y=float(r@np.array(y))
 centre=clamp(.79*(x0+x1)/2.+.21*root_x,x1-.45*l,x0+.45*l)
 if x1-.45*l>x0+.45*l:centre=(x0+x1)/2.
 base_at=q.get('base_position',.305);H=l*ASPECT
 height=clamp(root_y+(.5-base_at)*H,y1-.433*H,y0+.439*H)
 if y1-.433*H>y0+.439*H:height=(y0+y1)/2.
 # The lowest portrait ray still starts above the clearing. Keep the lens
 # close at a macro scale, farther back only as the field genuinely widens.
 depth=max(z1+max(.045,l*.82),(.52*H*math.cos(math.radians(e))+.24*l)/math.sin(math.radians(e)))
 loc=x*centre+y*height+b*depth
 return dict(frame=q.get('frame'),location=list(loc),rotation=list(Q),ortho=l,elevation=e,
    projected_native_wood_height=float(np.ptp(np.array(q['wood'])@np.array(y))/H))
def make_plans(data):
 main={int(t):dict(q,frame=int(t))for t,q in data['scenes']['main']['samples'].items()}
 O={int(t):dict(q,frame=int(t))for t,q in data['scenes']['origin']['samples'].items()}
 assert min(main)==1 and max(main)==3120 and max(O)==168
 m4=settled_lens(main);ages=sorted(main)
 wide={t:max(min_lens(t),(lambda a:(a[1]-a[0]+(.025 if t<230 else .055))/.892)(fit_pts(q['all'],elevation(t))),
              (lambda a:(a[3]-a[2]+(.012 if t<230 else .032))/(ASPECT*(.241+.060*easing(t,154,locked))))(fit_pts(q['all'],elevation(t))))for t,q in main.items()}
 late=[q for t,q in main.items()if t>=locked]
 centre={"all":[p for q in late for p in q['all']],"wood":[p for q in late for p in q['wood']],
         "root":np.mean([q['root']for q in late],axis=0).tolist(),"base_position":.297,"frame":locked}
 static=position(centre,11.8,m4);m4=static['ortho']
 q0={};high=0.
 for t in ages:
  q=main[t];E=elevation(t)
  if t>=locked:
   q0[t]=dict(static,frame=t);continue
  horizon=12+8*easing(t,90,220)+62*easing(t,330,900)+49*easing(t,1500,2400)
  lens=max(high,max(wide[v]for v in ages if v<=t+horizon))
  assert lens<=m4*1.055,(t,lens,m4)
  high=lens
  blend=easing(t,1960,locked)
  lens=(1.-blend)*lens+blend*m4
  A=position(q,E,lens)
  if blend>0:
   B=position(centre,E,lens)
   A['location']=[(1.-blend)*a+blend*b for a,b in zip(A['location'],B['location'])]
  q0[t]=A
 q1={};wide=0.
 main0=q0[1]
 for t,q in O.items():
  e=14.+24.*(1.-easing(t,55,149))
  bounds=fit_pts(q['all'],e)
  v=max(.049,(bounds[1]-bounds[0]+.008)/.76,(bounds[3]-bounds[2]+.011)/(ASPECT*.50))
  width=max(wide,v,main0['ortho']*easing(t,116,158))
  if t>=156:
   q1[t]=dict(main0,frame=t);continue
  width=min(main0['ortho'],width);wide=width
  r=dict(q,base_position=.305+.12*(1.-easing(t,55,101)))
  T=position(r,e,width,window=bounds)
  k=easing(t,121,155)
  if k>0:
   T['location']=[(1.-k)*m+k*n for m,n in zip(T['location'],main0['location'])]
  q1[t]=T
 return q1,q0,static
def author_cam(s,tag,rows):
 d=D.cameras.new(NS+tag+' · 390 x 844');d.type='ORTHO';d.sensor_fit='HORIZONTAL';d.clip_start=.0007;d.clip_end=180.
 d.dof.use_dof=False;d.lens=62.
 old=(s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage)
 s.render.resolution_x=390;s.render.resolution_y=844;s.render.resolution_percentage=100
 d.ortho_scale=1.0
 h=np.array([tuple(q)for q in d.view_frame(scene=s)])
 assert abs(np.ptp(h[:,0])-1.)<1.e-7 and abs(np.ptp(h[:,1])-ASPECT)<1.e-6,h
 s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage=old
 x=D.objects.new(d.name,d);s.collection.objects.link(x);x.rotation_mode='QUATERNION'
 x['opt_in_native_portrait']=True;x['does_not_scale_any_existing_wood_or_foliage']=True
 for q in rows.values():
  t=q['frame'];x.location=q['location'];x.rotation_quaternion=q['rotation'];d.ortho_scale=q['ortho']
  for k in ('location','rotation_quaternion'):x.keyframe_insert(data_path=k,frame=t,group='From the same root through the seasons')
  d.keyframe_insert(data_path='ortho_scale',frame=t,group='The unchanged shape fits the portrait')
 for bucket in (x,d):
  for C in bucket.animation_data.action.fcurves:
   for k in C.keyframe_points:
    k.interpolation='BEZIER';k.handle_left_type=k.handle_right_type='AUTO_CLAMPED'
 return x
