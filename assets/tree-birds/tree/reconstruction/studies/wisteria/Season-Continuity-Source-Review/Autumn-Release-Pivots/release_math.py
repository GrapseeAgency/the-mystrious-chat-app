"""Pure constraints for the optional native-viewer autumn study (metres, seconds)."""
import math

def vector(v):
    v=tuple(map(float,v))
    if len(v)!=3 or not all(map(math.isfinite,v)):
        raise ValueError("nonfinite or missing 3-D witness")
    return v

def distance(a,b):
    return math.dist(vector(a),vector(b))

def require_contact(count_a,count_b,anchor_a,anchor_b,radius_a,radius_b):
    if min(count_a,count_b)<2 or not all(0<=v<=.020 for v in (radius_a,radius_b)):
        raise ValueError("no repeatable original proximal petiole/host polygon witness")
    if distance(anchor_a,anchor_b)>.001:
        raise ValueError("native petiole seat drifts >1 mm in host coordinates")

def initial_velocity(old,new,dt):
    if not .001<=dt<=.10:
        raise ValueError("invalid witness separation")
    v=tuple((b-a)/dt for a,b in zip(vector(old),vector(new)))
    if math.hypot(*v)>3.0:
        raise ValueError("unsafe extrapolation from authored release velocity")
    return v

def motion(origin,velocity,t):
    if not 0<=t<=.2:
        raise ValueError("detached trajectory is a short study only")
    a=(0.,0.,-9.81)
    return tuple(x+v*t+.5*b*t*t for x,v,b in zip(vector(origin),vector(velocity),a)), tuple(v+b*t for v,b in zip(velocity,a))

def point_controls(x,v,fps,seconds):
    if not 1<=fps<=120 or not .01<=seconds<=.2:
        raise ValueError("invalid demonstration timing")
    end,ve=motion(x,v,seconds)
    dt=seconds*fps/3
    return tuple(((0.,a),(dt,a+b*seconds/3),(3*dt-dt,c-e*seconds/3),(3*dt,c)) for a,b,c,e in zip(x,v,end,ve))

def visible_roles(t):
    if not math.isfinite(t): raise ValueError("nonfinite time")
    return (t<0,t>=0)

def ordered_pivots(pivots):
    data=tuple(pivots)
    if tuple(n for n,_ in data)!=(3,6):
        raise ValueError("release scenes must play n3 then n6")
    times=tuple(t for _,t in data)
    if not all(map(math.isfinite,times)) or not times[0] < times[1]:
        raise ValueError("source chronology does not increase")
    return data

def attempt_all(steps):
    errors=[]
    for step in steps:
        try: step()
        except BaseException as e: errors.append(e)
    if errors: raise BaseExceptionGroup("scratch restoration/cleanup failed", errors)

class ScratchTransaction:
    """Restore original context before commit; roll back newly allocated IDs on either failure."""
    def __init__(self, restore):
        self.restore=restore
        self.undo=[]
    def defer(self, undo):
        self.undo.append(undo)
    def __enter__(self): return self
    def __exit__(self, kind, error, tb):
        failures=[error] if error else []
        try: self.restore()
        except BaseException as e: failures.append(e)
        if failures:
            try: attempt_all(reversed(self.undo))
            except BaseException as e: failures.append(e)
            if len(failures)>1:
                raise BaseExceptionGroup("scratch transaction failed",failures)
            if not error: raise failures[0]
        return False
