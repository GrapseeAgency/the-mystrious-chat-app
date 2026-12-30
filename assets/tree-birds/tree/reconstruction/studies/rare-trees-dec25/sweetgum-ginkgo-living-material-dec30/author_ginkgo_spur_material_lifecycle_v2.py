"""Root-coordinated Blender 4.3.2 author ONLY; new separate master, no render.
No original source, prior master or prior evidence overwritten. Runtime not verified
by this script's author. Use the exact original shape-key timeline and geometry.
"""
import argparse,json,hashlib,sys
from pathlib import Path
import bpy
HERE=Path(__file__).resolve().parent
from living_material_crown import ROOT,SOURCE_DIR,source_hashes
from ginkgo_spur_material_crown_v2 import GinkgoSpurMaterialCrownV2
def need(x,m):
    if not x:raise RuntimeError(m)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def leaf_material(base,c,s,i,role,litter):
    # Exact original living donor colour at the landing transition. Only the
    # prior-year dead cohort receives decomposing pigments during next spring.
    m=base.palette(c,s,i,role,'leaf')
    if not litter:return m
    m.name=f'Grounded {c["kind"]} {i}-{role} | same fall pigment'
    n=m.node_tree;p=n.nodes['Principled BSDF']
    prior=base.fn_value(n,s,base.YEAR,'max(0,min(1,(.40-(v-floor(v)))/.06))')
    old=p.inputs['Base Color'].links[0].from_socket
    dry=n.nodes.new('ShaderNodeMixRGB');n.links.new(prior.outputs[0],dry.inputs[0])
    n.links.new(old,dry.inputs[1])
    f=c['leaf_fall'][i]
    if role==1:f=(159,125,43)
    elif role==2:f=tuple(round(x*.79+y*.21) for x,y in zip(f,(230,177,70)))
    dry.inputs[2].default_value=base.srgb(tuple(round(x*.78+y*.22) for x,y in zip(f,(131,93,39))))
    n.links.new(dry.outputs[0],p.inputs['Base Color'])
    return m

def author(k,dest):
    sys.path.insert(0,str(ROOT/SOURCE_DIR[k]))
    import author_rare_tree as base
    import native_ginkgo_spur_material_nodes_v2 as native
    c=dict(base.SPEC[k])
    c['title']=('American Sweetgum' if k=='sweetgum' else 'Autumn Gold Ginkgo')+' | Living material crown'
    p=base.Plant(c)
    exact_donor=lambda species,i,nursery=False:base.lamina(species,i,nursery) if k=='sweetgum' else base.lamina(species,i)
    model=GinkgoSpurMaterialCrownV2(p,k,exact_donor)
    s=base.setup(c)
    field=base.coll(s,'01 | Living cambial source tree')
    bank=base.coll(s,'02 | Exact anatomical donors')
    earth=base.coll(s,'03 | Rooted terrain and daylight')
    cams=base.coll(s,'04 | Original whole and anatomical close views')
    stems=base.growth(s,p,field);woodvs=p.wood(1.)
    for i in range(4):
        for nursery in (False,True):
            rows=[x for x in model.rows if x['variant']==i and (x['spur']==-1)==nursery]
            if not rows:continue
            v,f,mt=exact_donor(k,i,nursery)
            for ground in (False,True):
                tag=('Nursery' if nursery else 'Later')+' '+str(i)+(' grounded' if ground else ' alive')
                leaf=base.mesh(bank,'Donor | '+tag,v,f,[leaf_material(base,c,s,i,role,ground) for role in range(3)],mt,True)
                leaf.location=(0,0,-180)
                mode=('nursery_litter' if nursery else 'litter') if ground else ('nursery' if nursery else 'leaf')
                sites=base.row_object(field,tag+' original source rows',rows,woodvs)
                native.attach_attributes(sites,rows)
                native.living_organ(sites,s,stems,leaf,c,mode)
    def repro(m):
        return base.donor_repro(bank,m,k,s) if k=='sweetgum' else base.donor_repro(bank,m,k)
    modes=('pollen',) if k=='ginkgo' else ('capsule','pistil','raceme')
    for m in modes:
        rows=[x for x in model.rep if x['kind']==('capsule' if m=='pistil' else m)]
        if rows:base.organ(base.row_object(field,m+' original seasonal rows',rows,woodvs),s,stems,repro(m),c,m)
    twigs=[x for x in model.original if x['branch'] and x['index']%13==0]
    base.organ(base.row_object(field,'Dormant original twig buds',twigs,woodvs),s,stems,repro('bud'),c,'bud')
    base.yard(s,earth,c)
    camera,front,right=base.cameras(s,cams,p)
    detail=model.original if k=='sweetgum' else [x for x in model.original if x['branch']<p.baseline_axes]
    base.detail_cam(s,cams,p,woodvs,detail,front,right)
    zoom=base.cambial_cameras(s,cams,p,front,right,woodvs)
    s.camera=camera;s.frame_set(1)
    receipt={'scope':'Distinct source candidate author. No native independent stock/reopen, rendered artistic or app acceptance from author alone.',
      'taxon':c['taxon'],'references':c['ref'],'nursery':c['nursery'],'reproduction':c['repro'],
      'original_github_source_commit':'47deeecf44a86363aab8ff0331b9b2e54276dae0',
      'prior_local_native_recovered':False,'original_sources':source_hashes(k),'actual_spur_seats':model.seat_report,
      'adapter_sources':{n:sha(HERE/n) for n in ('living_material_crown.py','ginkgo_spur_material_crown_v2.py','native_ginkgo_spur_material_nodes_v2.py','author_ginkgo_spur_material_lifecycle_v2.py')},
      'age_keys':base.AGE_KEYS,'annual_clock_keys':base.YEAR_KEYS,'frames':[1,640,24],
      'original_leaf_actor_count':len(model.rows),'original_reproductive_actor_count':len(model.rep),
      'wood_v':p.n_verts,'wood_f':len(p.faces),'root_seats':base.root_native_seats(p),'zoom_axis':zoom,
      'original_4_master_or_app_touched':False}
    b=bpy.data.texts.new('00 | Botanical provenance and living material crown');b.write(json.dumps(receipt,sort_keys=True,indent=2))
    need(len(stems.data.shape_keys.key_blocks)==len(base.KEYAGES),'exact original growth shapes')
    need(not dest.exists() and not dest.with_suffix('.author.json').exists(),'new output only')
    bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
    need(dest.is_file() and dest.stat().st_size>1_000_000,'native master output')
    receipt.update(native_master=dest.name,native_master_bytes=dest.stat().st_size,native_master_sha256=sha(dest))
    with dest.with_suffix('.author.json').open('x') as f:json.dump(receipt,f,sort_keys=True,indent=2)
    print('LIVING_MATERIAL_AUTHOR_ONLY',receipt['native_master'],receipt['native_master_bytes'],receipt['native_master_sha256'],flush=True)

def main():
    a=argparse.ArgumentParser();a.add_argument('--species',choices=('ginkgo',),required=True);a.add_argument('--out',required=True,type=Path)
    q=a.parse_args(sys.argv[sys.argv.index('--')+1:]);dest=q.out.resolve()
    expected={'sweetgum':'Sweetgum-Living-Material-Crown-Dec30.blend','ginkgo':'Ginkgo-Spur-Material-Crown-Dec30-v2.blend'}[q.species]
    need(bpy.app.version==(4,3,2) and dest.name==expected and dest.parent.is_dir() and not dest.exists(),'separate exact native author target only')
    author(q.species,dest)
if __name__=='__main__':main()
