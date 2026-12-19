"""检查每道菜：换了厨房以后还有没有说明，正文里有没有提到来源。没有问题时只打印一行 OK。

1. 每个设备选项，规则表里至少有一条；每条规则都对得上某个选项或版本。
2. 同一类里，选项名不能互相包含（规则是按“包含”来找的）。
3. 炉子、油烟机、烤箱的选项和顺序，所有菜都一样（网页靠顺序记住厨房）。
4. 外面那份清单，和按默认设备合成的一样。
5. 用到烤箱选项的菜，要回答“没有烤箱怎么办”，或者有不用烤箱的版本。
6. 备查以外，不提视频、来源和依据，也没有外部链接。
7. 每段“原理”下面只跟一张卡，卡里的“在这道菜里”才有内容。
8. 每个版本至少写 2 处“容易翻车”。
9. 板块的顺序所有菜都一样。
10. 菜谱里不写档位（档位由网页换算），菜谱和原理卡里不写“我们”。
11. 中文和英文结构一样：步骤、表格行、原理卡链接、外部链接的数量都相同；折叠成对；站内链接都指向存在的文件。
12. 原理卡中英文各一份，七行内容齐全，最后有一节只给 AI 的“给 AI”。
"""
import re
import sys
from pathlib import Path

from build import AI_HEAD, LANG, uses_of

ROOT = Path(__file__).resolve().parent.parent
sys.stdout.reconfigure(encoding='utf-8')
LANGS = {
    'zh': dict(dir='recipes', notes='## 注意事项', sep='、', colon='：', versions='两个版本', oven='没有烤箱', back='## 备查',
               source=r'视频|来源|参考(?!，)|作者|[两一二]期|师傅|画面|查证|依据|实验|论文|常识|https?://',
               level=r'\d\s*档', we='我们',
               card=['**一句话**', '- **做法**', '- **机制**', '<summary>例子</summary>', '- **前提条件**', '- **失效条件**', '- **证据状态**', '- **适用于**'],
               fixed={'炉子': ['电陶炉', '电磁炉', '燃气灶'], '油烟': ['无油烟机', '有油烟机'], '烤箱': ['普通上下火', '带热风', '空气炸锅']}),
    'en': dict(dir='recipes/en', notes='## Kitchen notes', sep=', ', colon=': ', versions='Two versions', oven='I have no oven', back='## Reference',
               source=r'(?i)\bvideos?\b|\bsources?\b|\bauthor|compiled|another recipe|verified|evidence|experiment|common sense|https?://',
               level=r'(?i)\b(?:setting|level) \d', we=r'\b(?:[Ww]e|[Oo]ur|us)\b',
               card=['**In short**', '- **What to do**', '- **Why it works**', '<summary>Examples</summary>', '- **Works when**', '- **Fails when**', '- **Evidence**', '- **Used in**'],
               fixed={'Hob': ['Ceramic hob', 'Induction hob', 'Gas hob'], 'Fumes': ['No range hood', 'Range hood'],
                      'Oven': ['Top and bottom heat', 'Fan oven', 'Air fryer']}),
}


def rows(table):
    return [[c.strip() for c in line.strip().strip('|').split('|')] for line in table.strip().split('\n')][2:]


def links(path, text, say):
    if text.count('<details>') != text.count('</details>'):
        say('<details> 没有成对')
    for url in re.findall(r'\]\(([^)\s]+)\)', re.sub(r'```.*?```', '', text, flags=re.S)):
        if not url.startswith(('http', '#')) and not (path.parent / url).exists():
            say(f'链接指向不存在的文件：{url}')


