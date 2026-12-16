"""Same original lenses and calendar, with unbroken local motion samples."""
CAM={
 'wall':'Yoshino | at the garden wall',
 'shoot':'Yoshino | from a single bud',
 'phone':'Profile | 390 × 844',
 'near':'Yoshino | two summers',
 'stem':'Yoshino | out into the light',
 'bud':'Yoshino | the early lateral',
 'stalk':'Yoshino | a petiole parts',
}
WALL=(1,22,49,113,203,217,234,337,533,843,949,1282,1327,1362,1382,1391,*range(1449,1462,2),1498,1522,1545,1567,*range(1577,1588,2),1620,1623,1626,1646,1702)
PHONE=(1,49,203,533,843,949,1327,1382,1403,1452,1456,1460,1522,1567,1623,1702)
DETAIL=([('shoot',1),('shoot',22),('bud',113)]+[('stem',t)for t in range(206,222,2)]+[('near',t)for t in (1382,1397,1403,1419,1456)]+[('stalk',1528.46)]+[('near',t)for t in (1623,1632,1642,1646)])
BEFORE=[('wall',1),('wall',843),('wall',1455),('wall',1583),('wall',1702),('stem',216),('near',1397),('stalk',1528.46)]
PHONE_BEFORE=[('phone',1456),('phone',1522),('phone',1567)]
JOBS={'whole':[('wall',t)for t in WALL],'phone':[('phone',t)for t in PHONE], 'detail':DETAIL,
      'before':BEFORE,'phone-before':PHONE_BEFORE, 'trial':[('stem',216),('wall',843),('wall',1455),('wall',1583)]}
assert all(x in JOBS['whole']+JOBS['detail']for x in BEFORE)
assert all(x in JOBS['phone']for x in PHONE_BEFORE)
