"""Render and verify short copies of both relations, including real audio muxing."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def shortened(config):
    c = json.loads(json.dumps(config))
    ratio = 2 / c['timeline']['duration']
    c['output'].update(width=320, height=180, fps=12)
    c['timeline']['duration'] = 2
    for key, value in c['timeline'].items():
        if key == 'camera':
            for frame in value: frame['time'] *= ratio
        elif isinstance(value, list):
            c['timeline'][key] = [t * ratio for t in value]
    for text in c['texts']:
        for key in ['at', 'fade']: text[key] = [t * ratio for t in text[key]]
    for obj in c['scene']['objects']:
        for frame in obj.get('motion', []): frame['time'] *= ratio
    for state in c['scene'].get('token', {}).get('states', []): state['time'] *= ratio
    for key in ['fade_in', 'fade_out']:
        if key in c['audio']: c['audio'][key] *= ratio
    # Snap requests to existing frame timestamps; the last original sample may
    # land beyond the last frame after compressing to 24 total frames.
    c['qa']['sample_times'] = sorted({min(23, int(t * ratio * 12)) / 12 for t in c['qa']['sample_times']})
    return c


def main():
    results = []
    with tempfile.TemporaryDirectory(prefix='spatial-story-smoke-') as tmp:
        for name in ['city-water', 'cart-shipping']:
            c = shortened(json.loads((ROOT / 'examples' / (name + '.json')).read_text()))
            # Configuration stays next to examples so relative assets resolve exactly as in normal use.
            with tempfile.NamedTemporaryFile(mode='w', suffix='.json', dir=ROOT / 'examples', encoding='utf-8') as file:
                json.dump(c, file, ensure_ascii=False); file.flush()
                out = Path(tmp) / name
                for command in [['render', '--config', file.name, '--out', str(out)], ['verify', '--out', str(out)]]:
                    run = subprocess.run([sys.executable, str(ROOT / 'render.py')] + command, capture_output=True, text=True)
                    if run.returncode:
                        raise RuntimeError(name + ' ' + command[0] + ': ' + run.stdout + run.stderr)
                result = json.loads((out / 'verification.json').read_text())
                results.append({'topic': name, 'passed': result['passed'], 'checks': result['checks']})
    print(json.dumps({'passed': all(x['passed'] for x in results), 'cases': results,
                      'scope': 'Two 2-second 320x180 12fps engineering tests; not readability or full-length visual acceptance.'}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
