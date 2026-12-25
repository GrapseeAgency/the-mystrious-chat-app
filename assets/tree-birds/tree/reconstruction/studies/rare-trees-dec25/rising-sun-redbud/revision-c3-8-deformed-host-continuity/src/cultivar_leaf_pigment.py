"""Rising Sun ('JN2') staged authentic golden-to-speckled-lime mature pigment.
All RGB values are artist swatches inspired by primary cultivar description.
They are not measured RHS color-chip sRGB values; clocks remain editorial.
"""
# g denotes the exact original proximal-to-distal leaf-position cohort.
# The mature interior greens sooner; the distal group retains golden/yellow
# longer, without replacing, resizing, moving, or renewing any original leaf.
PALETTES=(
 ('d9be52','c0d062','a2c76a','92bc66','93b95f'),
 ('dec151','cbd564','aed070','9cc36b','9cbd63'),
 ('e2bb50','d2d463','b6ce64','a6c663','a4c362'),
 ('dfaf4e','dacc61','c1cf65','afca64','aacc68'))
DARKEST=('75a852','7eb250','85b64e','8eb953')
def keys(g):
 o=g*7
 return [(1,'d48547'),(410+o,'d48547'),*[(f+o,c) for f,c in zip((430,449,467,511,542),PALETTES[g])],(566+o,'b49b4a'),(672,'856336')]
def gate(g):
 o=g*7;return [(1,0.),(410+o,0.),(447+o,1.),(542+o,1.),(566+o,0.),(672,0.)]
def fleck(g):
 o=g*7;return [(1,0.),(430+o,0.),(449+o,.14),(467+o,.32),(511+o,.42),(542+o,.31),(566+o,0.),(672,0.)]
