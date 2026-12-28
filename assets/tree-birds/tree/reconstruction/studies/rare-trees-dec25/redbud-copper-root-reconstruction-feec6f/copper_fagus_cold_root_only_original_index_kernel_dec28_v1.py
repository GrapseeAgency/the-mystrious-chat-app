"""Compute only the genuine Fagus root and stem source domain.

This is an optimization of the exact pinned C2.9 factory, not a new tree
or geometric approximation. Original axis enumeration (including skipped
aerial entries), source age states, bark phase, reference bases and indexed
boundary values are retained. The same generated root/host rows are exposed
in a compact mapping with all unavailable non-root rows left NaN, never
invented. A separate exact full-one-age parity check is mandatory before
using this kernel for a new chronology source result. No execution here.
"""
from __future__ import annotations
import ast,inspect,hashlib
from pathlib import Path
import numpy as np

PIN='dbfef2c55b099894153bebb5cfe76841e896520ecd16c6bb5749ec11d3970a2d'

class CompactLayout(dict):
    pass

def prepare(cw,tree,layout):
    if hashlib.sha256(Path(cw.__file__).read_bytes()).hexdigest()!=PIN:
        raise RuntimeError('exact original C2.9 factory source required')
    axes=tuple(k for k,x in tree.items() if k=='stem' or x.get('root'))
    selected=set(axes)
    if any(tree[k]['host'] is not None and tree[k]['host'] not in selected for k in axes):
        raise RuntimeError('all original root host ancestry required')
    ids=set()
    for k in axes:
        b,n,t=layout[k];ids.update(range(b,b+n*len(t)))
        if k in layout.sockets:
            for rr in layout.sockets[k]['transitionRings']:ids.update(map(int,rr))
    indices=np.asarray(sorted(ids),dtype=int); remap=np.full(layout.vertex_count,-1,dtype=int);remap[indices]=np.arange(len(indices))
    L=CompactLayout();L.sockets={}
    for k in axes:
        b,n,t=layout[k];q=remap[b:b+n*len(t)]
        if not np.array_equal(q,np.arange(q[0],q[0]+n*len(t))):
            raise RuntimeError('compact selected original shaft indices must remain contiguous')
        L[k]=(int(q[0]),int(n),t)
        if k in layout.sockets:
            s=layout.sockets[k];bd=remap[s['boundary']];rr=[remap[x] for x in s['transitionRings']]
            if (bd<0).any() or any((r<0).any() for r in rr):
                raise RuntimeError('required exact source boundary is not selected')
            L.sockets[k]={**s,'boundary':bd,'transitionRings':rr}
    source=inspect.getsource(cw.wood_at);module=ast.parse(source);fn=module.body[0]
    if not isinstance(fn,ast.FunctionDef) or fn.name!='wood_at':raise RuntimeError('unexpected exact source function')
    matches=[n for n in fn.body if isinstance(n,ast.For) and isinstance(n.iter,ast.Call) and isinstance(n.iter.func,ast.Name) and n.iter.func.id=='enumerate']
    if len(matches)!=1:raise RuntimeError('source iteration invariant')
    loop=matches[0];loop.body.insert(0,ast.parse('if k not in _ROOT_SOURCE_AXES: continue').body[0])
    alloc=[i for i,n in enumerate(fn.body) if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='out' for t in n.targets)]
    if len(alloc)!=1:raise RuntimeError('source output allocation invariant')
    fn.body.insert(alloc[0]+1,ast.parse('out.fill(float("nan"))').body[0])
    ast.fix_missing_locations(module);namespace=dict(vars(cw));namespace['_ROOT_SOURCE_AXES']=selected
    exec(compile(module,cw.__file__,'exec'),namespace);kernel=namespace['wood_at']
    def root_rows(f):
        full=kernel(tree,layout,f)
        if not np.isfinite(full[indices]).all():raise RuntimeError('missing original computed root source rows')
        outside=np.ones(len(full),bool);outside[indices]=False
        if not np.isnan(full[outside]).all():raise RuntimeError('unexpected outside-source computation')
        return full[indices].copy()
    return root_rows,{k:tree[k] for k in axes},L,indices,remap

def exact_single_date_parity(cw,tree,layout,f):
    """Separate actual independent verification, intentionally not run here."""
    fn,_,_,indices,_=prepare(cw,tree,layout);selected=fn(f);full=cw.wood_at(tree,layout,f)
    if not np.array_equal(selected,full[indices]):
        raise RuntimeError('source optimization not exactly equal to unmodified factory')
    return {'sourceFrame':float(f),'actualOriginalRootHostRows':len(indices),'actualSelectedRowsSHA256':hashlib.sha256(selected.astype('<f4').tobytes()).hexdigest(),'actualAllSelectedRowsExactFullFactory':True}
