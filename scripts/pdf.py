"""把菜谱做成手机尺寸的 PDF，方便直接发文件：每道菜一份，加一本合集。需要 Chrome 或 Edge。
Make phone-sized PDFs for sharing as files: one per dish plus the whole book. Needs Chrome or Edge.

用法 / Usage:  python scripts/pdf.py        (输出 / output: pages/pdf/zh, pages/pdf/en)
"""
import glob
import json
import os
import re
import shutil
import subprocess
import tempfile

from build import human, LANG, ROOT, convert, link_back, read, split_ref, uses_of, with_risks, with_uses

WORDS = {
    'zh': {'book': '全部菜谱', 'toc': '目录', 'slogan': '先懂原理，再动手做饭', 'gear': '按你家的炉子和锅，看对应的几行。',
           'tail': '这道菜用到的原理', 'alltail': '全部原理'},
    'en': {'book': 'All recipes', 'toc': 'Contents', 'slogan': 'Feel comes later. Understanding comes first.',
           'gear': 'Read the rows that match your hob and pan.', 'tail': 'The principles behind this dish', 'alltail': 'All principles'},
}

CSS = '''
@page{size:100mm 178mm;margin:8mm 7mm 9mm}
body{font:15px/1.65 "Microsoft YaHei",system-ui,sans-serif;margin:0;color:#222;-webkit-print-color-adjust:exact}
.brand{color:#a33c12;font-size:12px;margin:0}
h1{font-size:23px;line-height:1.35;margin:6px 0 10px}h2{font-size:18px;margin:26px 0 8px;break-after:avoid}
h3{font-size:16px;margin:16px 0 6px;break-after:avoid}
p,ul,ol{margin:6px 0}ul,ol{padding-left:20px}li{margin:4px 0}a{color:#a33c12;overflow-wrap:anywhere;text-decoration:none}
blockquote{margin:10px 0;padding:2px 12px;background:#faf6f2;border-left:3px solid #a33c12;font-size:14px}
.box{border:1px solid #ddd;border-radius:8px;margin:8px 0;padding:6px 11px;-webkit-box-decoration-break:clone}
.box .box{background:#faf6f2;border-color:#eadfd5;font-size:14px}
.sum i{font-style:normal;font-size:11px;white-space:nowrap;padding:1px 6px;border-radius:8px;background:#fff0c2;color:#7a5200}.risk{padding:6px 10px;background:#fff6d9;border-left:3px solid #d99a00}
.sum{margin:2px 0 6px;break-after:avoid}.box .box .sum{color:#a33c12}
.card{break-before:auto;border-top:2px solid #a33c12;margin-top:22px;padding-top:6px;font-size:14px}
.card h3{margin-top:4px}.card .box{border:0;padding:0;background:none}.card .box .sum{color:#a33c12;font-weight:bold}
.card .src{font-size:12px;color:#555}
table{border-collapse:collapse;width:100%;font-size:13.5px}tr{break-inside:avoid}
td,th{border-top:1px solid #ddd;padding:5px 6px 5px 0;text-align:left;vertical-align:top;overflow-wrap:break-word}
:lang(zh) td:first-child{min-width:4.1em}
.new{break-before:page}.toc h2{margin:12px 0 6px}.toc a{display:block;font-size:13.5px;line-height:1.45;padding:5px 0;border-top:1px solid #eee}
p:has(+table),p:has(+ul){break-after:avoid}.box .box{break-inside:avoid}.card .box{break-inside:auto}
'''


def static(md, lang):
    """网页里要点开的内容，这里全部摊开；设备选择换成完整的对照表。"""
    cfg = LANG[lang]
    head = f'## {cfg["notes"]}\n'
    if head in md:
        before, rest = md.split(head)
        panel, after = rest[rest.index('<details>'):].split('</details>', 1)
        rules = re.findall(r'(?:^\|.*\n)+', panel, re.M)[1]
        md = f'{before}{head}\n{WORDS[lang]["gear"]}\n\n{rules}\n{after}'
    html = convert(with_risks(md, lang), lang)
    html = re.sub(r'<table>\s*(<tr><th>.*?</tr>)', r'<table><thead>\1</thead>', html)  # 跨页时重复表头
    html = re.sub(r'<details>', '<div class="box">', html).replace('</details>', '</div>')
    return re.sub(r'<summary>(.*?)</summary>', r'<p class="sum">\1</p>', html)


