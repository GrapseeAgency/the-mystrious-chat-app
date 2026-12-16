"""The same calyx contours, with lighter mesh density for a 5-meter-wide frame.
The native master and the paired close views always retain every fine section.
This shortcut is used only in the transient phone-profile Cycles proof.
"""
import math
D=bpy.data
helper=next(o for o in D.objects if o.name.startswith('Uke · 5 teeth over a 20-sector living cup'))
layers=[0,2,4,6,7,8];steps=10
points=[];faces=[]
for i in range(len(layers)):
 for j in range(steps):
  a=math.tau*j/steps;points.append((.001*math.cos(a),.001*math.sin(a),.001*i))
for k in range(len(layers)-1):
 for j in range(steps):
  u=(j+1)%steps;faces.append((k*steps+j,k*steps+u,(k+1)*steps+u,(k+1)*steps+j))
m=D.meshes.new('Uke · transient phone optically sampled sepal cup');m.from_pydata(points,[],faces)
m.attributes.new('Uke · old radial angle','FLOAT','POINT').data.foreach_set('value',[j/steps for _ in layers for j in range(steps)])
m.attributes.new('Uke · contour layer','FLOAT','POINT').data.foreach_set('value',[float(k)for k in layers for _ in range(steps)])
helper.data=m
print('Native phone proof keeps every original floret; only the subpixel cup uses',steps,'angular and',len(layers),'depth samples.',flush=True)
