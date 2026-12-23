import math
import unittest
from dismantlelab.model import Equipment, Plan, Assumptions, Limits, evaluate, search

A=Assumptions(2,10,50,10,5)
L=Limits(1000,100,100)


class GeometryTests(unittest.TestCase):
    def test_annulus_matches_outer_minus_inner(self):
        e=Equipment("Pipe",3,.5,.01,7850)
        expected=math.pi/4*(.5**2-.48**2)*3
        self.assertAlmostEqual(e.volume,expected)
        self.assertAlmostEqual(e.mass,expected*7850)

    def test_plate_reference(self):
        e=Equipment("Plate",2,1,.01,7850)
        r=evaluate(e,Plan(2,2),A,L)
        self.assertAlmostEqual(e.mass,157)
        self.assertAlmostEqual(r.piece_mass,39.25)
        self.assertAlmostEqual(r.cut_length,3)
        self.assertEqual(r.seam_count,2)
        self.assertAlmostEqual(r.total_hours,1.5+2/6)
        self.assertAlmostEqual(r.estimated_cost,r.total_hours*50+45)

    def test_periodic_seams(self):
        e=Equipment("Cylindrical shell",4,1,.01,7850)
        r=evaluate(e,Plan(3,2),A,L)
        self.assertEqual(r.seam_count,4)
        self.assertAlmostEqual(r.cut_length,2*math.pi*.99+8)
        self.assertAlmostEqual(r.piece_mass*6,e.mass)

    def test_one_sector(self):
        e=Equipment("Pipe",4,1,.01,7850)
        r=evaluate(e,Plan(3,1),A,L)
        self.assertEqual(r.seam_count,2)
        self.assertEqual(r.longitudinal_length,0)

    def test_no_split(self):
        e=Equipment("Pipe",4,1,.01,7850)
        r=evaluate(e,Plan(1,1),A,L)
        self.assertEqual(r.cut_length,0)
        self.assertEqual(r.total_hours,0)
        self.assertEqual(r.estimated_cost,15)

    def test_invalid_inputs(self):
        for args in [("Pipe",1,1,.5,7850),("Plate",0,1,.01,7850),("Plate",1,1,.01,float("nan")),("Box",1,1,.01,7850)]:
            with self.assertRaises(ValueError): Equipment(*args)
        for args in [(0,1),(1,201),(1.2,2),(True,1)]:
            with self.assertRaises(ValueError): Plan(*args)
        with self.assertRaises(ValueError): Assumptions(0,0,0,0,0)
        with self.assertRaises(ValueError): Assumptions(1,-1,0,0,0)
        with self.assertRaises(ValueError): Limits(0,1,1)

    def test_limits_and_search(self):
        e=Equipment("Plate",2,1,.01,7850)
        caps=Limits(40,1,.5)
        self.assertFalse(evaluate(e,Plan(1,1),A,caps).feasible)
        self.assertTrue(evaluate(e,Plan(2,2),A,caps).feasible)
        for obj in ("Estimated time","Estimated cost","Piece count"):
            ranked=search(e,A,caps,5,5,obj)
            self.assertEqual(ranked[0].plan,Plan(2,2))
            self.assertTrue(all(r.feasible for r in ranked))
        self.assertEqual(search(e,A,caps,1,1),[])

    def test_equality_at_limits(self):
        e=Equipment("Plate",2,1,.01,7850)
        self.assertTrue(evaluate(e,Plan(2,2),A,Limits(39.25,1,.5)).feasible)

    def test_all_objectives_match_bruteforce(self):
        e=Equipment("Pipe",6,.3239,.0095,7850)
        caps=Limits(80,3,.6)
        all_results=[evaluate(e,Plan(i,j),A,caps) for i in range(1,9) for j in range(1,9)]
        good=[r for r in all_results if r.feasible]
        for obj,field in [("Estimated cost","estimated_cost"),("Estimated time","total_hours")]:
            best=search(e,A,caps,8,8,obj)[0]
            self.assertEqual(getattr(best,field),min(getattr(r,field) for r in good))
        self.assertEqual(search(e,A,caps,8,8,"Piece count")[0].plan.pieces,min(r.plan.pieces for r in good))

if __name__ == "__main__":
    unittest.main()