def card(slug, lang, uses=None):
    title, rest = read(os.path.join(ROOT, 'principles', LANG[lang]['dir'], slug + '.md')).split('\n', 1)
    rest = human(rest, lang)
    html = static(with_uses(rest, uses, lang), lang)
    last = html.rfind('<div class="box">')  # 最后一块是依据
    html = html[:last] + '<div class="box src">' + html[last + len('<div class="box">'):]
    return f'<div class="card" id="{lang}-p-{slug}"><h3>{title[2:]}</h3>{html}</div>'


def page(body, title, lang):
    ids = set(re.findall(r'id="([^"]+)"', body))
    body = re.sub(r'<a href="#([^"]+)">(.*?)</a>', lambda m: m[0] if m[1] in ids else m[2], body)  # 文件里没有的，只留文字
    return f'<!DOCTYPE html><html lang="{lang}"><head><meta charset="utf-8"><title>{title}</title><style>{CSS}</style></head><body>{body}</body></html>'


def main():
    link_back()
    browser = next((p for p in [
        shutil.which('google-chrome'), shutil.which('chromium'),
        '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
        r'C:\Program Files\Google\Chrome\Application\chrome.exe',
        r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'] if p and os.path.exists(p)), None)
    if not browser:
        raise SystemExit('没有找到 Chrome 或 Edge / Chrome or Edge not found')
    order = list(json.loads(read(os.path.join(ROOT, 'recipes', 'catalog.json')))['dishes'])
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        def save(html, path):
            src = os.path.join(tmp, 'page.html')
            with open(src, 'w', encoding='utf8') as f:
                f.write(html)
            if os.path.exists(path):
                os.remove(path)
            subprocess.run([browser, '--headless', '--disable-gpu', '--no-first-run', '--no-pdf-header-footer', '--generate-pdf-document-outline',
                            f'--user-data-dir={os.path.join(tmp, "profile")}', f'--print-to-pdf={path}', 'file:///' + src.replace('\\', '/').lstrip('/')],
                           check=True, capture_output=True, timeout=120)
            if not os.path.exists(path):
                raise SystemExit(f'没有生成 / not created: {path}')
            print('OK', path)

        for lang, w in WORDS.items():
            out = os.path.join(ROOT, 'pages', 'pdf', lang)
            os.makedirs(out, exist_ok=True)
            brand = f'<p class="brand">Don\'t Cook Blind · {w["slogan"]}</p>'
            toc, dishes = [], []
            for slug in order:
                md = read(os.path.join(ROOT, 'recipes', LANG[lang]['dir'], slug + '.md'))
                title = md.split('\n', 1)[0][2:]
                name = re.split(r'（| \(|, ', title)[0]
                html = static(md, lang)
                used = dict.fromkeys(re.findall(r'principles/(?:en/)?([\w-]+)\.md', md))
                uses = uses_of(md, lang)
                before, after = split_ref(html, lang, '<h2>')
                save(page(f'{brand}<div id="{lang}-r-{slug}">{before}<h2 class="new">{w["tail"]}</h2>' + ''.join(card(c, lang, uses.get(c)) for c in used) + f'{after}</div>', name, lang),
                     os.path.join(out, name + '.pdf'))
                toc.append(f'<a href="#{lang}-r-{slug}">{title}</a>')
                dishes.append(f'<div class="new" id="{lang}-r-{slug}">{html}</div>')
            cards = [os.path.basename(p)[:-3] for p in sorted(glob.glob(os.path.join(ROOT, 'principles', LANG[lang]['dir'], '*.md')))]
            save(page(f'{brand}<h1>Don\'t Cook Blind</h1><div class="toc"><h2>{w["toc"]}</h2>{"".join(toc)}<a href="#{lang}-cards">{w["alltail"]}</a></div>'
                      f'{"".join(dishes)}<h2 class="new" id="{lang}-cards">{w["alltail"]}</h2>' + ''.join(card(c, lang) for c in cards),
                      f'Don\'t Cook Blind {w["book"]}', lang), os.path.join(out, f'{w["book"]}.pdf'))


if __name__ == '__main__':
    main()
