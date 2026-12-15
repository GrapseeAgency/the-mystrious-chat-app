#!/usr/bin/env python3
"""Editable Anuxeve Pressroom vector layers. Inkscape exports the runtime atlas.

Coordinates are local to each 128×128 tile. This source contains ornaments only:
no account data, message bodies, recorded gestures, fonts, or other external art.
"""
import math
from pathlib import Path
import sys

TAU = 2 * math.pi
OUT = Path(sys.argv[1])
OUT.mkdir(parents=True, exist_ok=True)
root = ['''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" width="1024" height="512" viewBox="0 0 1024 512">
<title>Anuxeve Pressroom | Tidelight, Type metal, Emoji ink and Masque</title>
<desc>Editable mechanical iris, touch plates, charged ink seals and anonymous enamel emblems. Input-sampled PNG atlas. No timed playback.</desc>
<defs>
<linearGradient id="steel" x1="0" y1="0" x2="1" y2="1" gradientUnits="objectBoundingBox">
<stop stop-color="#26333f"/><stop offset=".19" stop-color="#435068"/><stop offset=".32" stop-color="#91b7bb"/><stop offset=".43" stop-color="#23384b"/><stop offset=".58" stop-color="#102132"/><stop offset=".83" stop-color="#36495c"/><stop offset=".92" stop-color="#6ba1a8"/><stop offset="1" stop-color="#172837"/>
</linearGradient>
<linearGradient id="glass" x1=".28" y1="0" x2=".75" y2="1">
<stop stop-color="#dbf4ff"/><stop offset=".11" stop-color="#81b9c5"/><stop offset=".33" stop-color="#45668a"/><stop offset=".57" stop-color="#173247"/><stop offset=".76" stop-color="#33486d"/><stop offset=".93" stop-color="#71c5cb"/><stop offset="1" stop-color="#c1e5ec"/>
</linearGradient>
<radialGradient id="well">
<stop stop-color="#366984"/><stop offset=".32" stop-color="#152b43"/><stop offset=".74" stop-color="#0a1c2e"/><stop offset="1" stop-color="#070f1a"/>
</radialGradient>
<radialGradient id="opalescent">
<stop stop-color="#f5fbff" stop-opacity=".97"/><stop offset=".17" stop-color="#a0edeb" stop-opacity=".77"/><stop offset=".44" stop-color="#458bb5" stop-opacity=".44"/><stop offset=".70" stop-color="#705eaf" stop-opacity=".18"/><stop offset="1" stop-color="#524a91" stop-opacity="0"/>
</radialGradient>
<linearGradient id="plate" x1=".1" y1="0" x2=".9" y2="1">
<stop stop-color="#e8cc9e"/><stop offset=".19" stop-color="#735743"/><stop offset=".38" stop-color="#ede3c5"/><stop offset=".58" stop-color="#a68f70"/><stop offset=".81" stop-color="#403234"/><stop offset="1" stop-color="#95775c"/>
</linearGradient>
<linearGradient id="typeFace" x1="0" y1="0" x2=".76" y2=".99">
<stop stop-color="#c9b494"/><stop offset=".28" stop-color="#615e5a"/><stop offset=".58" stop-color="#29303a"/><stop offset="1" stop-color="#564745"/>
</linearGradient>
<linearGradient id="typeReflect" x1="0" y1="0" x2="1" y2="1">
<stop stop-color="#f2ddb0" stop-opacity="0"/><stop offset=".36" stop-color="#f2ddb0" stop-opacity="0"/><stop offset=".49" stop-color="#fff3d4" stop-opacity=".47"/><stop offset=".58" stop-color="#f2ddb0" stop-opacity=".04"/><stop offset="1" stop-color="#fffffa" stop-opacity="0"/>
</linearGradient>
<radialGradient id="silver" cx=".36" cy=".23" r=".86">
<stop stop-color="#fff6d7"/><stop offset=".43" stop-color="#e2cfaa"/><stop offset=".7" stop-color="#8f918c"/><stop offset="1" stop-color="#423d4b"/>
</radialGradient>
</defs>''']


def f(x):
    return f"{x:.3f}".rstrip("0").rstrip(".") if abs(x) >= .0005 else "0"


def pt(r, ang, x=64, y=63):
    return f(x + r * math.cos(ang)) + "," + f(y + r * math.sin(ang))


def circle(x,y,r,fill,stroke=None,w=1,opacity=1):
    return '<circle cx="%s" cy="%s" r="%s" fill="%s"%s opacity="%s"/>' % (
        f(x),f(y),f(r),fill,
        f' stroke="{stroke}" stroke-width="{f(w)}"' if stroke else '',
        f(opacity))


