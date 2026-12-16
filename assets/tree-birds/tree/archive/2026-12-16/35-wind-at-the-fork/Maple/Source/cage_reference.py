"""Read what the existing lattice would do with its documented wind channels held at zero."""
import bpy
D=bpy.data
REF_NAME='Maple | Fork Wind · Still-reading branch cage'
CHANNELS=('01 | Low prevailing gust','02 | Side-to-side release','03 | Canopy lag','04 | Leeward tips',
          '07 | Air over the outer fans','08 | Returning undercurrent','11 | Breath through the forks',
          '12 | Rebound along the grain','19 | Gusts between the branches')
def key_archive(key):
    a=key.animation_data.action
    return {f.data_path:(f.array_index,[(tuple(p.co),tuple(p.handle_left),tuple(p.handle_right),p.interpolation)for p in f.keyframe_points],
      [(q.type, getattr(q,'strength',None),getattr(q,'scale',None),getattr(q,'phase',None))for q in f.modifiers])for f in a.fcurves}
def make(source,collection):
    assert source.type=='LATTICE' and not D.objects.get(REF_NAME)
    raw=source.data.shape_keys
    assert raw and raw.animation_data and raw.animation_data.action
    baseline=key_archive(raw)
    out=source.copy();out.name=REF_NAME
    out.data=source.data.copy();out.data.name=REF_NAME
    collection.objects.link(out)
    K=out.data.shape_keys
    assert K!=raw and {q.name for q in K.key_blocks}=={q.name for q in raw.key_blocks}
    if K.animation_data is None:K.animation_data_create()
    k0=K.animation_data
    action=raw.animation_data.action.copy()
    action.name='Maple | Fork Wind · Existing crown shape without selected wind keys'
    k0.action=action
    cut={K.key_blocks[q].path_from_id('value')for q in CHANNELS}
    assert len(cut)==len(CHANNELS)and cut<=set(baseline)
    for f in list(action.fcurves):
        if f.data_path in cut:action.fcurves.remove(f)
    for q in CHANNELS:K.key_blocks[q].value=0.
    assert key_archive(K)=={k:v for k,v in baseline.items()if k not in cut}
    assert key_archive(raw)==baseline
    assert out.parent==source.parent
    out['fork_wind_reference_source']=source.name
    out['fork_wind_channels_held_at_zero']=', '.join(CHANNELS)
    out.hide_render=True
    # Lattices are not render geometry. Leave native evaluation enabled
    # for the exact modifier references while hiding this cage in the editor.
    return out,dict(original=source.name,reference=out.name,wind_keys_removed=list(CHANNELS),
                    retained_shape_channels=sorted(set(baseline)-cut),same_original_action=True)
