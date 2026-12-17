"""Build the cross-provider appendix. Scores are editorial, not model predictions."""
import hashlib
import json
from pathlib import Path

root = Path(__file__).parent
files = ['cross.txt', 'rubric.md', 'web-replies.json', 'astra-cross.json']
hashes = {f: hashlib.sha256((root/f).read_bytes()).hexdigest() for f in files}
lock = root/'cross-hashes.json'
if lock.exists():
    assert hashes == json.loads(lock.read_text()), 'Review changed inputs before updating hashes'
else:
    lock.write_text(json.dumps(hashes, indent=2))

# Each entry is numerical correctness, reasoning, and an explanation of any deduction.
reviews = {
    'deepseek': [
        '11', '10 数值落在容差内，但两个偏导之和为 −16/599²，不为零。',
        '10 端点正确。最后一句方向反了，固定峰位比时，折射率越低，周期比越大。',
        '11', '10 计算与单层结论正确，但题中已给粒径和数量比例，不能说两者均未给出。',
        '11', '11', '11'],
    'qianwen': [
        '01 拟合和求导公式正确，代入结果有误。斜率应为 14.56 nm/°。',
        '00 没有使用比值的偏导和共享项，0.3367 超出容差。',
        '00 初始折射率固定，不能把两端的折射率都设为区间。折射率升高本身也不导致蓝移。',
        '00 5.480% 超差。第二种情况的横向比应为 (583/599)/1.01。',
        '01 加权公式正确，但四阶矩与三阶矩相除应得 245.76 nm。',
        '01 方程和独立单位正确，数值应为 2.951%。', '11', '11'],
    'doubao': [
        '00 拟合系数数量级有误。75° 位于两个端点之间，属于插值。',
        '00 0.283 超差，且相对量的共享项未完全抵消。',
        '01 允许等价比值，但换成相对变化为 −3.4% 和 +0.8%，均超出相对误差容限。推理方向正确。',
        '00 横向等收缩缺少平方根，两种应变都偏小。',
        '01 权重公式正确，体积分数和体积加权直径均算错。',
        '00 以单件百循环为一次试验，指数应为 100，不能乘上循环数。','11','11'],
    'astra': ['11']*8
}
responses = json.loads((root/files[2]).read_bytes())
responses['astra'] = json.loads((root/files[3]).read_bytes())
prompt = (root/files[0]).read_text(encoding='utf8')
rubric = (root/files[1]).read_text(encoding='utf8')
rows = []
for model, answers in responses.items():
    assert [a['id'] for a in answers] == list(range(13,21))
    for a, review in zip(answers, reviews[model], strict=True):
        assert a['answer'].strip() and review[:2] in ('00','01','10','11')
        rows.append([model, a['id'], int(review[0]), int(review[1]), review[3:] or '数值在容差内，推导及结论符合判据。', a['answer']])
assert len(rows)==32
data = json.dumps([rows,prompt,rubric], ensure_ascii=False).replace('<',r'\u003c')
template = (root/'cross.template').read_text(encoding='utf8')
(root/'cross.html').write_text(template.replace('/*DATA*/',data),encoding='utf8',newline='\n')
