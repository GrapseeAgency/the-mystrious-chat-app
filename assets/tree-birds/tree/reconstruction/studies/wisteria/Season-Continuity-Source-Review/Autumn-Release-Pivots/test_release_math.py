import math
import unittest
from release_math import initial_velocity, motion, point_controls, require_contact, visible_roles

class Release(unittest.TestCase):
    def test_requires_repeated_seated_patch(self):
        require_contact(3,2,(0,0,0),(.0008,0,0),.001,.016)
        for args in ((3,0,(0,0,0),(0,0,0),0,0),(3,2,(0,0,0),(.0011,0,0),0,0),(3,2,(0,0,0),(0,0,0),.021,0)):
            with self.assertRaises(ValueError):require_contact(*args)
    def test_release_inherits_position_velocity(self):
        x=(1.001,2.,3.); v=initial_velocity((1.,2.,3.),x,1/60)
        self.assertEqual(motion(x,v,0),(x,v))
        self.assertEqual(visible_roles(-1e-6),(True,False))
        self.assertEqual(visible_roles(0),(False,True))
        with self.assertRaises(ValueError):initial_velocity((0,0,0),(3,2,1),1/60)
    def test_bezier_matches_ballistic_and_keeps_frame_time_linear(self):
        x,v=(1.,2.,3.),(.2,-.04,.08); T=.1
        for i,ctrl in enumerate(point_controls(x,v,30,T)):
            for s in (0,.13,.25,.5,.76,1):
                w=((1-s)**3,3*(1-s)**2*s,3*(1-s)*s*s,s**3)
                t=sum(a*p[0] for a,p in zip(w,ctrl))
                y=sum(a*p[1] for a,p in zip(w,ctrl))
                self.assertTrue(math.isclose(t,s*T*30,abs_tol=1e-14))
                self.assertTrue(math.isclose(y,motion(x,v,s*T)[0][i],abs_tol=1e-14))

if __name__=="__main__":unittest.main()