def path(d, fill="none", stroke=None, w=1, opacity=1, style=""):
    return f'<path d="{d}" fill="{fill}"' + (
        f' stroke="{stroke}" stroke-width="{f(w)}" stroke-linecap="round" stroke-linejoin="round"' if stroke else ''
    ) + f' opacity="{f(opacity)}" {style}/>'


def arc(r, a, b, stroke, weight, opacity=1, x=64, y=63):
    return path(f"M {pt(r,a,x,y)} A {f(r)},{f(r)} 0 {int(abs(b-a)>math.pi)},{int(b>a)} {pt(r,b,x,y)}", stroke=stroke,w=weight,opacity=opacity)


def grad(name, color1,color2):
    return f'<radialGradient id="{name}" cx=".28" cy=".19" r=".92"><stop stop-color="{color1}"/><stop offset=".41" stop-color="{color2}"/><stop offset="1" stop-color="#141923"/></radialGradient>'


def label(idx,name,content):
    name = f"{idx:02d}-{name}"
    return f'<g id="{name}" inkscape:groupmode="layer" inkscape:label="{name}" transform="translate({idx%8*128},{idx//8*128})">\n'+ '\n'.join(content)+'\n</g>'


def iris(index):
    u = index/18
    # Fold-to-open easing belongs to physical blades, not a timeline. Samplers can travel backwards.
    effective = .68*u + .32*u*u
    inner = 4.3 + 29.8*effective
    col = []
    col += [circle(64,67,59,"#12111a",opacity=.23),circle(64,65,56,"#080f1b",opacity=.88),
            circle(64,63,54.7,"url(#steel)","#141f2c",1.55),
            circle(64,63,51.3,"none","#bcdecd",.82,.47),
            circle(64,63,47.4,"#0c1726","#071017",1.5)]
    for k in range(48):
        q = k*TAU/48 - math.pi/2
        major = k%6==0
        col += [path(f"M {pt(49.1 if major else 50.3,q)} L {pt(53.1,q)}",
                     stroke=("#d7d9b8" if major else "#aaebed"),w=(1.3 if major else .65), opacity=(.82 if major else .34))]
    col += [arc(54.4,3.49,5.58,"#d8faff",.98,.76),arc(54.5,.25,1.31,"#a3e2db",1.45,.69),
            arc(54.3,1.68,2.78,"#1e4353",1.4,.92),
            circle(64,63,43.4,"url(#well)","#7da6ba",.7,.97),
            circle(64,63,max(2, inner*1.45),"url(#opalescent)",opacity=.45+.38*u)]
    for blade in range(7):
        a = blade*TAU/7 - math.pi/2 - .18*effective
        r = 43.3
        back = pt(r,a)
        wrap = pt(r,a+1.17)
        heel = pt(40,a+.99)
        edge = pt(inner,a+.43 - .19*effective)
        throat = pt(inner+1.7,a-.12)
        d = (f"M {back} A 43.3,43.3 0 0,1 {wrap} L {heel} "
             f"Q {pt(r-6.2,a+.61)} {edge} A {f(inner+1.4)},{f(inner+1.4)} 0 0,0 {throat} "
             f"Q {pt(inner+12.1,a-.24)} {back} Z")
        col += [path(d,"url(#glass)","#071427",.82,.97,
                     style=f'transform="rotate({f(.43*math.sin(a))} 64 63)"'),
                path(f"M {pt(r-2.2,a+.024)} Q {pt(inner+10.2,a-.23)} {pt(inner+2,a-.09)}",
                     stroke=("#e7fcdd" if blade in (4,5,6) else "#c8f6ff"),w=.89,opacity=.41+.22*u)]
        for etch in range(3):
            rr = r - 2.5 - 1.45*etch
            col += [arc(rr,a+.23,a+.55,"#e2feef",.67,.21 - .037*etch)]
        col += [circle(64+41.4*math.cos(a+.10),63+41.4*math.sin(a+.10),1.25,"#f6e1b8",opacity=.76)]
    # Light trapped in the innermost lens is visible only as the physical pupil opens.
    col += [arc(max(inner-1.7,1),-.88,1.73,"#8dffed",.93,.4+.25*u),
            arc(max(inner-1.8,1),2.72,4.43,"#d5e7f5",.78,.19+.32*u)]
    for k,(dx,dy,w) in enumerate(((-.21,-.22,1.2),(.39,-.13,.81),(.14,.32,.66),(-.37,.11,.55),(.15,-.30,.98))):
        col += [circle(64+inner*dx,63+inner*dy,w+.18*u,"#dbfcff",opacity=max(0,.63*u-.04*k))]
    return label(index,f"Tidelight-{index:02d}",col)


