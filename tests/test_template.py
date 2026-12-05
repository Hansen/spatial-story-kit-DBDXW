"""Meaningful contract and failure-path checks; no cloud/render service needed."""
import copy
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("water_template", ROOT / "render.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class TemplateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.main = module.Project(ROOT / "examples/city-water.json")
        cls.changed = module.Project(ROOT / "examples/replacement-check.json")

    def altered(self, mutate):
        c = copy.deepcopy(self.main.c)
        mutate(c)
        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", dir=ROOT / "examples", encoding="utf-8") as f:
            json.dump(c, f, ensure_ascii=False); f.flush()
            return module.Project(f.name)

    def test_both_complete_timelines_and_text_bounds(self):
        for p in [self.main, self.changed]:
            result = p.preflight()
            self.assertEqual(result["frames_checked"], p.n)
            self.assertGreater(result["text_instances_checked"], 0)

    def test_actual_font_object_copy_and_timing_substitution(self):
        a,b=self.main,self.changed
        self.assertNotEqual(a.assets[a.c["fonts"]["title"]["file"]]["sha256"], b.assets[b.c["fonts"]["title"]["file"]]["sha256"])
        self.assertNotEqual(a.base.tobytes(), b.base.tobytes())
        self.assertIsNone(b.c["scene"]["plate"])
        self.assertNotEqual(a.c["texts"][0]["text"],b.c["texts"][0]["text"])
        self.assertEqual((a.n,b.n),(720,576))

    def test_seek_is_repeatable_after_another_time(self):
        p=self.changed
        before=p.frame(250).tobytes()
        p.frame(0);p.frame(400)
        self.assertEqual(before,p.frame(250).tobytes())

    def test_missing_asset_is_an_error(self):
        with self.assertRaisesRegex(ValueError,"缺少资产"):
            self.altered(lambda c:c["fonts"]["title"].update(file="missing-font.otf"))

    def test_invalid_timeline_is_an_error(self):
        with self.assertRaisesRegex(ValueError,"时间区间"):
            self.altered(lambda c:c["timeline"].update(plate_in=[8,4]))

    def test_camera_edge_is_an_error(self):
        with self.assertRaisesRegex(ValueError,"场景边缘"):
            self.altered(lambda c:c["timeline"]["camera"][0].update(view=[1,0,0]))

    def test_unknown_object_is_an_error(self):
        with self.assertRaisesRegex(ValueError,"未知对象"):
            self.altered(lambda c:c["texts"][3].update(object="unknown"))

    def test_sampling_past_end_is_rejected_before_render(self):
        with self.assertRaisesRegex(ValueError,"sample_times"):
            self.altered(lambda c:c["qa"].update(sample_times=[31]))

    def test_missing_glyph_is_an_error(self):
        with self.assertRaisesRegex(ValueError,"缺字"):
            self.altered(lambda c:c["texts"][0].update(text="\U0010ffff"))

    def test_long_copy_is_not_silently_clipped(self):
        p=self.altered(lambda c:c["texts"][0].update(text="这个标题太长了"*30))
        with self.assertRaisesRegex(ValueError,"安全区"):
            p.preflight()


if __name__ == "__main__":
    unittest.main()
