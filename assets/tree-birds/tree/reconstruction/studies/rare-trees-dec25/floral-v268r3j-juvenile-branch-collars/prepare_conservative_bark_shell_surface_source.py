"""Actual two-diagonal source bark shell correction: bracket the current
subdivision face on both triangulations and place thin shell bottom below
both surfaces, top gently outside both. Filter uncertain wide patches."""
import argparse,hashlib,json,pathlib,shutil,re
p=argparse.ArgumentParser()
for k in ('previous','previous-manifest','output','manifest'):p.add_argument('--'+k,type=pathlib.Path,required=True)
p.add_argument('--revision',required=True);a=p.parse_args()
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
m=json.loads(a.previous_manifest.read_text());assert all(sha(a.previous/n)==h for n,h in m['prepared_source_sha256'].items());a.output.mkdir(exist_ok=False)
for n in m['prepared_source_sha256']:shutil.copyfile(a.previous/n,a.output/n)
f=a.output/'physical_bark_flakes.py';s=f.read_text()
old='def mix(a,b,c,w):return tuple(a[i]*w[0]+b[i]*w[1]+c[i]*w[2]for i in range(3))'
new=old+'''
def ray(t,o,d):
 p=t[0];e1=sub(t[1],p);e2=sub(t[2],p);h=cross(d,e2);den=dot(e1,h)
 if abs(den)<1e-14:return None
 ss=sub(o,p);u=dot(ss,h)/den;x=cross(ss,e1);v=dot(d,x)/den;tt=dot(e2,x)/den
 return tt if u>=-1e-8 and v>=-1e-8 and u+v<=1+1e-8 else None
'''
assert s.count(old)==1;s=s.replace(old,new)
old="""   row['weights']=tuple(weights);row['actual_half_size_m']=size;new.append(row)"""
new="""   # Actual alternate quad triangulation has a finite surface uncertainty.
   # Keep only naturally near-planar substrate where a thin physical shell
   # can sit on both possible diagonals without inflated thickness.
   row['weights']=tuple(weights);row['actual_half_size_m']=size
   bounds=[self.bracket(adult,fp,row,mix(*P,w),n)for w in weights]
   if any(x is None or x[1]-x[0]>(.00045 if rho else .00013)for x in bounds):continue
   new.append(row)"""
assert s.count(old)==1;s=s.replace(old,new)
old=""" def positions(self,pts,date):"""
new=""" def bracket(self,pts,fp,row,q,n):
  P=self.triangle(pts,fp,row);face=self.faces[row['face']];v=row['vertex'];e=tuple(sorted((v,face[(row['corner']-1)%4])))
  prev=avg([pts[i]for i in e]+[fp[i]for i in self.edgefaces[e]])
  triangles=((P[0],P[1],P[2]),(P[0],P[2],prev),(P[0],P[1],prev),(P[1],P[2],prev))
  vals=[]
  for ts in (triangles[:2],triangles[2:]):
   hits=[v for t in ts if (v:=ray(t,q,n)) is not None]
   if not hits:return None
   vals.append(min(hits,key=abs))
  return min(vals),max(vals)
 def positions(self,pts,date):"""
assert s.count(old)==1;s=s.replace(old,new)
old="""    b=add(q,mul(n,-.00022*age if self.rho else -.00012*age))
    height=(.00022+.00083*(.5+.5*math.sin(j*1.13+row['seed']*6.3))**3) if self.rho else (.00008+.00016*(.5+.5*math.sin(j*1.13+row['seed']*6.3))**3)
    top.append(add(q,mul(n,height*age)));bottom.append(b)"""
new="""    bounds=self.bracket(pts,fp,row,q,n)
    # Juvenile collapsed shells lie strictly inside the bark. Once mature,
    # independently account for both exact possible face diagonals. No
    # floating or buried mature top even at small curved bark patches.
    lo,hi=bounds if bounds else (0.,0.)
    burial=.00022 if self.rho else .00012
    b=add(q,mul(n,lo-burial))
    height=(.00022+.00083*(.5+.5*math.sin(j*1.13+row['seed']*6.3))**3) if self.rho else (.00008+.00016*(.5+.5*math.sin(j*1.13+row['seed']*6.3))**3)
    top.append(add(q,mul(n,hi+height*age-burial*(1-age))));bottom.append(b)"""
assert s.count(old)==1;s=s.replace(old,new);f.write_text(s)
f=a.output/'author.py';s=f.read_text().replace('scene["revision"]="Fresh ','scene["revision"]="Fresh '+a.revision+' conservative actual bark surface shell seating, continued from ',1);s=re.sub(r'Young-V268R3[a-zA-Z0-9]+\.blend','Young-'+a.revision+'.blend',s);f.write_text(s)
for f in a.output.glob('*.py'):compile(f.read_text(),str(f),'exec')
a.manifest.write_text(json.dumps(dict(previous_manifest_sha256=sha(a.previous_manifest),previous_source_sha256=m['prepared_source_sha256'],prepared_source_sha256={n:sha(a.output/n)for n in m['prepared_source_sha256']},scope='Actual selected near-planar subd face both diagonal bracket, thin physical bark shell correction; source gate and actual native review pending.'),indent=2,sort_keys=True)+'\n')
