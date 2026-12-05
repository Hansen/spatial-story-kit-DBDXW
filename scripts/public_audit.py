"""Check the explicit public file set; never print matched secret values."""
import argparse
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
PATTERNS = {
    'personal-home': r'/(?:Users|home)/[A-Za-z0-9_.-]+/',
    'temporary-host-path': r'/(?:private/)?tmp/[A-Za-z0-9_.-]+',
    'windows-home': r'[A-Za-z]:\\Users\\[^\\\s]+\\',
    'private-key': r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----',
    'provider-token': r'\b(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{40,}|sk-(?:proj-)?[A-Za-z0-9_-]{30,}|AKIA[A-Z0-9]{16})\b',
    'credential-assignment': r'(?i)(?:api_key|api_secret|password|access_token)\s*[=:]\s*[\"\x27][A-Za-z0-9_+/=-]{12,}[\"\x27]',
}
TEXT = {'.py', '.md', '.json', '.txt', '.yml', '.yaml', '.html', '.toml'}
MEDIA = {'.png', '.jpg', '.mp4', '.m4a', '.otf'}


class Links(HTMLParser):
    def __init__(self):
        super().__init__(); self.links = []

    def handle_starttag(self, tag, attrs):
        self.links += [v for k, v in attrs if k in {'src', 'href', 'poster'} and v]


def audit(root=ROOT):
    manifest = root / 'public-files.json'
    names = json.loads(manifest.read_text(encoding='utf-8'))['files']
    errors = []
    paths = set()
    if len(names) != len(set(names)):
        errors.append('duplicate public file')
    for name in names:
        p = root / name
        rel = Path(name)
        if rel.is_absolute() or '..' in rel.parts or not p.resolve().is_relative_to(root.resolve()):
            errors.append('unsafe manifest path'); continue
        if any(part in {'.git', '.venv', '__pycache__', 'local-fonts'} or part.startswith('.env') for part in rel.parts):
            errors.append('private filename: ' + name)
        if any((root / Path(*rel.parts[:i])).is_symlink() for i in range(1, len(rel.parts) + 1)):
            errors.append('symlink: ' + name); continue
        if not p.is_file():
            errors.append('missing: ' + name); continue
        if p.stat().st_size > 50 * 1024 * 1024:
            errors.append('over public file size policy: ' + name)
        paths.add(p.resolve())
    links_checked = 0
    for p in sorted(paths):
        if p.suffix not in TEXT and p.name not in {'LICENSE', '.gitignore', '.gitattributes'}:
            continue
        value = p.read_text(encoding='utf-8')
        name = p.relative_to(root.resolve()).as_posix()
        for label, pattern in PATTERNS.items():
            if re.search(pattern, value): errors.append(label + ': ' + name)
        links = []
        if p.suffix == '.md': links = re.findall(r'\]\(([^)]+)\)', value)
        if p.suffix == '.html':
            parser = Links(); parser.feed(value); links = parser.links
        for link in links:
            link = link.strip().strip('<>')
            url = urlsplit(link)
            if url.scheme or url.netloc or not url.path: continue
            target = (p.parent / unquote(url.path)).resolve()
            if not target.is_relative_to(root.resolve()):
                errors.append('outside link: ' + name); continue
            if target not in paths and not (target.is_dir() and any(x.is_relative_to(target) for x in paths)):
                errors.append('unpublished link: ' + name + ' -> ' + link)
            links_checked += 1
    asset_entries = json.loads((root / 'ASSETS.json').read_text(encoding='utf-8'))['assets']
    registered = set()
    for asset in asset_entries:
        p = (root / asset['file']).resolve(); registered.add(p)
        if p not in paths:
            errors.append('unpublished asset: ' + asset['file']); continue
        if hashlib.sha256(p.read_bytes()).hexdigest() != asset['sha256'] or p.stat().st_size != asset['bytes']:
            errors.append('asset digest/size mismatch: ' + asset['file'])
        if not asset.get('origin') or not asset.get('license'):
            errors.append('asset provenance missing: ' + asset['file'])
    for p in paths:
        if p.suffix in MEDIA and p not in registered:
            errors.append('unregistered media: ' + p.relative_to(root.resolve()).as_posix())
    for name in ['LICENSE', 'NOTICE.md', 'CREDITS.md', 'assets/fonts/SourceHanSans-LICENSE.txt']:
        if (root / name).resolve() not in paths: errors.append('missing notice: ' + name)
    return {'passed': not errors, 'public_files': len(names), 'local_links_checked': links_checked,
            'assets_checked': len(asset_entries), 'errors': errors,
            'scope': 'Explicit public files, local links, asset hashes/provenance fields and selected privacy patterns. Not a legal opinion or exhaustive secret detector.'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=ROOT)
    args = parser.parse_args()
    result = audit(args.root.resolve())
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result['passed'] else 2


if __name__ == '__main__':
    raise SystemExit(main())
