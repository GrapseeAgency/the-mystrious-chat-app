#!/usr/bin/env python3
"""Two selected actual juvenile pose angle/length source trial, no Blender
or geometry/actor chronology scan. Original roots/stem and primary birth
collars exact; all existing direct child subtrees co-move by measured true
host seat frames. No collision/actor/flight/native eligibility claim."""
import argparse,hashlib,json,sys,tempfile,time
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
from audit_redbud_new_tip_actual_saved_host_donor_v1 import H,F,J,need
from recompute_reconstructed_redbud_leaf_transfer import unpack
from build_root_clear_near_groundcover_source_v3 import read_keys
from redbud_juvenile_primary_co_growth_material_subtree_v1_1_chord import CoGrowth
def main():
 t=time.monotonic();p=argparse.ArgumentParser()
 for n in ('root','master','stock','v10-author','feasibility','arc-diagnostic','out'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();need(np.__version__=='1.24.3' and a.out.is_absolute() and not a.out.exists() and H(a.master)=='d3217ad69e63b518bd982677120245dc3b717d0bae446c86ba2dbc8dab0a79b5' and H(a.stock)=='67727814670c1d0477a54ae18ad6d73fd7905d9f2fefe064eac32417de011fb5' and H(a.v10_author)=='6724bb850c18fc62e7c6fb83735360916a48865eee60c58cf277fc281fe34d6a' and H(a.feasibility)=='f70c2fa24f5f02da87ed80d574fe0ef8a21654129d5d21f5a7c5986fd75dbee9','exact old independently stock-reopened parent, actual V10.2 derivative juvenile parity and strict distal insufficiency')
 need(H(a.arc_diagnostic)=='81987c1bf7bdb75ab7baf4eb400abddeceb2e793fbe62cd43914722568380bee','actual exact original source arithmetic diagnosis');diag=J(a.arc_diagnostic);drows={(r['frame'],r['owner']):r for r in diag['actualOriginalSourceRingDataRows']};st=J(a.stock);au=J(a.v10_author);feas=J(a.feasibility);dates=(82,106);keys=au['actualPhysicalBarkRelief']['actual_new_shape_key_hashes'];need(all(keys[str(f)]['old']==keys[str(f)]['new']==st['wood']['coordinates'][str(f)] for f in dates),'actual author V10.2 juvenile source geometry identical at selected dates')
 need(max(q['actualStrictPotentialSmoothTipShorteningM'] for q in feas['actualSelectedPrimarySourceRecords'])<.011,'actual small locked-only distal source cannot correct gross premature extension')
 with tempfile.TemporaryDirectory(prefix='actual-cercis-early-cogrowth-',dir=a.out.parent) as tmp:
  raw=Path(tmp)/'actual.raw.blend';rh,rs=unpack(a.master,raw);need(rh=='0eadb7f5bf2ea730129180346178e433df356bad7f54b9ef69995ab96be6ae75','actual unchanged independently decoded source')
  deck=read_keys(raw,{str(f):st['wood']['coordinates'][str(f)] for f in dates},99506)
 S=a.root/'rising-sun-redbud';src=S/'revision-c3-9-true-root-collar-continuity/src';mat=S/'revision-c3-9-true-root-collar-continuity/actual-f282-native-primary-junction-audit-v1'
 sys.path.insert(0,str(src));sys.path.insert(0,str(mat));import cambial_wood as cw;from primary_attachment_material import material_seat,ring
 _,tree=cw.grow_tree('rising-sun-redbud');faces,meta,L=cw.wood_geom(tree);need(len(meta)==99506,'original actual indexed source geometry')
 shape=CoGrowth(tree,L,meta,cw,material_seat,ring);recs=[];held=[]
 for f in dates:
  x=deck[f];need(F(x)==st['wood']['coordinates'][str(f)],'actual old selected source pose exact')
  try:
   y,rec,trans=shape.apply(x,f)
   # Except direct child's two genuine shared transition rings (deliberate
   # blend), all original descendant wood rows retain exact rigid coordinates.
   exceptions={}
   for p in shape.prim:
    for k in shape.children[p]:
     if k in L.sockets:exceptions[k]=set(np.asarray(L.sockets[k]['transitionRings'],int).ravel())
   exact=0;checked=0
   for owner,(v0,v1,Q) in trans.items():
    ids=np.array([i for i in shape.ids[owner] if i not in exceptions.get(owner,set())],int)
    cand=(v1+(x[ids].astype(float)-v0)@Q.T).astype('<f4');need(np.array_equal(cand,y[ids]),'actual original rigid descendant rows remain exact '+owner);checked+=len(ids)
   need(np.array_equal(x[shape.protected],y[shape.protected]),'actual original roots/stem unchanged')
   for p in rec['actualOriginalPrimaryAgeRemaps']:
    need(p['actualShorteningM']>.02 and p['actualProtectedPrefixExact'],'meaningful actual near-tip physical primary shortening with original basal material prefix')
    k=p['owner'];b,n,u=L[k];newring=y[b:b+n*len(u)].reshape(len(u),n,3);rr=drows[(f,k)];need(F(newring)==rr['actualCandidateFloat32RingSHA256'] and p['actualExpectedDiscreteMappedChordLengthM']==rr['actualExpectedDiscreteMappedChordLengthM'],'actual independently reproduced original failed source desired ring geometry and measured chord expectation byte-exact')
   rec.update({'frame':f,'actualOriginalGeometrySHA256':F(x),'actualCandidateGeometrySHA256':F(y),'actualAllOriginalUnmodifiedSubtreeRigidRowsExact':True,'actualOriginalRigidDescendantRowsChecked':checked,'actualSourceLocalGeometryArithmeticPass':True});recs.append(rec)
  except (ValueError,RuntimeError,AssertionError) as e:
   held.append({'frame':f,'actualOriginalGeometrySHA256':F(x),'specificSourceFailure':str(e)});print('HELD_SAMPLE',f,str(e),flush=True)
 rec={'kind':'Actual two-date source primary co-growth first physical candidate arithmetic. Exact source old original root/stem/birth collar and child material same topology; complete contact and original actor pose/flight continuity proof pending, not native or optical acceptance','actualParentMasterSHA256':H(a.master),'actualParentStockSHA256':H(a.stock),'actualV10_2AuthorSourceSHA256':H(a.v10_author),'actualEarlierStrictDistalInfeasibilitySHA256':H(a.feasibility),'actualOriginalArithmeticDiagnosticSHA256':H(a.arc_diagnostic),'actualSourceCandidateSHA256':H(HERE/'redbud_juvenile_primary_co_growth_material_subtree_v1_1_chord.py'),'actualTwoDateSourceArithmetic':recs,'actualHeldSourceSamples':held,'held':bool(held),'nativeStarted':False,'actualActorAndContactChronologyPending':True,'artAccepted':False,'wallSeconds':round(time.monotonic()-t,3)}
 a.out.write_text(json.dumps(rec,sort_keys=True,indent=2)+'\n');print(H(a.out),len(recs),len(held),flush=True)
if __name__=='__main__':main()