def slug(idx, tilt):
    # Outside bezel gets the direction of the actual hand. The centre remains a quiet dark field for the real glyph.
    col=[path("M 22,17 H 104 L 111,24 V 105 L 104,112 H 22 L 15,105 V 24 Z","#0a121c",opacity=.76),
         path("M 25,16 H 103 L 109,22 V 100 L 103,108 H 24 L 18,102 V 22 Z","url(#plate)","#392e33",1.6),
         path("M 26,21 H 101 L 104,27 V 97 L 101,101 H 25 L 23,97 V 26 Z","url(#typeFace)","#171b26",1.55),
         path(f"M 25,25 H 100 L 101,98 H 26 Z","url(#typeReflect)",opacity=.29+.47*abs(tilt),style=f'transform="skewX({tilt*7})"'),
         path("M 26,26 H 100 V 97 H 26 Z","#14202b",opacity=.36),
         path("M 31,26 H 93 M 27,30 V 89 M 33,97 H 92",stroke="#f2e0b5",w=.82,opacity=.34),
         path("M 23,104 H 105 M 107,25 V 102",stroke="#251d27",w=1.3,opacity=.9)]
    for k in range(16):
        x=30+4.5*k
        col += [path(f"M {f(x)},98.7 v 2.4",stroke="#f7e3b2",w=.56,opacity=.5 if k%5==0 else .19)]
    for x,y in ((24,24),(103,24),(24,99),(103,99)):
        col += [circle(x,y,1.33,"#f5d6a3",opacity=.69)]
    glint=64+tilt*28
    col += [path(f"M {f(glint-12)},20 q 12,-.4 24,0",stroke="#fff4ce",w=1.9,opacity=.21+.53*abs(tilt))]
    return label(idx,"Type-metal-" + ("rest" if tilt==0 else ("left" if tilt<0 else "right")),col)


inks = (
    ("petal","#f3b8d1","#8b426b", "#ffeab6"),
    ("current","#b9f7ee","#275b77", "#ebdcff"),
    ("facet","#ffd78e","#8d4a40", "#fff6d4"),
)
def crest(idx, flavor):
    name,bright,dark,high=inks[flavor]
    col=[circle(64,63,42.5,"none",dark,1.8,.6),circle(64,63,37.6,"none",bright,.67,.43)]
    for i in range(15 if flavor!=2 else 12):
        a=i*TAU/(15 if flavor!=2 else 12) - math.pi/2
        r=42+(i%3)*1.3
        if flavor==0:
            d=(f"M {pt(r-6,a+.04)} Q {pt(r+4,a-.096)} {pt(r+11,a+.025)} "
               f"Q {pt(r+5,a+.14)} {pt(r-6,a+.04)} Z")
        elif flavor==1:
            d=(f"M {pt(r-3,a-.09)} Q {pt(r+6,a-.02)} {pt(r+9,a+.10)} "
               f"Q {pt(r+3,a+.06)} {pt(r-3,a-.09)} Z")
        else:
            d=f"M {pt(r-5,a)} L {pt(r+5,a-.068)} {pt(r+12,a)} {pt(r+5,a+.07)} Z"
        col += [path(d,dark,bright,.86,.71+.066*(i%4)),
                path(f"M {pt(r+5,a)} L {pt(r+10,a)}",stroke=high,w=.73,opacity=.77 if i%3==0 else .48)]
        if i%2==0:
            col += [circle(64+(r+13)*math.cos(a+.022),63+(r+13)*math.sin(a+.022),.9,high,opacity=.71)]
    col += [arc(38.2,3.64,5.18,high,1.2,.75),arc(42.6,.35,1.47,bright,.82,.67)]
    return label(idx,"Charge-"+name,col)


