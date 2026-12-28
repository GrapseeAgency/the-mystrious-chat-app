from pathlib import Path
p=Path(__file__).with_name('derive_v701_current_actual_isometric_row_strip.py')
s=p.read_text()
s=s[:s.index('rows=[]')]
s=s.replace('ids={1001875,1004161,1002483,1001761,1000884}','ids={1001875,1002483,1001761}')
start=s.index(' mov=np.any')
end=s.index(' thickerr=',start)
s=s[:start]+''' mov=np.any((grid_angle.reshape(M)[I[:h]]>1e-12)&(weights[:h]>0),axis=1)
 oldmid=(cut[:h]+cut[h:])*.5
 oldpn=unit(cut[h:]-cut[:h])
 tris=triang(x['actual_refined_closed_faces'])
 tris=tris[np.all(tris<h,axis=1)]
 def differential(mid):
  accum=np.zeros_like(mid)
  for tri in tris:
   a,b,c=tri
   cross=np.cross(mid[b]-mid[a],mid[c]-mid[a])
   ref=oldpn[tri].sum(axis=0)
   original=np.cross(oldmid[b]-oldmid[a],oldmid[c]-oldmid[a])
   if np.dot(original,ref)<0:cross=-cross
   normp=np.linalg.norm(cross)
   if normp<1e-14:continue
   cross/=normp
   for j in range(3):
    i,k,l=tri[j],tri[(j+1)%3],tri[(j+2)%3]
    u,w=mid[k]-mid[i],mid[l]-mid[i]
    ang=math.atan2(np.linalg.norm(np.cross(u,w)),np.dot(u,w))
    accum[i]+=cross*ang
  return unit(accum)
 oldn=differential(oldmid);newn=differential(newmid)
 normaldot=[]
 for i in np.flatnonzero(mov):
  axis=np.cross(oldn[i],newn[i]);ss=np.linalg.norm(axis);cc=float(np.clip(np.dot(oldn[i],newn[i]),-1,1))
  assert cc>-.999999
  newpn[i]=rot(oldpn[i],axis/ss,math.atan2(ss,cc)) if ss>1e-12 else oldpn[i]
  normaldot.append(float(np.dot(newpn[i],newn[i])))
 v=np.concatenate((newmid-newpn*thickness[:,None]/2,newmid+newpn*thickness[:,None]/2))
 v[:h][~mov]=cut[:h][~mov];v[h:][~mov]=cut[h:][~mov];assert np.array_equal(v[:h][~mov],cut[:h][~mov])and np.array_equal(v[h:][~mov],cut[h:][~mov])
'''+s[end:]
s=s.replace("'amplitude':amplitude,","'amplitude':amplitude,'min_transported_normal_to_mid_normal':min(normaldot),")
exec(compile(s,str(p),'exec'))
for r in olds:
 if r['patch_id'] not in ids:continue
 x=refs[r['patch_id']];bb=basis(r,x)
 for a in (.70,.55,.40):
  q=transform(r,x,bb,a)
  print(r['patch_id'],json.dumps(q,sort_keys=True),flush=True)
  if q['local_candidate_pass']:break
