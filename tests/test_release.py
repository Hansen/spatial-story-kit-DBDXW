"""A local file is not enough: documentation assets must be in the archive."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile

ROOT=Path(__file__).resolve().parents[1]


class ReleaseTests(unittest.TestCase):
    def build(self, include_image):
        with tempfile.TemporaryDirectory() as tmp:
            base=Path(tmp);project=base/'project';(project/'scripts').mkdir(parents=True)
            shutil.copy2(ROOT/'scripts/package.py',project/'scripts/package.py')
            for name in ['sample','draft']:
                (project/'output'/name).mkdir(parents=True)
                (project/'output'/name/'video.mp4').write_bytes(b'test fixture')
                (project/'output'/name/'frame.png').write_bytes(b'fixture image')
            (project/'release.json').write_text(json.dumps({'output_directories':['sample'],'documentation_entrypoints':['README.md']}))
            link='output/sample/frame.png' if include_image else 'output/draft/frame.png'
            (project/'README.md').write_text('![image]('+link+')')
            target=base/'release.zip'
            result=subprocess.run([sys.executable,str(project/'scripts/package.py'),'--out',str(target)],capture_output=True,text=True)
            if include_image:
                self.assertEqual(result.returncode,0,result.stderr)
                with zipfile.ZipFile(target) as z:self.assertIn('project/output/sample/frame.png',z.namelist())
            else:
                self.assertEqual(result.returncode,2)
                self.assertIn('说明引用未入包',result.stderr)
                self.assertFalse(target.exists())

    def test_referenced_but_excluded_asset_stops_packaging(self):self.build(False)
    def test_referenced_included_asset_is_archived(self):self.build(True)


if __name__=='__main__':unittest.main()
