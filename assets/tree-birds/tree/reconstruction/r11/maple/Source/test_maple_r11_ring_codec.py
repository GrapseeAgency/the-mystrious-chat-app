import unittest
from maple_r11_ring_codec import infer_tube, encode_birth, Tube


def tube(w,n,shift=0,caps=()):
    edges=[]
    for r in range(n):
        for i in range(w):
            edges.append((r*w+i,r*w+(i+1)%w))
            if r<n-1:edges.append((r*w+i,(r+1)*w+(i+shift)%w))
    for j,side in enumerate(caps):
        edges += [((0 if side==0 else (n-1)*w)+i,n*w+j) for i in range(w)]
    return edges


class Rings(unittest.TestCase):
    def test_ordered_rings_and_optional_caps(self):
        for w in (8,10,12,16,18,24):
            for n in (2,3,5,10):
                for d in (0,-1,1):
                    for caps in ((),(0,),(1,),(0,1),(1,0)):
                        self.assertEqual(infer_tube(w*n+len(caps),tube(w,n,d,caps)),Tube(w,n,caps))

    def test_invalid_radial_edge_and_long_jump_do_not_pass(self):
        x=tube(8,6)
        with self.assertRaises(ValueError): infer_tube(48,x[1:])
        with self.assertRaises(ValueError): infer_tube(48,[*x,(0,47)])

    def test_chronology_preserves_nonuniform_native_profile(self):
        v=encode_birth(Tube(8,5,(1,0)),[0.,.04,.20,.60,1.],10.,20.)
        self.assertEqual(len(v),42)
        self.assertEqual(v[:8],[110.]*8)
        self.assertAlmostEqual(v[8],110.4)
        self.assertAlmostEqual(v[16],112.)
        self.assertEqual(v[32:40],[120.]*8)
        self.assertEqual(v[-2:],[120.,110.])

    def test_cannot_silently_assume_source_profile(self):
        for profile in ([],[.1,1.],[0.,.9,.6,1.],[0.,.5,.8]):
            with self.assertRaises(ValueError): encode_birth(Tube(8,5,()),profile,1.,2.)


if __name__=="__main__":
    unittest.main()
