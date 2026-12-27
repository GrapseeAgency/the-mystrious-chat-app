#!/usr/bin/env python3
"""Exact V11 juvenile physical aperture source search extended to actual primary birth switch dates, including source interpolation; no native."""
import argparse,hashlib,json,sys,time,types
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
from copper_fagus_true_juvenile_aperture_search_v11 import H,F,J,need,search
from copper_beech_lower_bole_collar_source_v4_candidate import FagusLowerBoleCollar
def main():
 tick=time.monotonic();p=argparse.ArgumentParser()
 for n in ('root','raw','out'):p.add_argument('--'+n,type=Path,required=True)
 p.add_argument('--branches',nargs='+',required=True);a=p.parse_args();need(not a.out.exists() and len(a.branches)==len(set(a.branches)) and all(k.startswith('arm/') for k in a.branches),'fresh actual selected primary source diagnostics')
 from build_root_clear_near_groundcover_source_v3 import model
 base,faces,terrain,grade,parent,*_=model(types.SimpleNamespace(root=a.root,species='copper-beech',raw=a.raw,wood_csv=None));need(H(parent)=='60f7e62372408daf3de1ebce1cdebecf4c9ce4df60ad5b54aa5041388c1736c2','actual original four-sector source')
 import cambial_wood as cw
 sp,tree=cw.grow_tree('copper-beech');faces,meta,L=cw.wood_geom(tree);org=cw.org('copper-beech',sp,tree)
 sys.path.insert(0,str(a.root/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src'));from root_collar_fairing import RootCollarGeometry
 G=RootCollarGeometry(tree,L,faces);T=G.T;p4=HERE/'COPPER-FAGUS-LOWER-BOLE-COLLAR-SOURCE-V4-CANDIDATE.json';need(H(p4)=='45136eb5b9eaf26983469c263163035e3ff96ee04fa3ace59f923f7195726b56','actual exact V4 source');q=J(p4);expected={r['frame']:r['new'] for r in q['newShapeKeyHashes']}
 diag=HERE/'COPPER-FAGUS-JUVENILE-BRANCH-EMERGENCE-DIAGNOSTIC-V1.json';need(H(diag)=='8c219df61031e8ec32c312a8793d4feae29a30beb610edcf1f956ed5a16d2249','actual huge juvenile aperture diagnosis')
 bad=np.unique(T[np.asarray(q['actualV1V2ConflictTriangleIDs'],int)].ravel());protect=np.unique(T[np.isin(T,bad).any(1)].ravel());v4=FagusLowerBoleCollar(tree,L,org,base,cw,protect)
 from copper_beech_lower_bole_collar_source_v4_candidate import interp
 deck={}
 for fr,x in base.items():
  y,_=v4.apply(x,fr);need(F(y)==expected[fr],'actual exact stored V4 source pose');deck[fr]=y
 selected=[(k,L.sockets[k]['switch']) for k in a.branches];need(all(tree[k]['host']=='stem' and not tree[k]['root'] for k,_ in selected),'actual specific primary source roster');results=[]
 for k,fr in selected:
  x=interp(deck,fr);results.append(search(x,L,tree,G,k,fr))
 out={'kind':'Actual juvenile Fagus source true small measured host aperture reparameterization and whole primary anchor seated outside bark; local birth-pose contact search only, actor/whole-world/chronological proof not yet performed; native and optics pending','actualV4SourceProofSHA256':H(p4),'actualJuvenileRootCauseDiagnosticSHA256':H(diag),'actualBirthPoseSearchRows':results,'actualFullWorldAndActorReplayRequired':True,'held':any(r['actualSelectedParameters'] is None for r in results),'nativeStarted':False,'wallSeconds':round(time.monotonic()-tick,3)}
 a.out.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(H(a.out),not out['held'],flush=True)
if __name__=='__main__':main()
