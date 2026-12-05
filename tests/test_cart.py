"""Keep the independently authored topic inside the maintained test surface."""
import importlib.util
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('cart_engine',ROOT/'render.py')
engine=importlib.util.module_from_spec(spec);spec.loader.exec_module(engine)


class CartExampleTests(unittest.TestCase):
    def test_full_timeline_and_persistent_order_content(self):
        project=engine.Project(ROOT/'examples/cart-shipping.json')
        result=project.preflight()
        self.assertEqual(result['frames_checked'],960)
        for frame in range(project.n):
            visible=[cue for cue in project.c['texts']
                     if cue['id'].startswith('card-main-') and engine.opacity(frame/project.fps,cue)>0]
            self.assertEqual(len(visible),1,frame)
            self.assertEqual(visible[0]['object'],project.c['scene']['token']['object'])


if __name__=='__main__':unittest.main()
