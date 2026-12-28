"""Actual Fagus same-site female flower to cupule. Individual measured
fruit scale maturity drives old artist material/dehiscence curves; no
actor birth/full/end, scale, site, or current geometry retiming.
Separate optional orientation candidate follows actual source female axis
to original mature axis gradually; never apply without true host proof.
"""
import math
def smooth(u):
    u=max(0.,min(1.,float(u)));return u*u*(3-2*u)
def clock(fruit):
    birth=float(fruit['birth']);full=birth+float(fruit['measuredGrowthOpenSpan']);end=min(float(fruit['end']),float(fruit['drop']))
    if not 400<birth<full<626<end:raise ValueError('original fruit maturation/dehiscence clock')
    return birth,full,end
def valve_frame(fruit,f):
    _,full,_=clock(fruit);start=max(536.,full)
    # Preserve actual original artist 536/561/581/626 valve-key shape
    # and finish at original 626. No valve opening before full growth.
    if f<=start:return min(float(f),536.)
    if f>=626.:return float(f)
    return 536.+(f-start)*(626.-536.)/(626.-start)
def green_frame(fruit,f):
    birth,full,_=clock(fruit);stop=max(536.,full)
    # Preserve original artist 400/454/491/536 green-to-brown values.
    # Move only their input time to genuine individual fruit growth.
    if f<=birth:return min(float(f),400.)
    if f>=stop:return 536.+(f-stop)
    return 400.+(f-birth)*(536.-400.)/(stop-birth)
def candidate_axis(female,fruit,f):
    # Actual same owner/seat/material normal only. Preserve source
    # mature direction; shortest geodesic in the real measured plane.
    a=tuple(map(float,female['axis']));b=tuple(map(float,fruit['axis']))
    norm=lambda x:math.sqrt(sum(v*v for v in x));a=tuple(v/norm(a) for v in a);b=tuple(v/norm(b) for v in b)
    birth,full,_=clock(fruit);u=smooth((f-birth)/(full-birth))
    if u==0:return a
    if u==1:return b
    angle=math.acos(max(-1.,min(1.,sum(x*y for x,y in zip(a,b)))))
    if angle<1e-10:return a
    if math.pi-angle<1e-8:raise ValueError('undefined source material rotation plane')
    h=math.sin(angle);return tuple((math.sin((1-u)*angle)*x+math.sin(u*angle)*y)/h for x,y in zip(a,b))
