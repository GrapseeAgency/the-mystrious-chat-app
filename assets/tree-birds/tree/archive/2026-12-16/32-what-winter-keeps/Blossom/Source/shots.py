"""Existing optics; the study follows one surface from same autumn to next summer."""
CAM={'wall':'Yoshino | at the garden wall','phone':'Profile | 390 × 844',
     'ground':'Yoshino | under the autumn crown','litter':'Yoshino | settling on grass'}
EARLY=(1,22,113,203,337,533,843,949,1327,1382,1391,1455,1498,1522)
OLD_PHONE=(1,49,203,533,843,949,1382,1456,1522)
LATE=(1545,1548,1549,1554,1560,1567,1576,1585,1607,1623,1632,1646,1665,1685,1702)
PHONE_LATE=(1548,1549,1554,1560,1567,1585,1607,1623,1646,1685,1702)
FLOOR=(1548,1549,1554,1560,1567,1585,1607,1623,1646,1665,1685,1702)
JOB={
 'whole':[('wall',t)for t in sorted(set(LATE+(1,1455,1522)))],
 'phone':[('phone',t)for t in sorted(set(PHONE_LATE+(1,1456,1522)))],
 'floor':[('ground',t)for t in FLOOR],
 'detail':[('litter',t)for t in (1548,1549,1560,1567,1585,1623,1685)],
 'old-wall':[('wall',t)for t in (1,1455,1522,1549,1567,1623,1702)],
 'old-phone':[('phone',t)for t in (1,1456,1522,1549,1567,1623,1702)],
 'old-floor':[('ground',t)for t in (1548,1549,1567,1623,1702)],
 'old-detail':[('litter',t)for t in (1549,1567,1623)],
 'trial':[('wall',1549),('wall',1567),('wall',1623),('ground',1549),('ground',1567),('ground',1623),
          ('litter',1549),('litter',1567)]
}
