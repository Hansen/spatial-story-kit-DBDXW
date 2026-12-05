"""Second-topic contracts: continuity, topology, safety, backward compatibility."""
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
def engine(path, name):
    spec=importlib.util.spec_from_file_location(name,path)
    mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
    return mod
new=engine(ROOT/'render.py','current')
old=engine(ROOT/'validation/learning-feedback/before/render-v0.1.py','historical')

class LearningTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.p=new.Project(ROOT/'examples/learning-feedback.json')

    def altered(self, mutate):
        c=copy.deepcopy(self.p.c);mutate(c)
        with tempfile.NamedTemporaryFile(mode='w',suffix='.json',dir=ROOT/'examples',encoding='utf-8') as f:
            json.dump(c,f,ensure_ascii=False);f.flush()
            return new.Project(f.name)

    def test_entire_loop_preflight_and_no_content_gap(self):
        self.assertEqual(self.p.preflight()['frames_checked'],816)
        for n in range(self.p.n):
            t=n/self.p.fps
            visible=[q for q in self.p.c['texts'] if q['id'].startswith('card-main-') and new.opacity(t,q)>0]
            self.assertEqual(len(visible),1,f'card content at {t}')

    def test_motion_and_state_at_stations_and_callback(self):
        for t,xy,state in [(8,[510,465],'attempt'),(14,[1380,465],'feedback'),(20,[1380,780],'revision'),(25,[510,780],'retest'),(28,[510,465],'retest')]:
            for actual,expected in zip(self.p.object_anchor('exercise',t),xy):
                self.assertAlmostEqual(actual,expected,places=7)
            self.assertEqual(self.p.token_state(t)['id'],state)
        self.assertEqual(list(self.p.object_anchor('exercise',0)),list(self.p.object_anchor('exercise',33)))

    def test_seek_is_deterministic_in_both_directions(self):
        p=self.p;before=hashlib.sha256(p.frame(468).tobytes()).hexdigest()
        p.frame(800);p.frame(0)
        self.assertEqual(before,hashlib.sha256(p.frame(468).tobytes()).hexdigest())

    def test_open_loop_is_rejected(self):
        with self.assertRaisesRegex(ValueError,'首尾闭合'):
            self.altered(lambda c:c['scene']['path'][-1].__setitem__(1,500))

    def test_incomplete_motion_is_rejected(self):
        with self.assertRaisesRegex(ValueError,'覆盖完整片长'):
            self.altered(lambda c:c['scene']['objects'][-1]['motion'].pop())

    def test_card_clipping_and_text_overflow_are_rejected(self):
        with self.assertRaisesRegex(ValueError,'运动卡片超出'):
            self.altered(lambda c:c['scene']['objects'][-1]['motion'][2].update(xy=[80,400])).preflight()
        with self.assertRaisesRegex(ValueError,'文字超出运动卡片'):
            self.altered(lambda c:next(t for t in c['texts'] if t['id']=='card-main-0').update(text='这句话会超出卡片内部宽度')).preflight()

    def test_original_topics_match_v01_pixels(self):
        # Opening, both transitions, spatial middle, and closing for BOTH originals.
        for name in ['city-water','replacement-check']:
            a=old.Project(ROOT/f'examples/{name}.json');b=new.Project(ROOT/f'examples/{name}.json')
            for ratio in [0,.18,.27,.5,.7,.82,.95]:
                n=round(a.n*ratio)
                self.assertEqual(a.frame(n).tobytes(),b.frame(n).tobytes(),f'{name}: frame {n}')

if __name__=='__main__':unittest.main()
