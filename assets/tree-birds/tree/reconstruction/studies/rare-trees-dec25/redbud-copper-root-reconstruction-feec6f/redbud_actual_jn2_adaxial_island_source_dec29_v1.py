"""Actual original Rising Sun cultivar donor material refinement. Preserve
the original orange/gold → yellow/light green keys, original local opening
and autumn gate, original fruit/reproductive identity and all geometry.
Only actual upper paired lamina receives tiny irregular darker green
islands; lower/rim keep same cultivar pigment without the adaxial islands.
Artist source control, not measured cultivar RHS/speckle dimensions or
claims concerning real cultivar fruit abundance. No native launch."""
import argparse,ast,json
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need
D=Path(__file__).resolve().parent;B=D.parent/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src'
S=B/'species_anatomy.py';C=B/'cultivar_leaf_pigment.py'
SOURCE='a09ff08034c62ccfa022ec45d1b985fe483f9eb2aa96afecfd78054c418f2334'
DONOR='2746ffca33798db9c91173dd88e33dac1568c19b17b0bb2390cf309bf6de6acb'
CULTIVAR_CONTROL={'cellScale':34.,'warpNoiseScale':17.,'warpAmount':.013,'innerDistance':.10,'outerDistance':.24}
def copy_material(material,surface_role):
 """Native consumer only on actual original paired donor adult lamina.
 Existing seasonal/individual age pigment action and fruit material never
 touched. Existing material remains unchanged, one distinct surface copy."""
 import bpy
 need(surface_role in ('upper','lower','rim'),'only actual paired blade surface roles; no petiole/fruit')
 need(H(S)==SOURCE,'original cultivar shader source')
 m=material.copy();t=m.node_tree;need(t is not material.node_tree,'distinct original material copy')
 def one(label):
  nodes=[n for n in t.nodes if n.label==label];need(len(nodes)==1,'literal source cultivar material node '+label);return nodes[0]
 spot=one('Green modulation within mature yellow-green lamina, not painted white spots');fleck=one('Gradual darker green mature lamina speckling');gate=one('Additive cultivar pigment with exact old season outside selected gate');mature=one('JN2: apricot to yellow-green to lighter mature lime')
 need(len(spot.inputs[0].links)==1 and len(spot.inputs[1].links)==1 and spot.inputs[1].links[0].from_socket==mature.outputs[0] and len(gate.inputs[2].links)==1 and gate.inputs[2].links[0].from_socket==spot.outputs[0],'literal original cultivar age/action source links')
 t.links.remove(spot.inputs[0].links[0])
 if surface_role!='upper':spot.inputs[0].default_value=0.
 else:
  opt=CULTIVAR_CONTROL;uv=t.nodes.new('ShaderNodeTexCoord');warp=t.nodes.new('ShaderNodeTexNoise');warp.inputs['Scale'].default_value=opt['warpNoiseScale'];warp.inputs['Detail'].default_value=2.;warp.inputs['Roughness'].default_value=.6;t.links.new(uv.outputs['Generated'],warp.inputs['Vector'])
  scale=t.nodes.new('ShaderNodeVectorMath');scale.operation='SCALE';scale.inputs['Scale'].default_value=opt['warpAmount'];t.links.new(warp.outputs['Color'],scale.inputs[0])
  add=t.nodes.new('ShaderNodeVectorMath');add.operation='ADD';t.links.new(uv.outputs['Generated'],add.inputs[0]);t.links.new(scale.outputs[0],add.inputs[1])
  islands=t.nodes.new('ShaderNodeTexVoronoi');islands.voronoi_dimensions='2D';islands.feature='F1';islands.distance='EUCLIDEAN';islands.inputs['Scale'].default_value=opt['cellScale'];islands.label='Actual upper lamina tiny irregular green islands';t.links.new(add.outputs[0],islands.inputs['Vector'])
  mask=t.nodes.new('ShaderNodeMapRange');mask.clamp=True;mask.interpolation_type='SMOOTHSTEP';mask.inputs['From Min'].default_value=opt['innerDistance'];mask.inputs['From Max'].default_value=opt['outerDistance'];mask.inputs['To Min'].default_value=1.;mask.inputs['To Max'].default_value=0.;t.links.new(islands.outputs['Distance'],mask.inputs['Value'])
  mod=t.nodes.new('ShaderNodeMath');mod.operation='MULTIPLY';t.links.new(mask.outputs['Result'],mod.inputs[0]);t.links.new(fleck.outputs[0],mod.inputs[1]);t.links.new(mod.outputs[0],spot.inputs[0])
 m['JN2 actual surface source']='Original cultivar local/season action and color preserved; tiny adaxial islands only on upper surface, source artwork not measured color.'
 return m
