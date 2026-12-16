"""Native proof dates in the inherited Yoshino calendar."""
CAM={
 'wall':'Yoshino | at the garden wall',
 'phone':'Profile | 390 × 844',
 'near':'Yoshino | two summers',
 'ground':'Yoshino | under the autumn crown',
 'litter':'Yoshino | settling on grass',
 'stalk':'Yoshino | a petiole parts',
}
GARDEN_FALL=(1498,1507,1514,1518,1522,1526,1528,1532,1536,1545,1553)
PHONE_FALL=(1507,1514,1518,1522,1526,1528,1532,1536,1545,1553)
GROUND_FALL=(1507,1514,1518,1522,1526,1528,1532,1536,1542,1549)
CONTROL=[('wall',1),('wall',1456),('wall',1567),('wall',1623),('wall',1702)]
COMPARE=[('wall',1514),('wall',1522),('wall',1528),('wall',1536),('wall',1545),
    ('near',1522),('ground',1522),('ground',1536),('litter',1538)]
JOB={
 'trial':[('wall',1518),('wall',1522),('wall',1532),('ground',1522),('wall',1456)],
 'before':COMPARE,
 'phone-before':[('phone',1514),('phone',1522),('phone',1528),('phone',1536)],
 'still':sorted(set(COMPARE+CONTROL+[('wall',t)for t in GARDEN_FALL]+[('near',1507),('near',1514),('near',1536),('near',1545),('litter',1518),('litter',1545),('stalk',1528.46)]),key=lambda r:(r[0],r[1])),
 'portrait':[('phone',t)for t in sorted(set(PHONE_FALL+(1456,1567,1623,1702)))],
 'motion-ground':[('ground',t)for t in GROUND_FALL],
}
