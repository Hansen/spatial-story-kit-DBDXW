"""Build a portable evidence bundle and verify every archived file digest."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import unquote
import zipfile

root=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--out',type=Path,required=True)
args=parser.parse_args();target=args.out.resolve()
release=json.loads((root/'release.json').read_text(encoding='utf-8'))
outputs=set(release['output_directories'])
if any(not name or Path(name).name!=name or name in {'.','..'} for name in outputs):
    parser.error('release.json output_directories 只能列 output 下的单层文件夹名')
missing=[name for name in outputs if not (root/'output'/name/'video.mp4').is_file()]
if missing:parser.error('发布清单声明的样片缺失：'+', '.join(sorted(missing)))
if target.exists():parser.error('输出文件已存在，请使用新名字')
if target.is_relative_to(root):parser.error('压缩包请放在模板目录之外，避免自包含')
sha=lambda b:hashlib.sha256(b).hexdigest()
def include(p):
    if not p.is_file():return False
    rel=p.relative_to(root)
    if any(part in {'.venv','__pycache__','.git','local-fonts'} for part in rel.parts):return False
    if p.name in {'.DS_Store','checksums.json'} or p.suffix in {'.pyc','.zip'}:return False
    if rel.parts[0]=='output' and rel.parts[1] not in outputs:return False
    return True
if release.get('public_manifest'):
    # A public release only ships reviewed paths; local logs/new outputs stay local.
    result=subprocess.run([sys.executable,str(root/'scripts/public_audit.py')],capture_output=True,text=True)
    if result.returncode:parser.error('公开检查失败：'+result.stdout+result.stderr)
    names=json.loads((root/release['public_manifest']).read_text(encoding='utf-8'))['files']
    files=sorted(root/name for name in names)
else:
    files=sorted(p for p in root.rglob('*') if include(p))
# Validate actual release contents, not just files that happen to exist locally.
# Historical raw reports are preserved verbatim; only maintained entrypoints
# declared in release.json are checked here.
included={p.resolve() for p in files}
links_checked=0
for name in release['documentation_entrypoints']:
    doc=(root/name).resolve()
    if doc not in included:parser.error('说明入口未入包：'+name)
    for link in re.findall(r'\]\(([^)]+)\)',doc.read_text(encoding='utf-8')):
        link=link.strip().strip('<>')
        if '://' in link or link.startswith(('mailto:','#')):continue
        target_path=(doc.parent/unquote(link.split('#')[0])).resolve()
        if not target_path.is_relative_to(root):parser.error('说明包含包外路径：'+name+' -> '+link)
        present=target_path in included or (target_path.is_dir() and any(p.is_relative_to(target_path) for p in included))
        if not present:parser.error('说明引用未入包：'+name+' -> '+link)
        links_checked+=1
manifest={str(p.relative_to(root)):sha(p.read_bytes()) for p in files}
check=root/'checksums.json'
check.write_text(json.dumps({'algorithm':'sha256','files':manifest},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
target.parent.mkdir(parents=True,exist_ok=True)
with zipfile.ZipFile(target,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    for p in files+[check]:z.write(p,root.name+'/'+str(p.relative_to(root)))
with zipfile.ZipFile(target) as z:
    assert z.testzip() is None
    for name,digest in manifest.items():
        assert sha(z.read(root.name+'/'+name))==digest,name
print(json.dumps({'file':str(target),'files':len(files)+1,'bytes':target.stat().st_size,'sha256':sha(target.read_bytes()),'zip_crc_and_manifest_verified':True,'documentation_links_verified':links_checked},ensure_ascii=False,indent=2))
