# This optional inspection lens follows the juvenile. The three original fixed
# framing cameras stay unchanged and remain the size / clearance references.
cam=sc.camera
assert cam.name.startswith('20')
u=cam.matrix_world.to_3x3()@Y
zoom=new('25 · Juvenile pullback | not fixed scale',stage,cam.data.copy())
zoom.rotation_euler=cam.rotation_euler;zoom['Width']=768;zoom['Height']=1366
for f,x,z,h in [(1,.103,.199,.819),(15,.096,.332,.967),(34,.047,.517,1.362),(53,.034,.714,1.798),(77,-.026,.934,2.325),(110,-.101,1.169,2.826),(132,-.13,1.187,2.989),(163,-.13,1.187,2.989),(191,-.103,1.281,3.088),(221,-.114,1.671,3.966),(251,-.176,2.071,4.855),(280,-.317,2.331,5.379),(315,-.596,2.514,5.724),(349,-.897,2.669,6.097),(397,-1.124,2.737,6.338)]:
 key(zoom,'location',[(f,cam.location+(z-2.737)*u+(x+1.124)*X)])
 key(zoom.data,'ortho_scale',[(f,h)])
close=new('26 · Young wood | constant scale',stage,cam.data.copy())
close.rotation_euler=cam.rotation_euler;close['Width']=768;close['Height']=1024
close.location=cam.location+(.467-2.737)*u+1.154*X;close.data.ortho_scale=1.207