bad, count, shape = [], 0, {}
for lang, cfg in LANGS.items():
    order = None
    for path in sorted((ROOT / cfg['dir']).glob('*.md')):
        text = path.read_text(encoding='utf-8')
        say = lambda msg: bad.append(f'{path.relative_to(ROOT)}: {msg}')
        notes = text.split(cfg['notes'], 1)[1]
        option_table, rule_table = re.findall(r'(?:^\|.*\n)+', notes, re.M)[:2]
        options = [(r[0], r[1].split(cfg['sep'])) for r in rows(option_table)]
        rules = rows(rule_table)
        found = re.search(rf"## {cfg['versions']}\n+((?:\|.*\n)+)", text)
        versions = [r[0] for r in rows(found[1])] if found else []
        keys = [k for r in rules for k in r[1].split(' + ')]
        names = [o for _, os in options for o in os] + versions
        count += 1
        for kind, os in options:
            for o in os:
                if not any(k in o for k in keys):
                    say(f'{kind} 的“{o}”没有规则')
                if any(o != p and o in p for p in os):
                    say(f'选项“{o}”包含在别的选项里')
            for head, want in cfg['fixed'].items():
                if kind.startswith(head) and os != want:
                    say(f'{kind} 的选项或顺序和别的菜不一样：{os}')
        for k in keys:
            if not any(k in n for n in names):
                say(f'规则里的“{k}”对不上任何选项')
        picks = re.search(r'\*\*(.+?)\*\*', notes)[1].split(' · ')
        want = [f"**{r[0]}**{cfg['colon']}{r[2]}" for r in rules if all(any(k in p for p in picks) for k in r[1].split(' + '))]
        if want != re.findall(r'^\d+\. (.*)', notes.split('<details>')[0], re.M):
            say('外面的清单和规则表对不上')
        if any(k.startswith(('烤箱', 'Oven')) for k, _ in options) and cfg['oven'] not in text and not versions:
            say('用烤箱，但是没有写没有烤箱怎么办')
        if not uses_of(text, lang):
            say('有一步的“原理”和卡不是一段配一张')
        steps = re.findall(r'(?m)^<summary><b>\d+\. (.+?)</b>|^(\*\*' + LANG[lang]['risk'] + r'\*\*)', text)
        where = [steps[i - 1][0] for i, s in enumerate(steps) if s[1]]
        for v in versions or ['']:
            if sum(not any(LANG[lang]['mark'] % o in w for o in versions if o != v) for w in where) < 2:
                say(f'{v}“容易翻车”少于 2 处')
        heads = [h for h in re.findall(r'(?m)^## (.+)', text) if h != cfg['versions']]
        order = order or heads
        if heads != order:
            say(f'板块顺序和别的菜不一样：{heads}')
        if text.split('\n\n', 2)[1].startswith('>'):
            say('菜名下面没有介绍')
        links(path, text, say)
        shape[lang, path.name] = (text.count('<summary>'), text.count('\n| '), text.count('principles/'), len(set(re.findall(r'https?://[^)\s]+', text))))
        if re.search(cfg['level'], text):
            say(f"写了档位“{re.search(cfg['level'], text)[0]}”，只能写火力词")
        if re.search(cfg['we'], re.sub(r'\]\([^)]*\)', '', text)):
            say('写了“我们”')
        body = text.split(cfg['back'], 1)[0]
        for i, line in enumerate(body.split('\n'), 1):
            hit = re.search(cfg['source'], line)
            if hit:
                say(f'第 {i} 行，正文里提到了“{hit[0]}”')
    cards = sorted((ROOT / cfg['dir'].replace('recipes', 'principles')).glob('*.md'))
    shape[lang, 'cards'] = [c.name for c in cards]
    for path in cards:
        text = path.read_text(encoding='utf-8')
        say = lambda msg: bad.append(f'{path.relative_to(ROOT)}: {msg}')
        links(path, text, say)
        lost = [k for k in cfg['card'] if k not in text]
        if f'\n{AI_HEAD[lang]}\n' not in text:
            lost.append(AI_HEAD[lang])
        if lost:
            say(f'卡缺少：{lost}')
        if re.search(cfg['we'], re.sub(r'\]\([^)]*\)', '', text)):
            say('写了“我们”')
for (lang, name), v in shape.items():
    if lang == 'zh' and v != shape.get(('en', name)):
        bad.append(f'{name}: 中文和英文对不上（步骤、表格行、卡的链接、外部链接；或卡的文件）：{v} / {shape.get(("en", name))}')
print('\n'.join(bad) or f'OK，{count} 份菜谱')
sys.exit(bool(bad))
