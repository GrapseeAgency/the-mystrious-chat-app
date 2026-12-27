"""Correct one pre-existing true petiole raw-face seat in the T source."""
import pathlib,argparse,shutil
p=argparse.ArgumentParser();p.add_argument('base',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);a=p.parse_args();assert not a.output.exists();shutil.copytree(a.base,a.output,ignore=shutil.ignore_patterns('__pycache__'))
o=a.output/'plant_graph.py';s=o.read_text();token='def rhodo(a):';assert s.count(token)==1
s=s.replace(token,'''# Original S2 and T both showed site4666 at f221 0.483mm exterior on
# the second actual quad diagonal. Inset only this real petiole's two
# bracketing native shape-date pivots by 0.15mm; all other sites unchanged.
EARLY_PETIOLE_RAW_CORRECTION['rhododendron-arboreum'][36]={1:0.,209:0.,217:.00015,225:.00015,233:0.,720:0.}

'''+token);o.write_text(s)
