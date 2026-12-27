"""Exploratory actual branch collar source: shift the young parent aperture
toward actual local child/parent surface intersection before shortening its
throat. This is a held scout, not accepted geometry or native authorization."""
import argparse,hashlib,json,pathlib,shutil
p=argparse.ArgumentParser();p.add_argument('--previous',required=True,type=pathlib.Path);p.add_argument('--output',required=True,type=pathlib.Path);p.add_argument('--progress-factor',required=True,type=float);p.add_argument('--shift-dose',required=True,type=float);a=p.parse_args();assert .4<=a.progress_factor<=1.3 and 0<a.shift_dose<=1.
a.output.mkdir(exist_ok=False)
for f in a.previous.glob('*.py'):shutil.copyfile(f,a.output/f.name)
f=a.output/'vascular_skin_final.py';s=f.read_text()
old='   live=max(.10,min(1.,(1+1.3*progress)*(.78*dp+.22*dc)))'
new=f'''   # Candidate narrowed throat only on the seven real recovery axes.
   juvenile_window=smooth((frame-65)/28)*(1-smooth((frame-115)/19))
   slope=1.3-(1.3-{a.progress_factor!r})*juvenile_window if hasattr(a,'_living_parent_support') else 1.3
   live=max(.10,min(1.,(1+slope*progress)*(.78*dp+.22*dc)))'''
assert s.count(old)==1;s=s.replace(old,new)
old='      u=c.station+(u-c.station)*min(1.,factor)';new=f'''      shift=0.
      if hasattr(c,'_living_parent_support'):
       # The entering child tangent meets the actual living parent bark at
       # a longitudinally displaced point. The aperture follows that actual
       # oblique seat, not a centered adult rectangle.
       _,pt,pr=self.paths[i].at(c.station);ct=self.paths[child].at(0.)[1]
       alignment=dot(ct,pt);sine=math.sqrt(max(.03,1-alignment*alignment))
       pd=depth[i] if i in depth else depth_fraction(self.axes[i],frame)
       physical=pr*pd*alignment/(self.paths[i].length*sine)
       cap=.30*(h['hi']-h['lo'])
       shift=max(-cap,min(cap,physical*{a.shift_dose!r}))*smooth((cf-.04)/.25)*smooth((frame-65)/28)*(1-smooth((frame-115)/19))
      u=c.station+(u-c.station)*min(1.,factor)+shift'''
assert s.count(old)==1;s=s.replace(old,new);compile(s,str(f),'exec');f.write_text(s)
print(json.dumps(dict(scope='Exploratory held source, actual corridor raw cross screen required',progress_factor=a.progress_factor,shift_dose=a.shift_dose,vascular_source_sha256=hashlib.sha256(f.read_bytes()).hexdigest()),sort_keys=True))
