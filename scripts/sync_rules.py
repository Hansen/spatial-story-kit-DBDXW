"""Rebuild the human-readable rule table from the package's case registry."""
import json
from pathlib import Path

root=Path(__file__).resolve().parents[1]
c=json.loads((root/'rule-registry.json').read_text(encoding='utf-8'))
lines=['# 跨题材规则表', '', '由 `rule-registry.json` 生成；修改登记表后运行 `python scripts/sync_rules.py`。', '', c['scope'], '',
       '| 规则 | 本次处理 | 当前规则 | 证据与边界 |','|---|---|---|---|']
for r in c['rules']:
    clean=lambda x:x.replace('|','\\|').replace('\n',' ')
    lines.append('| '+' | '.join(clean(x) for x in [r['id'],r['decision'],r['rule'],r['evidence']+'；'+r['limit']])+' |')
lines+=['','时间点指向 [最终样片](output/learning-feedback/video.mp4)；旧稿证据在 [案例目录](validation/learning-feedback/CASE.md)。本表没有把作者自检提升为用户审美验收。','']
if c.get('independent_case'):
    lines+=['## 独立上手新增证据','',
            '详见 [首次试用与修正复验]('+c['independent_case']+')。同宿主新助手不是普通人类新手；新题复用已有闭环，不等于增加一种关系。','',
            '| 规则 | 独立试用发现 |','|---|---|']
    for r in c['rules']:
        if r.get('independent_onboarding'):
            lines.append('| '+r['id']+' | '+r['independent_onboarding']['finding'].replace('|','\\|')+' |')
    lines.append('')
(root/'RULES.md').write_text('\n'.join(lines),encoding='utf-8')