masques = (
  ("hare","#7a9098","#324c61", "M41,68 Q40,57 50,51 Q43,34 47,24 Q49,19 53,24 Q58,31 60,48 Q64,47 68,49 Q72,28 79,22 Q84,20 83,29 Q83,43 78,52 Q88,58 88,70 Q87,82 74,88 L64,94 53,89 Q40,82 41,68 Z",
   ["M47,68 Q53,59 59,67 Q53,71 47,68", "M70,67 Q77,60 82,67 Q75,71 70,67","M58,77 Q64,82 70,77 M64,80 V85","M50,29 Q49,40 55,50 M78,27 Q77,36 73,48"]),
  ("heron","#a3908e","#4b536a","M36,87 Q45,77 54,74 Q58,67 53,56 Q49,47 54,36 Q60,28 72,32 L92,43 77,45 72,51 Q64,51 64,58 Q64,63 71,64 Q89,65 91,83 Q82,91 67,91 Q61,90 53,85 L42,91 Z",
   ["M57,40 Q62,35 68,39 Q65,44 59,44", "M73,42 L87,43", "M58,81 Q71,72 82,73 Q75,77 70,82 Q76,80 84,82", "M44,86 L53,79"]),
  ("moth","#794c73","#3d3358","M64,55 Q57,40 44,37 L27,37 Q28,56 37,65 Q31,73 34,81 Q46,92 56,81 L64,87 72,81 Q83,93 94,81 Q96,73 91,65 Q100,52 100,37 L85,37 Q72,42 64,55 Z",
   ["M36,45 Q49,47 55,58 Q47,63 39,57 Z","M91,45 Q77,47 73,58 Q82,63 88,57 Z","M64,55 L64,78 M60,58 L55,49 M68,58 L74,49","M44,70 Q48,75 53,73 M84,70 Q81,75 75,73"]),
  ("fox","#a96e64","#643f49","M37,41 L48,47 Q62,42 77,47 L93,38 Q95,55 89,63 Q91,76 78,84 L65,96 Q61,95 53,87 L40,81 Q34,73 35,65 Q30,62 32,48 Z",
   ["M40,53 Q45,52 51,58 M88,50 Q79,54 76,58","M45,67 Q51,62 58,68 Q52,72 45,67","M73,68 Q79,62 84,66 Q78,73 73,68","M59,80 L65,84 70,80 M65,85 V89"]),
)
def masque(idx, spec):
    name,top,deep,outline,marks=spec
    fill="maskField"+name
    col=[f'<defs>{grad(fill,top,deep)}</defs>',
         circle(64,65,55,"#090e16",opacity=.55),
         circle(64,63,53.6,"url(#silver)","#2a2430",1.55),
         circle(64,63,50.9,f"url(#{fill})","#fbdbc0",.65),
         circle(64,63,47.2,"none","#c6d6c0",.62,.52)]
    for k in range(36):
        a=k*TAU/36
        col += [path(f"M {pt(45.1,a)} L {pt(47,a)}",stroke="#f7ddbd",w=.68,
                     opacity=(.52 if k%3==0 else .24))]
    col += [path(outline,"#1b1423","#24192a",2.5,.95,style='transform="translate(1.2,2.3)"'),
            path(outline,"url(#silver)","#f2dfbd",.71,.99)]
    for n,line in enumerate(marks):
        col += [path(line,stroke=deep,w=(1.25 if n>1 else 1.68),opacity=.98)]
    col += [arc(50.9,3.49,5.31,"#f9efc6",1.53,.74),arc(51.4,.18,1.11,"#b4e9d8",.92,.71)]
    for a in (math.pi,0,math.pi/2):
        d=f"M {pt(45,a)} L {pt(48.4,a+.053)} {pt(51,a)} {pt(48.4,a-.053)} Z"
        col += [path(d,"#fbecce",opacity=.78)]
    return label(idx,"Masque-"+name,col)


def whisper(idx, step):
    # This supplemental flourished seal follows real finger traversal. It contains no letters.
    blue, pale = "#4f7398","#a5dedc"
    col=[circle(64,66,47,"#182339",opacity=.51),
         circle(64,64,44,"#28354b","#a3bfc3",1.43,.94),
         circle(64,64,38,"none","#a0c8c5",.78,.42),
         path("M 36,77 Q 47,64 59,68 T 85,64 Q 94,52 77,51 Q 65,54 63,62 Q 59,71 48,72",
              stroke="#0f182b",w=5,opacity=.82)]
    col += [path("M 34,78 Q 47,64 59,68 T 85,64 Q 94,52 77,51 Q 65,54 63,62 Q 59,71 48,72",
                 stroke=blue,w=3.4,opacity=.81,style='pathLength="100"'),
            path("M 34,78 Q 47,64 59,68 T 85,64 Q 94,52 77,51 Q 65,54 63,62 Q 59,71 48,72",
                 stroke=pale,w=2,opacity=.9,
                 style=f'pathLength="100" stroke-dasharray="{11+40*step} 105"')]
    for k in range(3):
        a=-2.5+k*.46
        col += [arc(34.2,a,a+.31,"#e3d7ee",.8,.59 if k<=step else .22,x=64,y=64)]
    return label(idx,f"Whisper-seal-{step}",col)


root += [iris(i) for i in range(19)]
root += [slug(19,0),slug(20,-1),slug(21,1)]
root += [crest(22+i,i) for i in range(3)]
root += [masque(25+i,s) for i,s in enumerate(masques)]
root += [whisper(29+i,i) for i in range(3)]
root += ["</svg>"]
(OUT/"Pressroom-Atlas.svg").write_text("\n".join(root)+"\n",encoding="utf-8")
