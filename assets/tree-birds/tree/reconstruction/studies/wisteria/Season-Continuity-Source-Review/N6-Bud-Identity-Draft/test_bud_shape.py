import collections,math,unittest
from bud_shape import ROLES,RINGS,N,silhouette,triplet_gate
class Shape(unittest.TestCase):
    def test_no_false_chain(self):
        self.assertEqual(triplet_gate(2,4,3),(2,4,3))
        for i in range(3):
            a=[2,2,2];a[i]=1
            with self.assertRaises(ValueError):triplet_gate(*a)
        with self.assertRaises(ValueError):triplet_gate(True,2,2)
    def test_watertight_asymmetric_local_profile(self):
        v,ff=silhouette(); edges=collections.Counter()
        for f in ff:
            self.assertEqual(len(set(f)),len(f))
            for x,y in zip(f,(*f[1:],f[0])):edges[tuple(sorted((x,y)))]+=1
        self.assertTrue(all(n==2 for n in edges.values()))
        self.assertLess(RINGS[-1][1],RINGS[2][1]/8)
        self.assertLess(RINGS[0][0],0)
        self.assertTrue(all(math.isfinite(c) for p in v for c in p))
    def test_two_roles_one_visible(self):
        self.assertEqual(len({r[1] for r in ROLES}),2)
        self.assertEqual([r[2:] for r in ROLES],[(True,False),(False,True)])
