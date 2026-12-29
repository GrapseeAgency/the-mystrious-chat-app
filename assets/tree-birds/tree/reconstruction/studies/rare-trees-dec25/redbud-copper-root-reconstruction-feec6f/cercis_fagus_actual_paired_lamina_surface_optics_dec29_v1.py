"""Species-aware actual paired leaf exterior source roles and optical material
controls. Literal source upper/lower/rim and petiole geometry, pigment and
original seasonal curves remain unchanged. No extra leaf actors or fake
canopy occupancy. Native consumer may make a distinct underside material
copy; natural softer pale underside is a restrained artistic adjustment,
not measured optical coefficients or native acceptance."""
import argparse,json
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need
from cercis_fagus_mature_paired_lamina_source_bank_dec29_v1 import load_bank
D=Path(__file__).resolve().parent
P={'rising-sun-redbud':('REDBUD-ACTUAL-MATURE-ORIGINAL-LAMINA-PAIRED-SOURCE-V2-DEC29.json','2746ffca33798db9c91173dd88e33dac1568c19b17b0bb2390cf309bf6de6acb',.10,1.075,.58,.035),'copper-beech':('COPPER-ACTUAL-MATURE-ORIGINAL-LAMINA-PAIRED-SOURCE-V2-DEC29.json','fa7f0d01478f327ac225ebdf41d089b30981ddbe34ab37af7faae09300fcaa46',.14,1.05,.56,.045)}
def role(d):
 N=d['originalUpperPointCount'];M=d['laminaPointCount'];need(M==2*N,'actual matched paired source')
 r=[]
 for face in d['faces']:
  f=np.asarray(face)
  if np.all(f<N):r.append(0)
  elif np.all((f>=N)&(f<M)):r.append(1)
  elif np.all(f<M):need(np.any(f<N) and np.any((f>=N)&(f<M)),'actual paired blade rim');r.append(2)
  elif np.all(f>=M):r.append(3)
  else:raise ValueError('unexpected original paired lamina/petiole surface mixture')
 return np.asarray(r,dtype='<i4')
def donor_roles(species):
 d,t,pins=load_bank(species);return d,[role(r) for r in d],pins
def add_paired_surface_roles(species,vals):
 d,rr,pins=donor_roles(species);rows=[]
 for z,R,vr,fr in zip(d,rr,vals['paired_lamina_donor_vertex_ranges'],vals['paired_lamina_donor_face_ranges']):
  need(np.array_equal(z['open'],vals['paired_lamina_open'][slice(*vr)]) and np.array_equal(z['fold'],vals['paired_lamina_fold'][slice(*vr)]) and np.array_equal(z['color'].astype('<f4'),vals['paired_lamina_color'][slice(*vr)]),'actual literal original donor geometry/material unchanged')
  a,b=fr;off=vals['paired_lamina_polygon_offsets'];flat=vals['paired_lamina_polygon_indices'];need(np.array_equal(np.concatenate([np.asarray(f)+vr[0] for f in z['faces']]),flat[off[a]:off[b]]),'actual paired face lineage exact')
  rows.append(R)
 out=np.concatenate(rows);need(len(out)==len(vals['paired_lamina_component']),'all actual original face roles')
 need(np.array_equal((out==3).astype('<i4'),vals['paired_lamina_component']),'exact original petiole face assignments unchanged')
 vals['paired_lamina_actual_exterior_role']=out
 return {'actualSurfaceRoleSHA256':F(out,'<i4'),'actualFaceRoles':{'upper':int(np.sum(out==0)),'lower':int(np.sum(out==1)),'rim':int(np.sum(out==2)),'originalPetiole':int(np.sum(out==3))},'actualOriginalSourceColorShapeAndClockUnchanged':True}
