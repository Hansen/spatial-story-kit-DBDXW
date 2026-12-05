"""Read-only environment check. Runs even before third-party packages exist."""
import argparse
import importlib.metadata
import json
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
TESTED_PYTHON = {(3, 11), (3, 12)}


def inspect_environment():
    checks = []
    version = sys.version_info[:2]
    checks.append({"name": "Python", "ok": version in TESTED_PYTHON,
                   "actual": sys.version.split()[0],
                   "expected": "3.11 或 3.12（已实测）",
                   "fix": "用 Python 3.11/3.12 创建新环境，或运行 scripts/setup_env.py 自动寻找。其他版本未纳入本包验证。"})
    for line in (ROOT / 'requirements.txt').read_text(encoding='utf-8').splitlines():
        if not line.strip() or line.startswith('#'):
            continue
        name, expected = line.split('==')
        try:
            actual = importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError:
            actual = None
        checks.append({"name": name, "ok": actual == expected, "actual": actual,
                       "expected": expected,
                       "fix": "用当前虚拟环境的 python -m pip install -r requirements.txt 安装固定依赖。"})
    for name in ['ffmpeg', 'ffprobe']:
        path = shutil.which(name)
        actual, ok = None, False
        if path:
            try:
                p = subprocess.run([path, '-version'], capture_output=True, text=True, timeout=10)
                actual = (p.stdout or p.stderr).splitlines()[0]
                ok = p.returncode == 0
            except (OSError, subprocess.TimeoutExpired, IndexError) as exc:
                actual = str(exc)
        checks.append({"name": name, "ok": ok, "actual": actual, "path": path,
                       "expected": "可在 PATH 中运行", "fix": "按 START-HERE.md 安装 FFmpeg，重新打开终端后重试。"})
    return {"passed": all(x['ok'] for x in checks), "python_executable": sys.executable,
            "checks": checks, "scope": "只检查环境；不安装、不渲染、不代表样片验收。"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--json', action='store_true')
    args = parser.parse_args()
    report = inspect_environment()
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        for item in report['checks']:
            print('{} {}: {}；预期 {}'.format('通过' if item['ok'] else '待处理', item['name'],
                                             item['actual'] or '未找到', item['expected']))
            if not item['ok']:
                print('  下一步：' + item['fix'])
        print('环境检查通过。下一步运行 render.py check。' if report['passed'] else
              '环境尚未就绪；按上面的待处理项修正后重新检查。')
    return 0 if report['passed'] else 2


if __name__ == '__main__':
    sys.exit(main())
