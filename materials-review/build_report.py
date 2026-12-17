"""Rebuild the static review from frozen responses and editorial annotations."""
import json
import hashlib
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MODELS = ['gpt-6.1-terra', 'gpt-6.2-sol', 'gpt-6.3-astra']
KEY = [
    ('观察角与峰移', 'A · 图 2', '65° → 90°，356 → 658 nm，红移 302 nm。'),
    ('橙色样品拉伸', 'B · 图 3h', '599 → 583 nm，蓝移 16 nm。'),
    ('循环与寿命外推', 'B · 图 3l', '10% 应变，100 次，630 和 619 nm。不能保证一万次。'),
    ('微米换算', 'A · 摘要', '0.4–3.42 μm 乘以 1000 得 400–3420 nm。'),
    ('百分点与降幅', 'A · 摘要', '6.64% − 2.74% = 3.90 个百分点。3.90 ÷ 6.64 ≈ 58.7%。'),
    ('对照组归属', 'B · 图 3m', '4.55 MPa 属于不含胶体晶体的对照膜。结构色膜更高。'),
    ('未知角度', 'A · 图 2', '给定转述只有两端点，不能确定 75° 实测值。'),
    ('应力增幅', 'B · 图 3m', '缺含晶体膜的应力数值，只能判断方向。'),
    ('舍入区间', 'A · 摘要', '以百分点计，原值 x ∈ [6.635, 6.645)，新值 y ∈ [2.735, 2.745)。1 − y/x 的下、上确界约 58.628%、58.841%，均不可取。'),
    ('变异系数与标准差', 'A · 摘要', '标准差之比为 2.5 × 2.74 / 6.64，约上升 3.16%。均值倍数仅为假设。'),
    ('两种插值', 'A · 图 2', '权重 0.4，线性加权波长得 476.8 nm，加权倒数再取倒数得 436.1 nm。都不能当作实测。'),
    ('频率与灵敏度', 'B · 图 3h、l', '波长变化为短波长 / 长波长 − 1，频率变化为长波长 / 短波长 − 1。两组分别为 −2.67%、+2.74% 和 −1.75%、+1.78%。缺橙色组应变。'),
]
# Codex review after reading all replies. A missing derivation does not change factual agreement.
GAPS = {('gpt-6.1-terra', 12): '四个百分数和结论正确。没有写出频率与波长的倒数关系或等价计算式。'}


def build():
    prompts = [(ROOT / file).read_text(encoding='utf8') for file in ('prompt.txt', 'challenge.txt')]
    questions = {int(i): q for i, q in re.findall(r'^(\d+)\. (.+)$', '\n'.join(prompts), re.M)}
    assert sorted(questions) == list(range(1, 13))
    report = []
    hashes = {}
    for model in MODELS:
        for prefix, ids in [('', range(1, 9)), ('hard-', range(9, 13))]:
            path = ROOT / 'raw' / (prefix + model + '.json')
            raw = path.read_bytes()
            hashes[path.name] = hashlib.sha256(raw).hexdigest()
            replies = json.loads(raw)
            assert [r['id'] for r in replies] == list(ids)
            for r in replies:
                i = r['id']
                assert r['answer'].strip()
                title, ref, expected = KEY[i-1]
                report.append(dict(model=model, id=i, title=title, ref=ref, question=questions[i],
                                   expected=expected, answer=r['answer'], fact='吻合',
                                   derivation='不适用' if i <= 8 else '有缺项' if (model,i) in GAPS else '完整',
                                   comment=GAPS.get((model,i), '')))
    digest = json.dumps(hashes, indent=2)
    frozen = ROOT / 'hashes.json'
    if frozen.exists() and json.loads(frozen.read_text()) != hashes:
        raise ValueError('原始回答已变化，需重新评审')
    frozen.write_text(digest, encoding='utf8')
    payload = json.dumps([report, prompts], ensure_ascii=False).replace('<', r'\u003c')
    html = (ROOT / 'report.template').read_text(encoding='utf8').replace('/*PAYLOAD*/', payload)
    (ROOT / 'comparison.html').write_text(html, encoding='utf8')


if __name__ == '__main__':
    build()
