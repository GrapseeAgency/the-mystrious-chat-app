#!/usr/bin/env python3
"""Exact actual prior stored native positions/prototypes, source native
wind math and direct world camera fit; not evaluated actual Blender view.
"""
from pathlib import Path
import json,hashlib,sys,collections,math
import numpy as np
Q=Path(__file__).resolve().parent;D=Q.parent;sys.path.insert(0,str(D/'src'))
from read_actual_copper_leaf_host_native_fields import read_native,H,RAW
import host_wind_routes as wind
def J(p):return json.loads(p.read_text())
def h(x):return hashlib.sha256(np.asarray(x,dtype='<f4').tobytes()).hexdigest()
E=D/'native-true-host-wind-stock-v6-1/EXPECTED-TRUE-HOST-WIND-NATIVE-STOCK.json';e=J(E);assert H(E)=='5096d5fce6cb99441269d18db431e93bb185570ac4b1b9c5e6fc1ec2da0c7041';s=J(D/'native-actual-agefill-f148-macro-v1/SCOPE.json');q=s['actualExactOriginalAgeFillSourceTarget'];g='age-fill leaf';n=e['expectedOrgansByGroup'][g];f=148;lookup=collections.defaultdict(list)
for k,hh in e['sourceScalarAttributeHashes'][g].items():lookup[n*4,hh].append((g,k))
lookup[n*12,e['actualExpectedSourceMeasuredStationPoseHashes'][g]['148']].append((g,'points'));nw=e['expectedWoodVertices'];lookup[nw*12,e['oldAndNewSourceWoodPoseHashes']['new']['148']].append(('wood','points'));lookup[nw*4,e['newExactWoodRouteFieldSHA256']].append(('wood','route'));lookup[114*12,e['newExactWindReferencePoseHashes']['148']].append(('control','points'))
raw,attr,curve,donor=read_native({g:n},lookup,{})
w=wind.deformed(raw['wood','points'].reshape(nw,3),raw['wood','route'],raw['control','points'].reshape(114,3),f);b=q['parentBase'];nn=q['parentSide'];u=q['parentSectionFraction'];P0=w[b:b+nn].astype('f8');P1=w[b+nn:b+2*nn].astype('f8');R0=(1.-u)*P0+u*P1;C=R0.mean(0);p0=raw[g,'points'].reshape(n,3);anchor=(p0+wind.wind_offsets(p0,f))[q['originalRow']].astype('f8');i=q['originalRow']
phi=float(raw[g,'Wind and phyllotaxis phase'][i]);ang=attr[g,'Station attitude'][i].astype('f8');ang[0]+=.086*math.sin(f/24.*5.16+phi);ang[2]+=.041*math.sin(f/24.*7.22+phi*2.64);x,y,z=ang;cx,cy,cz=map(math.cos,(x,y,z));sx,sy,sz=map(math.sin,(x,y,z));rot=np.array(((cz*cy,cz*sy*sx-sz*cx,cz*sy*cx+sz*sx),(sz*cy,sz*sy*sx+cz*cx,sz*sy*cx-cz*sx),(-sy,cy*sx,cy*cx)))
def ease(x):t=np.clip(x,0,1);return t*t*(3.-2.*t)
b0,op,e0,cl,sc=[float(raw[g,k][i]) for k in ('Start frame','Open span','Exit frame','Senescence span','Specimen scale')];scale=sc*ease((f-b0)/op)*ease((e0-f)/cl);basis,alt=next(iter(donor.values()));pts=anchor+basis.astype('f8')@rot.T*scale;tip=pts[np.argmax(np.linalg.norm(pts-anchor,axis=1))];L=float(np.linalg.norm(tip-anchor));allpts=np.vstack((P0,P1,R0,pts));par=P1.mean(0)-P0.mean(0);hostLen=float(np.linalg.norm(par));par/=hostLen;ld=(tip-anchor)/L;side=np.cross(par,ld);side/=np.linalg.norm(side)
# Original authored host segment and exact original leaf. Physical camera
# fit uses measured per-candidate right/up bounds and full depth. Here the
# pure source geometry shows why the old leaf-only distance loop was unsafe.
def fit(direction):
 up=np.array((0.,0.,1.));right=np.cross(up,direction)
 if np.linalg.norm(right)<1e-6:right=np.cross(np.array((0.,1.,0.)),direction)
 right/=np.linalg.norm(right);upper=np.cross(direction,right);O=allpts.mean(0);p=allpts-O;axes=np.stack((right,upper,direction),axis=1);uvw=p@axes;lo=uvw.min(0);hi=uvw.max(0);center=(lo+hi)/2.;aim=O+axes@center;local=uvw-center;hy=24./(2*65.);hx=hy*360./640.;need=np.maximum(np.abs(local[:,0])/(.84*hx),np.abs(local[:,1])/(.84*hy));dist=float(np.max(local[:,2]+np.maximum(need,.002))*1.04+.002);screen=.5+local[:,:2]/(2*np.array((hx,hy))[None,:]*(dist-local[:,2])[:,None]);oldaim=.62*anchor+.38*tip;oldlocal=(allpts-oldaim)@axes;oldmax=max(.12,L*65./(24.*360./640.)*.75)*(1.14**17);oldscreen=.5+oldlocal[:,:2]/(2*np.array((hx,hy))[None,:]*(oldmax-oldlocal[:,2])[:,None]);leaf=screen[-len(pts):];return {'actualFullStoredSourceBoundsNDC':[float(screen[:,0].min()),float(screen[:,0].max()),float(screen[:,1].min()),float(screen[:,1].max())],'actualFullStoredSourceFitDistanceM':dist,'actualOldLeafBasedMaximumDistanceM':oldmax,'oldSourceCandidateAtMaxDistanceNDC':[float(oldscreen[:,0].min()),float(oldscreen[:,0].max()),float(oldscreen[:,1].min()),float(oldscreen[:,1].max())],'originalFullLeafProjectedPixelsApprox':[float(np.ptp(leaf[:,0])*360),float(np.ptp(leaf[:,1])*640)],'actualSourceCenteredCameraAimM':[float(x) for x in aim]}
r={'kind':'Actual exact stored native corrected early host section / leaf geometry and source-only projection analysis; actual optical fit not yet native evaluated','actualSourceRawSHA256':H(RAW),'actualPhysicalHostRingBaseIndex':b,'actualParentRingsSourceDisplacementAndSectionLengthM':hostLen,'actualParentRingCentersM':[[float(x) for x in p] for p in (P0.mean(0),P1.mean(0))],'actualOriginalLeafSourceWorldExtentM':L,'actualSourceLeafScale':float(scale),'actualStoredSourceLeafAndFullHostRingBoundsExtentM':[float(x) for x in np.ptp(allpts,axis=0)],'actualOriginalFullSourceLeafBasisDonorSHA256':h(basis),'actualOriginalSourcePointAnchorM':[float(x) for x in anchor],'actualSourceViewCandidates':[fit(side),fit(-side)],'nativeStarted':False}
p=Q/'ACTUAL-F148-STORED-SOURCE-FULL-HOST-LEAF-BOUNDS.json'
with p.open('x') as y:json.dump(r,y,indent=2,sort_keys=True);y.write('\n')
print(H(p),json.dumps(r,indent=2))