def underside_copy(material,species):
 """Native consumer only; call on validated original lamina material.
 Preserve seasonal pigment output and translucent path by deriving optical
 tint from actual original animated shader color. Never modify original
 material; no geometry, alpha or transparency-mask change."""
 import bpy
 _,_,blend,gain,rough,coat=P[species]
 m=material.copy();t=m.node_tree;need(t is not material.node_tree,'distinct original donor material copy')
 p=t.nodes.get('Principled BSDF');need(p is not None and len(p.inputs['Base Color'].links)==1,'original leaf lamina pigment source')
 src=p.inputs['Base Color'].links[0].from_socket;targets=[l for l in src.links if l.to_node==p and l.to_socket==p.inputs['Base Color'] or l.to_node.bl_idname=='ShaderNodeBsdfTranslucent' and l.to_socket.name=='Color'];need(len(targets)==2,'original seasonal color feeds reflected and transmitted surface')
 neutral=t.nodes.new('ShaderNodeRGBToBW');neutral.label='Actual original seasonal hue luminance';t.links.new(src,neutral.inputs[0])
 mix=t.nodes.new('ShaderNodeMixRGB');mix.blend_type='MIX';mix.label='Subtle abaxial color, still original seasonal pigment';mix.inputs[0].default_value=blend;t.links.new(src,mix.inputs[1]);t.links.new(neutral.outputs[0],mix.inputs[2])
 light=t.nodes.new('ShaderNodeMixRGB');light.blend_type='MULTIPLY';light.label='Subtle lower leaf diffuse lightness';light.inputs[0].default_value=1.;light.inputs[2].default_value=(gain,gain,gain,1);t.links.new(mix.outputs[0],light.inputs[1]);light.use_clamp=True
 for l in targets:socket=l.to_socket;t.links.remove(l);t.links.new(light.outputs[0],socket)
 need(not p.inputs['Roughness'].is_linked and not p.inputs['Coat Weight'].is_linked,'original lamina reflection control')
 p.inputs['Roughness'].default_value=rough;p.inputs['Coat Weight'].default_value=coat
 m['paired lamina optical surface']='Actual original animated cultivar pigment and backlighting, subtler diffuse lower surface; original geometry and shader retained.'
 return m
def main():
 pa=argparse.ArgumentParser();pa.add_argument('species',choices=P);pa.add_argument('out',type=Path);a=pa.parse_args();need(not a.out.exists(),'distinct source result')
 d,R,pins=donor_roles(a.species);name,h,blend,gain,rough,coat=P[a.species];need(H(D/name)==h,'exact actual paired donor source')
 rows=[]
 for z,r in zip(d,R):
  N=z['originalUpperPointCount'];M=z['laminaPointCount'];X=z['open'];Y=z['fold'];need(np.array_equal(z['color'][:N],z['color'][N:M]),'original upper/lower source body tint intact')
  counts=[int(np.sum(r==i)) for i in range(4)];need(counts[0]==counts[1] and all(c>0 for c in counts),'actual matched upper and lower quads and real rim/petiole')
  # Continuous existing fold geometry material IDs stay on exact same
  # faces; true one-sided donor area, not added or duplicated visual area.
  area=[]
  for w in (0.,.25,.5,.75,1.):
   P0=X*(1-w)+Y*w;A=0.
   for f in np.asarray(z['faces'],dtype=object)[r==0]:
    V=P0[list(f)];A+=sum(np.linalg.norm(np.cross(V[j]-V[0],V[j+1]-V[0]))*.5 for j in range(1,len(V)-1))
   area.append(A)
  need(all(v>0 for v in area),'actual physical lamina area')
  rows.append({'group':z['group'],'blade':z['blade'],'actualOriginalSurfaceRoleCounts':counts,'actualSourceRoleSHA256':F(r,'<i4'),'actualSourceOriginalOpenSHA256':F(X,'<f8'),'actualSourceOriginalFoldSHA256':F(Y,'<f8'),'actualSourceOriginalBodyTintSHA256':F(z['color'],'<f4'),'actualOneSidedAreaM2AtOriginalSourceFoldInterpolation':area,'actualOriginalClockKeys':z['foldKeys']})
 q={'kind':'Actual paired lamina surface role and restrained underside optical material copy. Original growth/season pigment and all original geometry/actor identities unchanged; no new foliage or production optics.','species':a.species,'pins':pins,'actualRows':rows,'artisticOpticalControl':{'abaxialNeutralMix':blend,'abaxialLinearGain':gain,'abaxialRoughness':rough,'abaxialCoat':coat},'nativeStarted':False,'actualWholeHostPeerVeinWindAndNativeHeld':True}
 a.out.write_text(json.dumps(q,sort_keys=True,indent=2)+'\n');print(H(a.out),len(rows),np.sum([x['actualOriginalSurfaceRoleCounts'] for x in rows],axis=0).tolist())
if __name__=='__main__':main()
