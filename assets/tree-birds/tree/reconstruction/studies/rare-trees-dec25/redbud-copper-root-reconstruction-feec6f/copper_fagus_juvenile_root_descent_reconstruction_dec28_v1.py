"""Early Fagus root descent derived from the existing indexed cambium source.

Dec 28 recovery candidate; not a copy of the unavailable Dec 27 working
file. The original topology and shape keys remain immutable. The selected
subtree is moved coherently, never a terminal cap alone. The stem aperture
stays fixed and the two existing connecting transition rings smooth the
vertical displacement. Do not deploy until exact input geometry, swept
contacts, orientation, and native readback pass.
"""
from __future__ import annotations
from dataclasses import dataclass
import numpy as np

@dataclass(frozen=True)
class RootMove:
    axis: str
    station_count: int
    cap_height_before_m: float
    cap_height_after_m: float
    depth_m: float
    moved_rows: int
    last_pre_child_frame: float
    original_child_axes: tuple[str, ...]

def descendants(tree, key):
    return tuple(k for k in tree if k != key and _belongs(tree, k, key))

def _belongs(tree, key, ancestor):
    host = tree[key]['host']
    while host is not None:
        if host == ancestor:
            return True
        host = tree[host]['host']
    return False

def shaft_ids(layout, key):
    b, n, t = layout[key]
    return np.arange(b, b+n*len(t), dtype=int).reshape(-1,n)

def _height(grade, coords):
    return coords[:,2].astype(float) - np.asarray(grade(coords[:,0].astype(float),coords[:,1].astype(float)), dtype=float)

def _depth_to_grade(grade, cap, burial_m):
    highest = float(np.max(_height(grade, cap)))
    return max(0., highest + burial_m), highest

def root_descent(tree, layout, coords, grade, frame, *, retire_frame=82., burial_m=.0008):
    """Return a candidate and narrow arithmetic witness, not a clearance proof.

    Grade must sample the original triangulated soil, not an added plane.
    All dormant child-root shafts and their socket transition vertices are
    translated with their primary host. After `retire_frame` the source is
    untouched; eligibility precondition requires all targeted tips already
    buried at that retirement date and no child has begun before it.
    """
    x=np.asarray(coords, dtype='<f4')
    if x.ndim!=2 or x.shape[1]!=3 or not np.isfinite(x).all():
        raise ValueError('finite exact original coordinates required')
    y=x.copy(); moves=[]; changed=set()
    if frame>=retire_frame:
        return y,moves
    for key, axis in tree.items():
        if axis.get('c1_root_class')!='primary' or axis['host']!='stem':
            continue
        ids=shaft_ids(layout,key)
        children=descendants(tree,key)
        next_birth=min((float(tree[k]['birth']) for k in children), default=float('inf'))
        if retire_frame>=next_birth:
            raise ValueError(f'{key}: retirement overlaps existing child growth')
        depth, oldheight = _depth_to_grade(grade,x[ids[-1]],burial_m)
        if depth<=0:
            continue
        if key not in layout.sockets:
            raise ValueError(f'{key}: original welded stem socket required')
        # All old wood positions keep their XY coordinates. A rigid shaft
        # shift ensures its own radius and taper are unchanged; descendant
        # transition rings keep their original relative contact position.
        rigid=set(map(int,ids.ravel()))
        for child in children:
            if not tree[child].get('root'):
                raise ValueError('cannot displace a living aerial axis')
            rigid.update(map(int,shaft_ids(layout,child).ravel()))
            if child in layout.sockets:
                for r in layout.sockets[child]['transitionRings']:
                    rigid.update(map(int,r))
        s=layout.sockets[key]
        fixed=set(map(int,s['boundary']))
        ts=[np.asarray(r,dtype=int) for r in s['transitionRings']]
        if len(ts)!=2 or any(set(map(int,r)) & (rigid|fixed) for r in ts):
            raise ValueError('unexpected source bridge topology')
        selected=rigid|set(map(int,np.concatenate(ts)))
        if selected & fixed or selected & changed:
            raise ValueError('non-disjoint original source root scopes')
        ix=np.fromiter(sorted(rigid),dtype=int)
        y[ix,2]=(x[ix,2].astype(float)-depth).astype('<f4')
        # Cubic onset/smooth end tangent at the existing welded boundary
        # (0) and original primary shaft ring (1), no new faces or roots.
        for slot,r in enumerate(ts,1):
            u=slot/3.;w=u*u*(3.-2.*u)
            y[r,2]=(x[r,2].astype(float)-depth*w).astype('<f4')
        if not np.array_equal(y[list(fixed)],x[list(fixed)]):
            raise RuntimeError('original stem aperture changed')
        newheight=float(np.max(_height(grade,y[ids[-1]])))
        if newheight>-burial_m+2e-7:
            raise RuntimeError(f'{key}: terminal grade requirement failed')
        changed.update(selected)
        moves.append(RootMove(key,len(ids),oldheight,newheight,depth,len(selected),next_birth,children))
    if not np.array_equal(x[:,:2],y[:,:2]):
        raise RuntimeError('root descent changed XY')
    outside=np.ones(len(x),bool);outside[list(changed)]=False
    if not np.array_equal(x[outside],y[outside]):
        raise RuntimeError('unselected original source changed')
    return y,moves
