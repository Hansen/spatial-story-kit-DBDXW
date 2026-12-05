"""Installation-entry contracts without network access or modifying user envs."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class OnboardingTests(unittest.TestCase):
    def setup_command(self, *args):
        return subprocess.run([sys.executable, str(ROOT/'scripts/setup_env.py'), *args],
                              capture_output=True, text=True)

    def test_probe_does_not_create_environment(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp)/'new-env'
            result = self.setup_command('--python', sys.executable, '--env', str(target), '--probe')
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertFalse(target.exists())

    def test_missing_interpreter_gives_actionable_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = self.setup_command('--python', str(Path(tmp)/'no-python'), '--probe')
            self.assertEqual(result.returncode, 2)
            self.assertIn('START-HERE.md', result.stderr)

    def test_existing_environment_is_preserved(self):
        with tempfile.TemporaryDirectory() as tmp:
            marker = Path(tmp)/'keep-me.txt';marker.write_text('existing user data')
            result = self.setup_command('--python', sys.executable, '--env', tmp)
            self.assertEqual(result.returncode, 2)
            self.assertIn('环境目录已存在', result.stderr)
            self.assertEqual(marker.read_text(), 'existing user data')

    def test_doctor_reports_missing_ffmpeg_without_traceback(self):
        env = os.environ.copy();env['PATH']=''
        result = subprocess.run([sys.executable, str(ROOT/'scripts/doctor.py'), '--json'],
                                capture_output=True, text=True, env=env)
        self.assertEqual(result.returncode, 2)
        report = json.loads(result.stdout)
        checks = {c['name']: c for c in report['checks']}
        self.assertFalse(checks['ffmpeg']['ok'])
        self.assertFalse(checks['ffprobe']['ok'])
        self.assertIn('START-HERE.md', checks['ffmpeg']['fix'])


if __name__ == '__main__':
    unittest.main()