def main():
 p=argparse.ArgumentParser();p.add_argument('out',type=Path);a=p.parse_args();need(not a.out.exists() and H(S)==SOURCE,'original pinned cultivar material')
 manifest=D/'CERCIS-FAGUS-SECOND-FLUSH-SOURCE-PINS-DEC29-V1.json';need(H(manifest)=='321909c717dd03abbf311a62db152951a7bddf95416a202edca99a0deb160ff3','literal model pins');q=json.loads(manifest.read_text())['rising-sun-redbud'];c=str(C.relative_to(D.parent));need(q.get(c)==H(C),'actual original cultivar source pin')
 env={};exec(compile(ast.parse(C.read_text()),str(C),'exec'),env);r=D/'REDBUD-ACTUAL-MATURE-ORIGINAL-LAMINA-PAIRED-SOURCE-V2-DEC29.json';need(H(r)==DONOR,'actual original mature paired leaf donors')
 rows=[]
 for g in range(4):
  group='adult leaf '+str(g);z=next(v for v in json.loads(r.read_text())['actualRows'] if v['group']==group);N=len(z['actualPairedOpenXYZ'])//2;V=np.asarray(z['actualPairedOpenXYZ'])[:N];ext=np.ptp(V,axis=0);need(not z['held'] and F(V,'<f8')==z['originalUpperOpenSHA256'],'literal original adaxial donor anatomy')
  rows.append({'actualOriginalCohort':group,'actualOriginalOrangeGoldGreenSeasonKeys':env['keys'](g),'actualOriginalSeasonGate':env['gate'](g),'actualOriginalFleckAgeKeys':env['fleck'](g),'actualOriginalDarkGreenArtistSwatch':env['DARKEST'][g],'actualOriginalUpperDonorOpenExtentM':ext.tolist(),'artistCellSpacingAtDonorUnscaledXYM':(ext[:2]/CULTIVAR_CONTROL['cellScale']).tolist(),'artistApproxMaximumIslandDiameterAtDonorXYM':(2*CULTIVAR_CONTROL['outerDistance']*ext[:2]/CULTIVAR_CONTROL['cellScale']).tolist()})
 out={'kind':'Actual original Rising Sun JN2 cohort pigment and donor anatomy custody, no whole-crown overlaid autumn tint; restrained upper surface island material only. No claimed measured swatches or observed fruit abundance.','actualOriginalAnatomySHA256':SOURCE,'actualOriginalCultivarSourceSHA256':H(C),'actualOriginalPairedLeafSourceSHA256':DONOR,'actualRows':rows,'artisticIslandControl':CULTIVAR_CONTROL,'actualSourceReviewNextFoliageBearingSameCamera':'Inspect true twig close-up: younger leaves orange/gold, older yellow-to-light-green with small darker adaxial islands; underside soft and without those spots. Existing fruit source is modeled, not verified cultivar abundance.','actualOriginalFruitActorGeometryAndClocksUnchanged':True,'nativeStarted':False}
 a.out.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(H(a.out),len(rows))
if __name__=='__main__':main()
