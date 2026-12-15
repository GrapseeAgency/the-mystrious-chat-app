"""Saved-graph paths and leaf timing. Verify readbacks; do not write the scene."""
import bpy,hashlib,json
from collections import Counter
from pathlib import Path
D=bpy.data
plant=next(k for k in D.collections if k.name.startswith('01  /  Standard'))
objects=[o for o in plant.all_objects if o.type=='MESH']
def incoming(node):
    seen=set()
    def crawl(n):
        if n in seen:return
        seen.add(n)
        for sock in n.inputs:
            for link in sock.links:crawl(link.from_node)
    crawl(node)
    return seen
def owners(mat):
    return [o for o in objects if any(m.material==mat for m in o.material_slots)]
result={'master_sha256':hashlib.sha256(Path(D.filepath).read_bytes()).hexdigest(),'materials':{},'scope':'Graph connectivity, material assignment and native red-channel threshold counts among visible leaf owners. These are artist controls, not measured chlorophyll values or projected pixel counts.'}
arms=[]
for m in D.materials:
    if not m.use_nodes:continue
    nodes=m.node_tree.nodes
    if not any(n.label.startswith('Grain · ') for n in nodes):continue
    if not m.name.startswith(('06 ','06B ','10 ','11 ','12 ','Kioku ','Fuyume ')):continue
    label=m.name
    G=incoming(nodes['Principled BSDF'])
    paths=[n.label for n in G if n.label.startswith('Grain · ')]
    A={n.attribute_name for n in G if n.type=='ATTRIBUTE'}
    x=owners(m)
    assert len(x)>0 and paths,label
    if label.startswith('06'):
        assert 'Mizue · blade' in A and 'Grain · No global season' in paths
        assert all(o.data.attributes.get('Mizue · blade') is not None for o in x)
        arms.extend(x)
    elif label.startswith(('10 ','11 ','12 ')):
        assert {'Lamina','silk_age'}<=A and 'Grain · Worn outer tissue' in paths
    else:
        assert 'Kioku • pith coordinates' in A and 'Grain · Minute uplift' in paths
    result['materials'][label]={'owners':len(x),'connected_new_nodes':len(paths),'tissue_fields':sorted(A)}
result['visible_leaf_owners']={}
for f in (84,93,110,119,162,191,527,551,572,609,620,657,726,832,886,904,929,943,978,1084):
    bpy.context.scene.frame_set(f)
    a=Counter(('clear' if o.color[0]<=.339 else 'fully weighted' if o.color[0]>=.526 else 'partly weighted')for o in arms if not o.hide_render)
    result['visible_leaf_owners'][str(f)]=dict(a)
assert len(result['materials'])>=5
assert result['visible_leaf_owners']['110'].get('partly weighted',0)+result['visible_leaf_owners']['110'].get('fully weighted',0)>0
assert len(result['visible_leaf_owners']['978'])==0
assert result['visible_leaf_owners']['886'].get('fully weighted',0)>0
Path('surface-check.json').write_text(json.dumps(result,indent=2))
print('Tissue fields',result,flush=True)
