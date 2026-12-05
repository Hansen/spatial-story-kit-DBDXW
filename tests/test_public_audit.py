"""Public releases must fail closed on leaked paths, symlinks and missing linked files."""
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('public_audit', ROOT / 'scripts/public_audit.py')
audit = importlib.util.module_from_spec(spec); spec.loader.exec_module(audit)


class PublicAuditTests(unittest.TestCase):
    def fixture(self, root):
        files = ['README.md', 'LICENSE', 'NOTICE.md', 'CREDITS.md', 'assets/fonts/SourceHanSans-LICENSE.txt', 'ASSETS.json', 'public-files.json']
        for name in files:
            p = root / name; p.parent.mkdir(parents=True, exist_ok=True); p.write_text('Fixture\n')
        (root / 'ASSETS.json').write_text('{"assets": []}')
        (root / 'public-files.json').write_text(json.dumps({'files': files}))

    def test_clean_fixture_and_missing_link(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp); self.fixture(root)
            self.assertTrue(audit.audit(root)['passed'])
            (root / 'README.md').write_text('![failure](missing.png)')
            result = audit.audit(root)
            self.assertFalse(result['passed'])
            self.assertTrue(any('unpublished link' in e for e in result['errors']))

    def test_private_path_is_flagged_without_echoing_value(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp); self.fixture(root)
            secret_path = '/' + 'Users' + '/' + 'private-person' + '/project'
            (root / 'README.md').write_text(secret_path)
            result = audit.audit(root)
            self.assertFalse(result['passed'])
            self.assertNotIn('private-person', json.dumps(result))

    def test_symlink_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp); self.fixture(root)
            (root / 'README.md').unlink()
            (root / 'README.md').symlink_to(root / 'NOTICE.md')
            self.assertTrue(any('symlink' in e for e in audit.audit(root)['errors']))

    def test_current_public_manifest(self):
        result = audit.audit(ROOT)
        self.assertTrue(result['passed'], result['errors'])
