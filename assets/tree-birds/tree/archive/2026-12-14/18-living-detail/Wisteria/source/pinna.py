"""Bend the existing tip and blade edges, without adding a single leaflet.
All vectors below live in a leaflet's own curved, moving frame. Leaves
already in contact with the ground keep that original contact pose."""
import numpy as np,hashlib
def unit(x):return x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1.e-12)
def colourseed(key):
 return int.from_bytes(hashlib.sha256(key.encode('utf-8')).digest()[:4],'little')
def leaf_shape(key,n,allkeys,names,rest_up=None):
 # (morph × leaflet × longitudinal rows × transverse control points × xyz)
 rng=np.random.default_rng(colourseed(key))
 x=np.stack(allkeys).astype('d')
 y=x[:,-n*61:].reshape(len(allkeys),n,61,3)
 leaf=y[:,:,:40].reshape(len(allkeys),n,8,5,3)
 blade=leaf.copy();core=blade[:,:,:,2]
 side=unit(blade[:,:,:,4]-blade[:,:,:,0])
 forward=unit(np.gradient(core,axis=2))
 up=unit(np.cross(forward,side))
 up*=np.where((up[0,:,3,2]<0)[None,:,None,None],-1.,1.)
 span=np.linalg.norm(blade[:,:,:,4]-blade[:,:,:,0],axis=-1)
 reach=np.sum(np.linalg.norm(np.diff(core,axis=2),axis=-1),axis=2)[:,:,None,None]
 # A rounded heel and fuller shoulders near the petiole. The terminal
 # leaflet and its neighbours hold their width further up the lamina.
 rank=(np.arange(n)//2)/(n//2)
 qty=rng.uniform(-1.,1.,(n,7))
 basal=np.array([1.,1.207,1.138,1.046,.935,.752,.569,1.])
 top=np.array([1.,1.077,1.014,1.082,1.11,1.02,.803,1.])
 profile=basal[None,:]+(top-basal)[None,:]*rank[:,None]**1.7
 t=np.array([0.,.094,.235,.417,.598,.766,.909,1.])
 u=np.array([-1.,-.515,0.,.515,1.])
 phase=qty[:,2]*np.pi
 wave=np.sin((3.62+qty[:,5,None]*.5)*np.pi*t[None,:]+phase[:,None])
 wav2=np.sin((2.27+qty[:,6,None]*.8)*np.pi*t[None,:]-phase[:,None])
 profile*=1+qty[:,0,None]*.052+wave*.025
 profile[:,[0,7]]=1.
 asym=(.086*qty[:,1,None]+.052*wav2)*np.sin(t[None,:]*np.pi)
 scale=profile[:,:,None]+asym[:,:,None]*u[None,None,:]
 leaf[:]=core[:,:,:,None,:]+(blade-core[:,:,:,None,:])*scale[None,:,:,:,None]
 # Small ripples on the two halves do not share a phase. The leaf is
 # smooth-edged (no teeth); the two last stations curl away from the fold.
 angle=(.123*wave[:,:,None]+.086*wav2[:,:,None]*u)*abs(u)**1.67
 angle[:,[0,-1]]=0.
 leaf+=up[:,:,:,None,:]*angle[None,:,:,:,None]*span[:,:,:,None,None]*.5
 # Preserve the first midrib span straight from petiolule to lamina.
 # Fold varies even within a pair. Positive air motion opens a lighter
 # tip first, picking up the leading edge rather than translating it flat.
 shift=np.array([0.,0.,0.,.01,.075,.237,.603,1.])
 sweep=np.array([0.,0.,0.,.0,.035,.10,.38,1.])
 bend=(.048*qty[:,3]+.011*np.sign(qty[:,3]))[None,:,None,None]
 pull=(.038+.039*qty[:,4])[None,:,None,None]
 momentum=np.asarray([1. if tag=='Air · distal flex' else 0. for tag in names])[:,None,None,None]
 delicacy=np.asarray([.52 if tag=='Folded primordium' else 1. for tag in names])[:,None,None,None]
 tip=reach*delicacy*(bend*shift[None,None,:,None]*side-
    (pull-momentum*(.044+.025*rank)[None,:,None,None])*sweep[None,None,:,None]*up)
 # Keep the last increments close to isometric along the central vein.
 # This prevents a curved tip from being a longer tip merely by bending.
 path=core+tip
 dv=np.diff(path,axis=2);length=np.linalg.norm(np.diff(core,axis=2),axis=-1,keepdims=True)
 step=unit(dv)*length
 bent=path[:,:,:1]+np.cumsum(step,axis=2)
 tip[:,:,1:]=bent-core[:,:,1:]
 tip[:,:,:3]=0.
 leaf+=tip[:,:,:,None,:]
 support=y[:,:,40:].reshape(len(allkeys),n,7,3,3)
 support+=tip[:,:,:7,None,:]
 for i,name in enumerate(names):
  if name=='Folded primordium':
   # Only a hint of the curve shows through when tightly furled.
   x[i]=.79*allkeys[i].astype('d')+.21*x[i]
  if name=='Ibuki • fallen leaf':
   x[i]=allkeys[i]
   # Two older landing keys had an inside-out fold where the edge had
   # almost become tangent to the midrib. Relax in the horizontal plane
   # so that the original height of every contact point is retained.
   rail={'arm2.side2.shoot0__n0__leaf__9.002':(9,(0,1)),
          'arm5.side2__n4__leaf__9.002':(12,(3,4))}.get(key)
   if rail:
    j,pair=rail;flat=leaf[i,j]
    normal=np.asarray(rest_up) if rest_up is not None else np.linalg.svd(x[i]-x[i].mean(0),full_matrices=False)[2][-1]
    lateral=unit(np.cross(normal,np.gradient(flat[:,2],axis=0)))
    lateral*=np.sign(np.sum(lateral*(flat[:,4]-flat[:,0])))
    for t in range(1,7):
     for k in pair:
      r=flat[t,k]-flat[t,2]
      delta=lateral[t]*np.linalg.norm(r)*np.sign(k-2)-r
      flat[t,k]+=.31*(delta-delta.dot(normal)*normal)
 return x
