#!/usr/bin/env python3
"""Independent restored-source candidacy, no bpy/native launch."""
import argparse,hashlib,json,sys,time
from pathlib import Path
import numpy as np
from living_crown_occupied_node_taper_dec30_v1 import LivingCrown
HERE=Path(__file__).resolve().parent
REV={'rising-sun-redbud':'revision-c3-9-true-root-collar-continuity','copper-beech':'revision-c2-9-persistent-spray-wood-node-leaves'}
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(q):return hashlib.sha256(json.dumps(q,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('species',choices=REV);p.add_argument('out',type=Path);a=p.parse_args()
 if a.out.exists():raise RuntimeError('do not overwrite an existing receipt')
 pins=json.loads((HERE/'CERCIS-FAGUS-SECOND-FLUSH-SOURCE-PINS-DEC29-V1.json').read_text())[a.species]
 for n,want in pins.items():
  if h(HERE.parent/n)!=want:raise RuntimeError('exact restored original source differs: '+n)
 sys.path.insert(0,str(HERE.parent/a.species/REV[a.species]/'src'))
 import cambial_wood as cw
 s,tree=cw.grow_tree(a.species);rows=cw.org(a.species,s,tree);before=digest(rows);base=cw.roots_at(tree,282.)
 original_paths=hashlib.sha256(b''.join(np.asarray(x['path'],dtype='<f8').tobytes() for x in tree.values())).hexdigest()
 c=LivingCrown(cw,a.species,tree,rows);q=c.source_summary()
 c.install()
 after=cw.roots_at(tree,282.)
 if not all(np.array_equal(base[k],after[k]) and base.reach[k]==after.reach[k] and base.base[k]==after.base[k] for k in tree):
  raise RuntimeError('actual original source state changed')
 if before!=digest(rows) or before!=digest(cw.org(a.species,s,tree)):raise RuntimeError('original organ source rows changed')
 c.uninstall()
 q.update({'exactOriginalSourceCommit':'47deeecf44a86363aab8ff0331b9b2e54276dae0',
 'originalGraphPathSHA256':original_paths,'originalActorRosterAndClocksSHA256':before,
 'originalSpeciesPinnedOrdinarySourceCount':len(pins),'originalStateCentrelineBaseReachExact':True,
 'candidateModuleSHA256':h(HERE/'living_crown_occupied_node_taper_dec30_v1.py'),
 'sourceOnlyCandidacy':True,'recoveredHistoricalNative':False,
 'actualSpeciesAxisCount':len(tree),'originalOrganGroupCounts':{g:len(rr) for g,rr in rows.items()}})
 a.out.write_text(json.dumps(q,sort_keys=True,indent=2)+'\n')
 print('ACTUAL_SOURCE_LIVING_CROWN',a.species,h(a.out),q['correctedAerialFineAxes'],q['originalDonorRootRatioUnder1'],q['candidateDonorRootRatioUnder1'],flush=True)
if __name__=='__main__':main()
