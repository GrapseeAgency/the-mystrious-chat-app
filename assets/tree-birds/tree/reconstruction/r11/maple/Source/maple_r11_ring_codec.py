"""Topology and chronology helpers for the Maple R11 native lateral Cortex."""
from dataclasses import dataclass
from math import isfinite


@dataclass(frozen=True)
class Tube:
    width: int
    rings: int
    end_centres: tuple[int, ...]


def infer_tube(vertex_count, raw_edges, first_width=6, last_width=32):
    """Accept a unique ordered tubular ring mesh, proving actual mesh edges.

    Supports no cap centres, or one/two appended centres connected only to
    an entire first/last ring. Existing polygon/edge data is never changed.
    """
    edges={tuple(sorted((int(a),int(b)))) for a,b in raw_edges}
    good=[]
    for w in range(first_width,last_width+1):
        n,extra=divmod(vertex_count,w)
        if n<2 or extra not in (0,1,2):
            continue
        cells=n*w
        ring_edges={tuple(sorted((r*w+i,r*w+(i+1)%w))) for r in range(n) for i in range(w)}
        if not ring_edges<=edges:
            continue
        if any(not any(all(tuple(sorted((r*w+j,(r+1)*w+(j+d)%w))) in edges for j in range(w))
                       for d in (0,-1,1)) for r in range(n-1)):
            continue
        if any(abs(a//w-b//w)>1 for a,b in edges if b<cells):
            continue
        end=[]
        for cap in range(cells,vertex_count):
            neigh={b if a==cap else a for a,b in edges if a==cap or b==cap}
            if neigh==set(range(w)):
                end.append(0)
            elif neigh==set(range(cells-w,cells)):
                end.append(1)
            else:
                break
        if len(end)!=extra or len(set(end))!=extra:
            continue
        good.append(Tube(w,n,tuple(end)))
    if len(good)!=1:
        raise ValueError(("native wood tube rings are not uniquely provable",vertex_count,len(edges),good))
    return good[0]


def encode_birth(n, profile, start, finish, offset=100.):
    if not all(isfinite(x) for x in (*profile,start,finish,offset)) or start>=finish:
        raise ValueError("invalid native base-to-tip clock or parent profile")
    if len(profile)<2 or abs(profile[0])>.001 or abs(profile[-1]-1.)>.001 or any(
        b<a-1e-6 for a,b in zip(profile,profile[1:])
    ):
        raise ValueError("invalid native monotone normalized source profile")
    p=len(profile)-1
    result=[]
    for j in range(n.rings):
        f=p*j/(n.rings-1)
        i=min(p-1,int(f))
        t=profile[i]+(profile[i+1]-profile[i])*(f-i)
        result.extend([start+offset+(finish-start)*t]*n.width)
    result.extend((start if k==0 else finish)+offset for k in n.end_centres)
    return result
