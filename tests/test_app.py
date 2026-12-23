"""Streamlit integration and interaction checks."""
import unittest
from pathlib import Path
from streamlit.testing.v1 import AppTest
from dismantlelab.model import Equipment, Plan, Assumptions, Limits, evaluate
from dismantlelab.visuals import cylinder_isometric_figure
import math

APP = Path(__file__).resolve().parents[1] / "app.py"


class AppTests(unittest.TestCase):
    def setUp(self):
        self.app=AppTest.from_file(str(APP),default_timeout=30).run()
        self.assertFalse(list(self.app.exception))

    def find(self, collection, label):
        return next(w for w in getattr(self.app,collection) if w.label==label)

    def test_geometry_switching(self):
        for geometry in ("Plate","Pipe","Cylindrical shell"):
            self.find("selectbox","Geometry").select(geometry).run()
            self.assertFalse(list(self.app.exception))
            self.assertTrue(self.find("metric","Equipment mass").value.endswith("kg"))

    def test_plan_interaction(self):
        self.find("slider","Axial divisions").set_value(1).run()
        self.find("slider","Circumferential sectors").set_value(1).run()
        self.assertFalse(list(self.app.exception))
        self.assertEqual(self.find("metric","Equal pieces").value,"1")
        self.assertEqual(self.find("metric","Estimated path").value,"0.00 m")
        self.assertTrue(any("exceeds" in w.value for w in self.app.warning))

    def test_invalid_geometry(self):
        self.find("number_input","Thickness (mm)").set_value(1000.).run()
        self.assertFalse(list(self.app.exception))
        self.assertTrue(any("half" in e.value for e in self.app.error))

    def test_browser_compatible_default_and_toggle(self):
        toggle=self.find("checkbox","Interactive 3D (requires WebGL)")
        self.assertFalse(toggle.value)
        self.assertTrue(any("Isometric mid-wall" in item.value for item in self.app.markdown))
        toggle.check().run()
        self.assertFalse(list(self.app.exception))
        self.assertTrue(any("Interactive 3D mid-wall" in item.value for item in self.app.markdown))
        self.find("checkbox","Interactive 3D (requires WebGL)").uncheck().run()
        self.assertFalse(list(self.app.exception))
        self.assertTrue(any("Isometric mid-wall" in item.value for item in self.app.markdown))

    def test_isometric_svg_traces(self):
        eq=Equipment("Pipe",4,1,.01,7850)
        a=Assumptions(2,10,50,10,0)
        limits=Limits(250,1.5,2)
        for plan in (Plan(1,1),Plan(3,3),Plan(40,24)):
            fig=cylinder_isometric_figure(eq,evaluate(eq,plan,a,limits))
            self.assertTrue(all(trace.type == "scatter" for trace in fig.data))
            self.assertTrue(all(math.isfinite(float(value)) for trace in fig.data for value in trace.x))
            self.assertTrue(all(math.isfinite(float(value)) for trace in fig.data for value in trace.y))
            self.assertTrue(any(trace.fill == "toself" for trace in fig.data))

    def test_empty_search(self):
        self.find("slider","Maximum axial divisions").set_value(1).run()
        self.find("slider","Maximum width / sector divisions").set_value(1).run()
        self.assertFalse(list(self.app.exception))
        self.assertTrue(any("No feasible" in w.value for w in self.app.warning))

if __name__ == "__main__":
    unittest.main()
