"""把菜谱做成不含脚本的 HTML 文件：在 iPhone 的“文件”或聊天软件的预览里，直接点开就能看，折叠也能用。
Make script-free HTML files that open in previews such as the iPhone Files app, with working folds.

用法 / Usage:  python scripts/offline.py        (输出 / output: pages/html/zh, pages/html/en)
"""
import glob
import json
import os
import re

from build import human, CSS, LANG, ROOT, convert, link_back, read, split_ref, uses_of, with_risks, with_uses
from pdf import WORDS

EXTRA = '''
.brand{color:#a33c12;font-size:14px;margin:14px 0 0}
.dishbox>summary{font-size:18px}.dishbox h1{display:none}:target{border-color:#a33c12}
'''


def body_of(md, lang):
    """设备选择要靠脚本，这里换成完整的对照表；其余折叠照旧。"""
    cfg = LANG[lang]
    head = f'## {cfg["notes"]}\n'
    if head in md:
        before, rest = md.split(head)
        panel, after = rest[rest.index('<details>'):].split('</details>', 1)
        rules = re.findall(r'(?:^\|.*\n)+', panel, re.M)[1]
        md = f'{before}{head}\n{WORDS[lang]["gear"]}\n\n{rules}\n{after}'
    return convert(with_risks(md, lang), lang)


def card(slug, lang, uses=None):
    title, rest = read(os.path.join(ROOT, 'principles', LANG[lang]['dir'], slug + '.md')).split('\n', 1)
    rest = human(rest, lang)
    return f'<details class="card" id="{lang}-p-{slug}"><summary><b>{title[2:]}</b></summary>{convert(with_uses(rest, uses, lang), lang)}</details>'


def save(body, title, lang, path):
    ids = set(re.findall(r'id="([^"]+)"', body))
    body = re.sub(r'<a href="#([^"]+)">(.*?)</a>', lambda m: m[0] if m[1] in ids else m[2], body)  # 文件里没有的，只留文字
    with open(path, 'w', encoding='utf8', newline='\n') as f:
        f.write(f'<!DOCTYPE html>\n<html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
                f'<title>{title}</title><style>{CSS}{EXTRA}</style></head><body>{body}</body></html>')
    print('OK', path)


def main():
    link_back()
    order = list(json.loads(read(os.path.join(ROOT, 'recipes', 'catalog.json')))['dishes'])
    for lang, w in WORDS.items():
        out = os.path.join(ROOT, 'pages', 'html', lang)
        os.makedirs(out, exist_ok=True)
        brand = f'<p class="brand">Don\'t Cook Blind · {w["slogan"]}</p>'
        dishes = []
        for slug in order:
            md = read(os.path.join(ROOT, 'recipes', LANG[lang]['dir'], slug + '.md'))
            title = md.split('\n', 1)[0][2:]
            name = re.split(r'（| \(|, ', title)[0]
            html = body_of(md, lang)
            used = dict.fromkeys(re.findall(r'principles/(?:en/)?([\w-]+)\.md', md))
            uses = uses_of(md, lang)
            before, after = split_ref(html, lang, '<h2>')
            save(f'{brand}{before}<h2>{w["tail"]}</h2>' + ''.join(card(c, lang, uses.get(c)) for c in used) + after, name, lang, os.path.join(out, name + '.html'))
            dishes.append(f'<details class="dishbox" id="{lang}-r-{slug}"><summary><b>{title}</b></summary>{html}</details>')
        cards = [os.path.basename(p)[:-3] for p in sorted(glob.glob(os.path.join(ROOT, 'principles', LANG[lang]['dir'], '*.md')))]
        save(f'{brand}<h1>Don\'t Cook Blind</h1>{"".join(dishes)}<h2 id="{lang}-cards">{w["alltail"]}</h2>' + ''.join(card(c, lang) for c in cards),
             f'Don\'t Cook Blind {w["book"]}', lang, os.path.join(out, f'{w["book"]}.html'))


if __name__ == '__main__':
    main()
