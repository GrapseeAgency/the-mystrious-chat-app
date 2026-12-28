# Colorado blue spruce actual living terminal collar and scale source handoff
Dependencies: exact original D6 P=build('spruce'), B=blueprint(P,'spruce'), original thin/full arrays, original source clock and hierarchy. Do not replay artificial upstream cap R572 rejected. R5721 true actual living prefix 14 sampled dates positive areas and zero strict local intersections: receipt 1df09845d0f480d67aa0241ee7f13745b0dfa9ea5bfd5ffe88c9547b4ffa7a11. No native.

S=32. Exact current world ring and hierarchical affine:
```python
id=B['rings'][j]['owner'];o,h=affine(id,age);g=clip(age/34.2,0,1);g=g*(.60+.40*g);Q=thin[j*S:(j+1)*S]+g*(full[j*S:(j+1)*S]-thin[j*S:(j+1)*S]);return o+h*(Q-np.asarray(P.xyz(id)))
```
Affine from original chain root→id, o=0,h=1, if parent>=0 add np.asarray(parent.at(b.socket))*h; each h*=max(.000035,float(smooth((age-b.birth)/b.extension))). For parent i in first seven original leaders:
```python
after=P.axes[P.main[i+1]]
j=max(ring idx owner parent) # pseudocode index lookup from original blueprint
# actual witness ages after.birth+.015 and after.birth+.08
O=ring(j,age);Q=ring(j+1,age);C=O.mean(0);q=Q.mean(0);r=max(norm(Q-q));old=max(norm(O-C));a=min(.95,1.3*r/old);assert a<.95
I=C+(O-C)*a;T0=I*(2/3)+Q*(1/3);T1=I*(1/3)+Q*(2/3)
# end = greatest ring index owned by after
prefix=[ring(z,age)for z in range(j+1)];suffix=[ring(z,age)for z in range(j+1,end+1)];V=np.vstack(prefix+[I,T0,T1]+suffix);N=end+4
F=[(r*S+k,r*S+(k+1)%S,(r+1)*S+(k+1)%S,(r+1)*S+k)for r in range(N-1)for k in range(S)]+[tuple(range(S-1,-1,-1)),tuple((N-1)*S+k for k in range(S))]
changed=np.arange((j+1)*S,(j+4)*S)
```
True original basal cap, current next-leader endpoint; original ring coordinates and clocks exact. Verify closed Euler2; both triangulations against literal full living prefix, exclude only shared topology vertex. Original bud gate birth=b.birth+b.extension-.075, retire=after.birth+.12, size=.0064+.00057*i. R5733 separately built 20 actual physical scales per terminal through four original dates (28 terminal states, 560 witnesses), dry scales persist after active retirement; exact receipt a4bfc01a20cc7f5bfca24e3105500645431345952383f0923c83cde9f7a95f94. R5734 direct needle conservative clearance across these 28 dates min .312mm, receipt e69e8df7446186645e2698f8a4d3d1a66b8e584d21e4e28a1fe4730c894dec4d. Direct needle bound per original prototype j/5: rad=.037*(1-t)^.52+.0016; R[j]=max(hypot(rad*cos(.78+k*tau/4),rad*.89*sin(.78+k*tau/4)+.076*t²) for k0..3); five segment spheres at world seat+direction*l*(j+.5)/5, radius=l*hypot(.1,max(R[j],R[j+1])). World exact J.state local p,length: o+h*p, l*=h; use original direction; compare both scale diagonals exact point-triangle distances. Linked, new R568 needles, wind, older scar and full lifecycle are not qualified.
