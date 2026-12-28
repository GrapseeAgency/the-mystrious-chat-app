# Eucalyptus actual linked mature canopy source handoff

Not standalone: use exact E5 crown_modules.py/architecture, original branch arrays and existing source numerical helpers. Original source ledger 1,336 axes, 940 linked owner meshes, 2,137 fixed source stations. Ledger af568aa8d45664d5badfd6d592e4303b61c9ddbc638d0461e8662e492eee4ad5; original architecture8093f2a2cb65aa96b3cd549bb6ef9c8687d618c7ddddc95d57a0491a4162f479. Original live count 41/1493/2055/2137 at age13.2/23.2/27.5/34.2, 1042/1013 variants at f423.

V728 exact original shared leaf geometry: capture original Template.stem and broad_leaf calls via wrappers that invoke originals, exact verified old vertices/faces/material/lengths. Original 11 twig identities per template and 264 wood vertices/220 wood faces exact. For each actual host path, n=max(2,int(C.path_length(path)/.070)), paired s=0..2*n−1, t=.12+.83*(s//2+.50)/n. Original start,axis,L,width,roll retained. Actual tube centers X.reshape(4,6,3).mean(1); q=3*t;j=min(2,int(q));c=cent[j]*(1-(q-j))+cent[j+1]*(q-j), tangent=unit(cent[j+1]-cent[j]); side=unit(start-C.path_at(path,t));side=unit(side-tangent*(side@tangent)). V7281 prescribed whole opposite pair rotation around literal actual tangent:
variant0 pair-first 0:+30°,6:+30°,10:+15°,12:−45°,56:−45°,76:+90°; 46,48,64,78 zero. Pair74/75 originally held; V7282 actual same host8 node t=t0-.01 (3.187mm proximal, exact float, NOT literal .62875) both opposed actors, original old side/tangent then minimal Rodrigues mapping to new actual tangent. Variant1 8:+30°,16:−15°,32:+60°,74:−15°;36,48,72,76 zero. Rotate both side and old axis; true source seat via actual ray both host diagonals:
```python
seat=c+side*(minray-min(.00004,.08*minray))
pet=min(.016,.115*L);blade=L-pet;S=12
# petiole rings u=(0,.22,.55,1), z=u*pet
# radius=.00085*(1-u)+.00040*u
# blade u=(.035,.10,.20,.34,.49,.64,.78,.88,.95,1)
# z=pet+blade*u
width=max(.000045,.5*old_width*sin(pi*u)**.80)
height=.000085+.00004*sin(pi*u)+.00022*exp(-u/.05)
# per angular k
a=tau*k/12;x=width*cos(a);y=height*sin(a)
# blade only:
x*=1+.035*sin(5*u)*cos(a)
y+=.0015*sin(pi*u)*(1-cos(a)**2)-.002*u*u+copysign(.00012*exp(-(x/.00060)**2)*sm(u/.08)*sm((1-u)/.10),sin(a))
d=unit(axis);theta=acos(side@d);rotationAxis=unit(cross(side,d));U=unit(d-side*(side@d))
_,v,w=C.basis(d.tolist());Y0=unit(cross(d,C.ring(v,w,roll)));X0=unit(cross(Y0,d))
# pet:
q=z/pet;center=pet*(sin(theta*q)/theta*side+(1-cos(theta*q))/theta*U)
R=Rodrigues(rotationAxis,-theta*(1-q));world=seat+center+x*(R@X0)+y*(R@Y0)
# blade:
center=pet*(sin(theta)/theta*side+(1-cos(theta))/theta*U)
world=seat+center+d*(z-pet)+x*X0+y*Y0
```
Handle zero theta straight. Closed ring quads with reversed root cap/tip cap, each donor168v158f. Local both templates clear actual host/self/peers, original full actor count 90+90. Final raw c8d7f10087fb6631ca50a619de0c85983d8850a2315b6618145c3842a91c4f92 / bbf847e025fb54ad138582e7ed26641d903eddadc881724d71ff88f27e24fa7c. V7291 exact combined prototype, each15384v/14440f/101 separately closed oriented shells, 11 original wood+90 leaves, actual Euler202. Source vertex f64 103a51d8c9f7d6e4e410a729f6b258359ea85491e2f0a453d0c75a610b8b518a / d4ad883fe8abb1841d1a0bb7420d04a8751f7099e20bf7ce6c5e64fca53056a1; common face JSON SHA f1f1a17f97a3505b0bbbcbaaa813d1668b43dca36abd7fc335f409f811022803; roles SHA5f2781b4f2c06a6875056b7a5868dcd3d39cff048119388b0c59fa82ae8cc6e3. Actual 220 wood/4860 upper/4950 lower/4410 living petiole faces; original source ID point/face fields. V7291 receipt0078176132d0a96f4a5073c2e72f61048e0a48bc37fbee9a3e9c3c9ae44e8c4f. 
V7311 actual root support all original 2137 station IDs across 940 axes. Full T,V are exact recovered branch thin/full if in original branches, otherwise original tubular 6 rings, S=4 if shoot else8. Use original source section:
```python
p=b.at(t);u=unit(b.at(min(1,t+.017))-b.at(max(0,t-.017)));v=unit(cross(u,[0,0,1]if abs(u[2])<.89 else[0,1,0]));w=unit(cross(u,v))
ct=T.reshape(N,S,3).mean(1);cv=V.reshape(N,S,3).mean(1)
side=unit(v*cos(phi)+w*sin(phi));q=t*(N-1);j=min(N-2,int(q));f=q-j;assert j>=1
cen=cv[j]*(1-f)+cv[j+1]*f
rr=[V[j*S+k]*(1-f)+V[(j+1)*S+k]*f-cen for k in range(S)]
k=max(range(S),key=lambda k:unit(rr[k])@side);ix=j*S+k;iy=(j+1)*S+k
thin=T[ix]*(1-f)+T[iy]*f;full=V[ix]*(1-f)+V[iy]*f
rad=unit(rr[k]);rad=unit(rad-u*(rad@u));new_direction=unit(u*turn+rad*.82)
```
Tube original radius=(1-t)*b.r0+t*b.r1, cap offsets ±u*min(radius,.045)*.16, ring a=k*tau/S+.074*sin(t*4+b.id*.07), d=(v*cos(a)+w*sin(a))*radius*(1+.068*sin(3*a+b.id*.19)+.025*cos(5*a-2*t)); V=p+d,T=p+.018*d. Exact original quad/cap F. New separate source root fields thin/full and native Vector direction to_track_quat('Z','Y').to_euler(), repeated original axis birth. Native V730 only prototype pointers in copied groups, V7311 copies old point mesh/group, adds new attributes, keeps original source attrs and clock immutable, SetPosition before crown_tone store: thin+(full−thin)*(.26+.74*clip((Age−axis_birth)/8)); corrected rotation named attr. Old group/mesh keep fake user. Never realize GN. Exact source root rows a375bfd137b1ef63c5de64bb330e94f5bb36b6e58ab2df34a9477f55806251f6, stats802b0df532bafd194f5012b29c20ffb063ba06a71c7103f6497aaa8e16c7f87e, f423 contact df3601d7fdabfecd5431dbcfc33dfce5efd49e7f14ca64707bd6362741dab3af. 5726 exact sampled root contacts, no hold root only. V7321 whole same-host nonroot conservative roll envelope held 4569 possible (not verified collision), f423 1649/2055 possible; receipt1406b0ea1bc8ce1043f05c6626580b995d4c805a4ea37c018f8df8e44673301a, hold3a9718f8e4dd299655648837e17342dc5fc1f1b882551afda19ac4d8b15df18f. Actual future roll-aware stock: per prototype exact f32 BVH both diagonal triangulations, per actual instance inverse matrix times host_eval.matrix_world map host evaluated triangle verts into prototype local, overlap BVH and exact SAT; only original first root faces0..5/root cap18 may contact. Original station names/clock/matrix/point data verified, match actual 2055 instances without realization. No cross-instance, wind or native acceptance. This handoff is reproducible source fragments, not complete executable or binary.
