"""Distinct narrower tubular Rhodo bell source, actual local support unchanged."""
import argparse,pathlib,shutil
p=argparse.ArgumentParser();p.add_argument('base',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);a=p.parse_args();assert not a.output.exists();shutil.copytree(a.base,a.output,ignore=shutil.ignore_patterns('__pycache__'))
o=a.output/'organs.py';s=o.read_text();old='''   radial=r+pouch+free*(.0032*lobe-.0030*(1-lobe)**1.4)+.00045*free*math.sin(11*a+roll)
   depth=zz+free*(.0016*lobe-.0058*(1-lobe)**2-.0017*notch)+.00045*free*math.sin(7*a+roll)'''
new='''   radial=r+pouch+free*(.0032*lobe-.0030*(1-lobe)**1.4)+.00045*free*math.sin(11*a+roll)
   # A genuinely tubular-campanulate 3.8–4.1cm nominal mouth fits the
   # dense 19-flowered species truss better than a broad 4.7cm trumpet.
   # Preserve original near-basal nectar pouches and biological axial length.
   narrowing=.205*smooth_cam((zz-.009)/.029)
   radial=.004+(radial-.004)*(1-narrowing)
   depth=zz+free*(.0016*lobe-.0058*(1-lobe)**2-.0017*notch)+.00045*free*math.sin(7*a+roll)'''
assert s.count(old)==1;s=s.replace(old,new);o.write_text(s)
