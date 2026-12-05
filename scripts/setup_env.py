"""Find a tested Python and create a NEW local environment with pinned packages.

Uses only the standard library; does not download Python or install FFmpeg.
An existing environment is never overwritten.
"""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
SUPPORTED = {(3, 11), (3, 12)}


def candidates(explicit=None):
    if explicit:
        return [[explicit]]
    result = [[sys.executable]]
    for name in ['python3.12', 'python3.11', 'python3', 'python']:
        found = shutil.which(name)
        if found:
            result.append([found])
    if sys.platform == 'win32' and shutil.which('py'):
        result.extend([['py', '-3.12'], ['py', '-3.11']])
    return result


def find_python(explicit=None):
    for command in candidates(explicit):
        try:
            p = subprocess.run(command + ['-c', 'import sys,json;print(json.dumps([sys.executable,list(sys.version_info[:2])]))'],
                               capture_output=True, text=True, timeout=10)
            executable, version = json.loads(p.stdout)
            if p.returncode == 0 and tuple(version) in SUPPORTED:
                return executable, '.'.join(map(str, version))
        except (OSError, subprocess.TimeoutExpired, ValueError, TypeError):
            continue
    raise ValueError('没有找到已测试的 Python 3.11/3.12。请看 START-HERE.md 的“没有合适的 Python”；已装但不在 PATH 时用 --python 指定解释器完整路径。')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--python', help='Optional explicit interpreter path')
    parser.add_argument('--env', type=Path, default=ROOT / '.venv', help='New environment directory; default package/.venv')
    parser.add_argument('--probe', action='store_true', help='Only report the discovered interpreter; no writes or installs')
    args = parser.parse_args()
    try:
        executable, version = find_python(args.python)
        print('找到 Python {}：{}'.format(version, executable), flush=True)
        if args.probe:
            return 0
        env = args.env.resolve()
        if env.exists():
            raise ValueError('环境目录已存在，未修改：{}。已有环境请运行其中的 python scripts/doctor.py；需要另建时用 --env 指定新目录。'.format(env))
        subprocess.run([executable, '-m', 'venv', str(env)], check=True)
        python = env / ('Scripts/python.exe' if sys.platform == 'win32' else 'bin/python')
        subprocess.run([str(python), '-m', 'pip', 'install', '-r', str(ROOT / 'requirements.txt')], check=True)
        print('虚拟环境与 Python 依赖安装完成：{}'.format(env), flush=True)
        return subprocess.run([str(python), str(ROOT / 'scripts/doctor.py')]).returncode
    except (ValueError, OSError, subprocess.CalledProcessError) as exc:
        print('未完成：{}'.format(exc), file=sys.stderr)
        print('若已经创建了环境，先运行该环境的 doctor.py 定位问题；不要覆盖删除现有环境。', file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())
