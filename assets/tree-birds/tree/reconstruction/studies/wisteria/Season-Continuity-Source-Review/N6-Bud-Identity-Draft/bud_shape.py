"""Pure silhouette and role design; not a native or botanical measurement."""
from math import isfinite, sin,cos,tau

ROLES=(("01 Closed outer scales","next.n6.bud",True,False),("02 Expanded renewal leaf","next.n6.leaf.00",False,True))
RINGS=((-0.0014,.00155),(0.,.0022),(.003,.0034),(.006,.0029),(.009,.00145),(.011,.00035))
# metres in an intentionally authored local cross-section
N=12

def silhouette():
    """Asymmetric closed body with narrow tip; first two rows define the seat patch."""
    v=[]
    for j,(z,r) in enumerate(RINGS):
        for i in range(N):
            t=tau*i/N
            bump=r*(1+.10*cos(3*t+.4*j))
            v.append((bump*cos(t)+.0007*j/(len(RINGS)-1),.77*bump*sin(t),z))
    faces=[tuple(range(N-1,-1,-1))]
    for j in range(len(RINGS)-1):
        for i in range(N):
            k=(i+1)%N; faces.append((j*N+i,j*N+k,(j+1)*N+k,(j+1)*N+i))
    faces.append(tuple((len(RINGS)-1)*N+i for i in range(N)))
    return tuple(v),tuple(faces)

def triplet_gate(authored_owner_axil,authored_axil_whip,authored_whip_petioles):
    counts=(authored_owner_axil,authored_axil_whip,authored_whip_petioles)
    if any(type(n) is not int or n<2 for n in counts):
        raise ValueError("owner→axil→whip→original Renewal 00 petiole chain is unproven")
    return counts

def declared_on_at(row,frame):
    times=row["constant_both_hide_channels"]
    if not times or any(not isfinite(f) or v not in (0.,1.) for f,v in times):
        raise ValueError("unsupported authored key")
    if any(a[0]>=b[0] for a,b in zip(times,times[1:])):
        raise ValueError("authored timestamps are not sorted uniquely")
    elapsed=[v for f,v in times if f<=frame]
    if not elapsed:
        raise ValueError("no original visibility segment at frame")
    return elapsed[-1]==0.

def outward_limits(base_depth,tip_depth,exit_gap,exit_alignment):
    values=(base_depth,tip_depth,exit_gap,exit_alignment)
    if not all(map(isfinite,values)) or not (
            -.003<=base_depth<=-.0004 and .005<=tip_depth<=.015 and
            0<=exit_gap<=.0025 and exit_alignment>=.6):
        raise ValueError("authored base/tip or measured local air-side exit unsupported")

def unique_ids(plan,prior):
    plan=tuple(plan)
    if len(set(plan))!=len(plan) or (set(plan)&set(prior)):
        raise ValueError("scratch names collide or are ambiguous")
    return plan
