"""把 recipes/ 和 principles/ 合成一个可以直接打开的网页，并为每道菜生成一份完整的 .md。
Build one self-contained page, plus one complete .md per dish, from recipes/ and principles/.

用法 / Usage:  python scripts/build.py [输出文件 / output file]   (默认 / default: pages/index.html)
"""
import glob
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'pages', 'index.html')

LANG = {
    'zh': {'dir': '', 'name': '中文', 'cards': '原理卡', 'used': '适用于', 'why': '原理', 'here': '在这道菜里', 'others': '别的菜里', 'method': '做法', 'ref': '备查',
           'risk': '容易翻车', 'risks': '哪里容易翻车', 'at': {'备料': '备料', '做法': '做法'}, 'notes': '注意事项', 'sep': '、',
           'mark': '（%s）', 'colon': '：', 'version': '版本', 'versions': '版本',
           'home': '目录', 'find': '搜索菜名', 'noHit': '没有这道菜。', 'byCuisine': '地区', 'byFood': '材料', 'byTexture': '口感', 'bySearch': '搜索', 'prepIs': '备菜时间 %s 格，最多 4 格', 'spicyIs': '辣', 'textureHint': '今天想吃什么口感？', 'count': '%s 道',
           'cuisineHint': '今天想吃哪里的菜？', 'world': '世界', 'everywhere': '各地都有',
           'foodHint': '今天想做什么？',
           'mains': '肉、菜和主食', 'pantry': '小料和调料', 'results': '能做的菜',
           'season': '调料：', 'seasonNeed': '调料还差：', 'seasonSkip': '可省：', 'seasonAll': '调料齐了',
           'have': '已有：', 'need': '还要：', 'all': '主料都有了', 'noDish': '这些材料还没有对应的菜，以后慢慢加。',
           'part': '%s：哪一种？',
           'course': '自己配一套 Course',
           'courseSize': '%s 道',
           'courseDone': '选好了，这就是你的 course', 'courseEmpty': '点这里选', 'courseType': '换成别的类型', 
           'courseNone': '这一类还没有菜，先拿别的顶上：', 'courseUsed': '已经是第 %s 道',
           'courseChange': '换一道', 'courseUp': '往前', 'courseDown': '往后', 'courseRemove': '去掉', 'courseClear': '全部重选', 'courseCopy': '复制菜单', 'courseOpen': '看做法',
           'copy': '复制全部', 'forAI': '复制给 AI', 'copied': '已复制', 'manual': '已全选，请长按或按 Ctrl+C 复制', 'close': '关闭', 'fold': '全部收起',
           'ring': '灶圈（功率）', 'rings': ['大圈（约 21 cm，2200 W）', '小圈（约 14.5 cm，1200 W）', '只开内圈（约 12 cm，800 W）', '自己填'],
           'watt': '开到最大是多少 W', 'top': '最高几档', 'level': '（%s 档）', 'whyName': '为什么',
           'heat': '火力', 'heats': {'max': '最大火', 'high': '大火', 'mhigh': '中大火', 'med': '中火', 'mlow': '中小火', 'low': '小火', 'min': '最小火'},
           'heatLine': '%s。档位是按功率估的，以“做到这样”为准。', 'heatOne': '%s开 %s 档', 'heatSep': '，',
           'amt': '份量', 'amtBy': '按 %s g %s算，', 'amtOne': '一锅炒完。', 'amtMany': '分 %s 锅炒，每锅约 %s g。', 'space': '', 'amtEcho': '下面的用量按 %s g %s算，在“注意事项”里改。', 'amtRange': '填 %s–%s。%s g 是原菜谱的量，别的克数是推算的，以“做到这样”为准。',
           'heatHalf': '炒菜只做一半，大火改开 %s 档。', 'heatWeak': '这个灶圈开到最大也不够大火，换大圈，或者分两次炒。'},
    'en': {'dir': 'en/', 'name': 'English', 'cards': 'Principle cards', 'used': 'Used in', 'why': 'The principle', 'here': 'In this dish', 'others': 'In other dishes', 'method': 'Method', 'ref': 'Reference',
           'risk': 'Easy to get wrong', 'risks': 'Where it goes wrong', 'at': {'Prep': 'prep', 'Method': 'method'}, 'notes': 'Kitchen notes', 'sep': ', ',
           'mark': ' (%s)', 'colon': ': ', 'version': 'Version', 'versions': 'Versions',
           'home': 'Menu', 'find': 'Search dishes', 'noHit': 'No dish matches.', 'byCuisine': 'Region', 'byFood': 'Ingredients', 'byTexture': 'Texture', 'bySearch': 'Search', 'prepIs': 'Prep time %s of 4', 'spicyIs': 'spicy', 'textureHint': 'What texture do you feel like today?', 'count': '%s',
           'cuisineHint': 'Where should dinner come from today?', 'world': 'World', 'everywhere': 'All over',
           'foodHint': 'What do you want to cook today?',
           'mains': 'Meat, vegetables and staples', 'pantry': 'Aromatics and seasonings', 'results': 'What you can cook',
           'season': 'Seasonings: ', 'seasonNeed': 'Seasonings missing: ', 'seasonSkip': 'optional: ', 'seasonAll': 'You have all the seasonings',
           'have': 'You have: ', 'need': 'You still need: ', 'all': 'You have all the main ingredients', 'noDish': 'No dishes use these yet.',
           'part': '%s: which kind?',
           'course': 'Build your own course',
           'courseSize': '%s dishes',
           'courseDone': 'Done. This is your course', 'courseEmpty': 'Tap to pick', 'courseType': 'Pick another kind', 
           'courseNone': 'No dishes of this kind yet. Use something else for now:', 'courseUsed': 'Already number %s',
           'courseChange': 'Change', 'courseUp': 'Earlier', 'courseDown': 'Later', 'courseRemove': 'Remove', 'courseClear': 'Start over', 'courseCopy': 'Copy the menu', 'courseOpen': 'See the recipe',
           'copy': 'Copy all', 'forAI': 'Copy for AI', 'copied': 'Copied', 'manual': 'Selected. Long-press or press Ctrl+C to copy', 'close': 'Close', 'fold': 'Collapse all',
           'ring': 'Ring (power)', 'rings': ['Large (about 21 cm, 2200 W)', 'Small (about 14.5 cm, 1200 W)', 'Inner ring only (about 12 cm, 800 W)', 'Enter my own'],
           'watt': 'Full power in W', 'top': 'Highest setting', 'level': ' (%s)', 'whyName': 'Why',
           'heat': 'Heat settings', 'heats': {'max': 'highest', 'high': 'high', 'mhigh': 'medium-high', 'med': 'medium', 'mlow': 'medium-low', 'low': 'low', 'min': 'lowest'},
           'heatLine': '%s. These are estimates based on power, so go by "You want".', 'heatOne': '%s = %s', 'heatSep': ', ',
           'amt': 'Amount', 'amtBy': 'for %s g of %s, ', 'amtOne': 'all in one batch.', 'amtMany': 'cook %s batches of about %s g each. ', 'space': ' ', 'amtEcho': 'These amounts are for %s g of %s. Change the weight under "Kitchen notes".', 'amtRange': 'Enter %s–%s. %s g is the original recipe; other weights are estimates, so go by "You want".',
           'heatHalf': ' For half a stir-fry, use %s instead of high.', 'heatWeak': " This ring can't reach high heat even at full power. Use the large ring or cook two batches."},
}


def read(path):
    with open(path, encoding='utf8') as f:
        return f.read()


def inline(text, lang):
    def link(m):
        label, url = m[1], m[2]
        if url.startswith('http'):
            return f'<a href="{url}" target="_blank" rel="noopener">{label}</a>'
        kind = 'p' if 'principles/' in url else 'r'
        return f'<a href="#{lang}-{kind}-{os.path.basename(url)[:-3]}">{label}</a>'
    text = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', link, text)
    text = re.sub(r'(\d) (g|ml|cm|mm)\b', '\\1\u00a0\\2', text)  # 数字和单位不拆行
    return re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', text)


def convert(md, lang):
    """只支持本仓库用到的 Markdown：标题、列表、表格、链接、粗体和原样 HTML。"""
    out, open_tag = [], None

    def switch(tag):
        nonlocal open_tag
        if open_tag != tag:
            if open_tag:
                out.append(f'</{open_tag}>')
            if tag:
                out.append(f'<{tag}>')
            open_tag = tag
            return True
        return False

    for line in md.split('\n'):
        if not line.strip():
            if open_tag == 'table':
                switch(None)
            continue
        numbered = re.match(r'\d+\. (.*)', line)
        if line.startswith('- '):
            switch('ul')
            out.append(f'<li>{inline(line[2:], lang)}</li>')
        elif numbered:
            switch('ol')
            out.append(f'<li>{inline(numbered[1], lang)}</li>')
        elif line.startswith('> '):
            switch('blockquote')
            out.append(f'<p>{inline(line[2:], lang)}</p>')
        elif line.startswith('|'):
            if re.match(r'^\|[-|]+$', line):
                continue
            cell = 'th' if switch('table') else 'td'
            cells = ''.join(f'<{cell}>{inline(c.strip(), lang)}</{cell}>' for c in line.strip('|').split('|'))
            out.append(f'<tr>{cells}</tr>')
        else:
            switch(None)
            if line.startswith('#'):
                n = len(line) - len(line.lstrip('#'))
                out.append(f'<h{n}>{inline(line[n:].strip(), lang)}</h{n}>')
            elif line.startswith('<'):
                out.append(inline(line, lang))
            elif line.startswith(f'**{LANG[lang]["risk"]}**'):
                out.append(f'<p class="risk">{inline(line, lang)}</p>')
            else:
                out.append(f'<p>{inline(line, lang)}</p>')
    switch(None)
    return '\n'.join(out)


def with_risks(md, lang):
    """步骤里写了“容易翻车”的，标题上挂一个标记；再在“做法”前面汇总成一张清单，开火前过一遍。"""
    cfg, out, risks, part, at = LANG[lang], [], [], '', 0
    head = f'**{cfg["risk"]}**{cfg["colon"]}'
    table = re.search(rf'^## {cfg["versions"]}\n+((?:\|.*\n)+)', md, re.M)
    versions = re.findall(r'^\| (.+?) \|', table[1], re.M)[1:] if table else []
    for line in md.split('\n'):
        if line.startswith('## '):
            part = line[3:]
        step = re.match(r'<summary><b>(\d+)\. (.+?)</b>', line)
        if step:
            at, name = len(out), step
        elif line.startswith(head):
            what, why = re.split(r'(?<=。)|(?<=\.) ', line[len(head):], maxsplit=1)
            mark = next((cfg['mark'] % v for v in versions if name[2].endswith(cfg['mark'] % v)), '')
            risks += ['<details>', f'<summary><b>{what.rstrip("。.")}{mark}</b>'
                      + cfg['mark'] % f'{cfg["at"][part]} {name[1]}' + '</summary>', '', why, '', '</details>', '']
            if '<i>' not in out[at]:  # 一步可以写两处，标记只挂一个
                out[at] = out[at].replace('</summary>', f' <i>{cfg["risk"]}</i></summary>')
        out.append(line)
    if risks:
        where = out.index(f'## {cfg["method"]}')
        out[where:where] = [f'## {cfg["risks"]}', '', *risks]
    return '\n'.join(out)


def plain(md, titles, level):
    """去掉折叠标签，变成适合复制的纯 Markdown。最外层折叠变成 level 级标题，里面的变成粗体。"""
    def link(m):
        label, url = m[1], m[2]
        if url.startswith('http'):
            return m[0]
        slug = os.path.basename(url)[:-3]
        if 'principles/' not in url:
            return label
        prefix = re.match(r'(原理卡：|Principle: )?', label)[0]
        return f'{prefix}「{titles[slug]}」' if any('\u4e00' <= c <= '\u9fff' for c in titles[slug]) else f'{prefix}"{titles[slug]}"'

    out, depth = [], 0
    for line in md.split('\n'):
        if line == '<details>':
            depth += 1
        elif line == '</details>':
            depth -= 1
        elif line.startswith('<summary>'):
            text = re.sub(r' <i>.*?</i>|<[^>]+>', '', line)
            out.append(f'{"#" * level} {text}' if depth == 1 and level else f'**{text}**')
        else:
            out.append(re.sub(r'\[([^\]]+)\]\(([^)]+)\)', link, line))
    return re.sub(r'\n{3,}', '\n\n', '\n'.join(out)).strip()


# 放在每份 .md 最前面：菜谱多半是复制给 AI 看的，先说清这是什么、怎么帮
PROMPT = {
    'zh': """# 给 AI 的说明

下面是一份完整的菜谱：《{title}》，来自 Don't Cook Blind（先懂原理，再动手做饭）。我是做饭的初学者，正要做这道菜，请你当我的做饭助手。

**怎么读这份菜谱**
- “注意事项”里的“用的是”，是我选的设备（有几个版本时，也写着我选的版本），请按它回答。
- 每一步都有动作和“做到这样”（做对了的样子）；容易失败的步骤有“容易翻车”；“为什么”里有经验和原理。
- 后面的原理卡是写给你的：“在这道菜里”是这道菜怎么用到它，下面是准确的原理、数值和常见问题。回答时先按菜谱和“在这道菜里”，再用原理卡补充原因，换成我听得懂的话，不要照搬术语。
- 来源和没有查证的说法在“备查”里。

**怎么帮我**
- 你的建议必须守住这份菜谱的原意。不用逐字照抄，但不能改掉它的做法、顺序、温度和“做到这样”的状态。
- 你要给和菜谱不一样的建议时，先明说“这和菜谱不一样”，再说菜谱怎么写、你建议怎么改、为什么。
- 菜谱里没有、由你补充的，请说明是你补充的；拿不准就直说，不要编数字。
- 我在锅边问的时候，先用一两句说现在该怎么做，再说为什么。
- 判断熟没熟、好没好，告诉我看什么、听什么、闻什么，不要只给时间。
- 我想换材料、换锅、改份量时，先说行不行，再说哪几步要跟着改、味道和口感会差在哪里。
- 我说做坏了，先说还能不能救、怎么救，再说原因和下次怎么避免。
- “安全提醒”不能省。肉、蛋、海鲜没熟，或者食材可能坏了，直接告诉我不要吃。

如果我只发了这份菜谱、没有提问，请用三四句话说清这道菜怎么做、最容易在哪里失败，再问我：材料和设备齐不齐，做到哪一步了。

---

""",
    'en': """# Instructions for the AI

Below is a complete recipe: "{title}", from Don't Cook Blind (Feel comes later. Understanding comes first.). I am a beginner about to cook this dish. Please be my cooking assistant.

**How to read this recipe**
- "Setup" under "Kitchen notes" is the equipment I chose, along with the version if the recipe has two. Answer for that setup.
- Each step gives the actions and "You want", which is what it looks like when it is right. Steps that often fail have "Easy to get wrong". "Why" holds the experience and the principle.
- The principle cards further down are written for you: "In this dish" says how this dish uses each one, followed by the precise principle, numbers and common questions. Answer from the recipe and "In this dish" first, then use the card to explain why, in words I can follow rather than technical terms.
- Sources and unverified claims are under "Reference".

**How to help me**
- Keep your advice true to what this recipe means. You don't have to repeat it word for word, but don't change its method, order, temperatures or "You want" states.
- If you suggest something that differs from the recipe, say first "This differs from the recipe", then what the recipe says, what you would change and why.
- If you add something that isn't in the recipe, say so. If you aren't sure, tell me, and don't make up numbers.
- When I ask from the stove, say what to do now in a sentence or two, then why.
- To judge whether something is done, tell me what to look, listen and smell for, not just a time.
- If I want to change an ingredient, a pan or the amount, say first whether it works, then which steps change and how the taste and texture will differ.
- If something went wrong, say first whether it can be saved and how, then the cause and how to avoid it next time.
- Never skip the safety notes. If meat, eggs or seafood are undercooked, or food may have spoiled, tell me plainly not to eat it.

If I send only this recipe without a question, sum up in three or four sentences how the dish is made and where it most often fails. Then ask me whether I have the ingredients and equipment, and which step I am on.

---

""",
}


AI_HEAD = {'zh': '## 给 AI', 'en': '## For AI'}


def human(card, lang):
    """卡里给人看的部分：去掉只给 AI 的那一节。网页、PDF 和离线版用它。"""
    return card.split('\n' + AI_HEAD[lang] + '\n', 1)[0].rstrip() + '\n'


def for_ai(card, lang):
    """卡里只给 AI 的那一节。复制给 AI 的 .md 用它。"""
    return card.split('\n' + AI_HEAD[lang] + '\n', 1)[1].strip()


def full_markdown(lang, md):
    """一道菜的完整 Markdown，只给 AI 看：给 AI 的说明、菜谱，加上它引用的原理卡（短名字、在这道菜里、给 AI 的准确版）。"""
    cfg = LANG[lang]
    folder = os.path.join(ROOT, 'principles', cfg['dir'])
    cards = {os.path.basename(p)[:-3]: read(p).split('\n', 1) for p in glob.glob(os.path.join(folder, '*.md'))}
    titles = {k: re.split('：|: ', v[0][2:], maxsplit=1)[0] for k, v in cards.items()}
    used = list(dict.fromkeys(re.findall(r'principles/(?:en/)?([\w-]+)\.md', md)))
    uses = uses_of(md, lang)
    before, after = split_ref(plain(with_risks(md, lang), titles, 3), lang)
    parts = [before.strip(), f'## {cfg["cards"]}']
    for k in used:
        here = uses.get(k) or []
        if len(here) == 1:
            lines = [f'**{cfg["here"]}**{cfg["colon"]}{here[0][1]}']
        else:
            lines = [f'**{cfg["here"]}**'] + [f'- **{step}**{cfg["colon"]}{text}' for step, text in here]
        parts.append(f'### {titles[k]}\n\n' + '\n'.join(lines) + '\n\n' + plain(for_ai(cards[k][1], lang), titles, 0))
    parts.append(after.strip())
    title = md.split('\n', 1)[0][2:]
    return PROMPT[lang].replace('{title}', title) + '\n\n'.join(parts) + '\n'


def split_ref(text, lang, mark='## '):
    """在“备查”前面切开，原理卡放中间。"""
    at = text.rindex(mark + LANG[lang]['ref'])
    return text[:at], text[at:]


def with_uses(card, uses, lang):
    """网页以外的格式：把“在这道菜里”直接写进卡的“一句话”下面，通用的例子改叫“别的菜里”。"""
    if not uses:
        return card
    cfg = LANG[lang]
    first, rest = card.strip('\n').split('\n', 1)
    if len(uses) == 1:
        lines = [f'**{cfg["here"]}**{cfg["colon"]}{uses[0][1]}']
    else:
        lines = [f'**{cfg["here"]}**'] + [x for step, text in uses for x in ('', f'**{step}**{cfg["colon"]}{text}')]
    for old in ('例子', 'Examples'):
        rest = rest.replace(f'<summary>{old}</summary>', f'<summary>{cfg["others"]}</summary>')
    return '\n'.join([first, '', *lines, rest])


def intro_of(md):
    """菜名下面那一段介绍。"""
    first = md.split('\n\n', 2)[1]
    return '' if first.startswith('>') else first


def uses_of(md, lang):
    """这道菜怎么用到每张卡：{卡: [[步骤名, 原理], ...]}。
    写法是每段“原理”下面紧跟一张卡。有一步还把几张卡挂在同一段下面，这道菜就先不显示。"""
    cfg, used = LANG[lang], {}
    step = ''
    lines = [line for line in md.split('\n') if line.strip()]
    for before, line in zip([''] + lines, lines):
        named = re.match(r'<summary><b>\d+\. (.+?)</b>', line)
        if named:
            step = named[1]
        cards = re.findall(r'principles/(?:en/)?([\w-]+)\.md', line)
        if cards:
            head = f'**{cfg["why"]}**{cfg["colon"]}'
            if len(cards) > 1 or not before.startswith(head):
                return {}
            used.setdefault(cards[0], []).append([step, before[len(head):]])
    return used


def link_back():
    """按菜谱里的链接，重写每张原理卡“适用于”那一行的菜名；分号后面的文字保留。"""
    order = list(json.loads(read(os.path.join(ROOT, 'recipes', 'catalog.json')))['dishes'])
    for lang, cfg in LANG.items():
        used = {}
        for slug in order:
            path = os.path.join(ROOT, 'recipes', cfg['dir'], slug + '.md')
            if not os.path.exists(path):
                continue
            md = read(path)
            name = re.split(r'（| \(', md.split('\n', 1)[0][2:])[0]
            up = '../../recipes/en/' if cfg['dir'] else '../recipes/'
            for card in dict.fromkeys(re.findall(r'principles/(?:en/)?([\w-]+)\.md', md)):
                used.setdefault(card, []).append(f'[{name}]({up}{slug}.md)')
        for path in glob.glob(os.path.join(ROOT, 'principles', cfg['dir'], '*.md')):
            md, label, semi = read(path), cfg['used'], '；' if lang == 'zh' else '; '
            old = re.search(r'^- \*\*' + label + r'\*\*.*$', md, re.M)[0]
            tail = re.split(r'[；;] ?', old)[-1]
            links = used.get(os.path.basename(path)[:-3], [])
            if not links:
                print('没有菜用到这张卡 / unused card:', path)
            new = f'- **{label}**{cfg["colon"]}' + semi.join(filter(None, [cfg['sep'].join(links), tail]))
            if new != old:
                with open(path, 'w', encoding='utf8', newline='\n') as f:
                    f.write(md.replace(old, new))


def build():
    link_back()
    body, dishes, texts, uses = [], {}, {}, {}
    for lang, cfg in LANG.items():
        dishes[lang], uses[lang] = [], {}
        for path in sorted(glob.glob(os.path.join(ROOT, 'recipes', cfg['dir'], '*.md'))):
            slug, md = os.path.basename(path)[:-3], read(path)
            texts[f'{lang}-r-{slug}'] = full_markdown(lang, md)
            uses[lang][slug] = {k: [[s, inline(t, lang)] for s, t in v] for k, v in uses_of(md, lang).items()}
            dishes[lang].append([slug, md.split('\n', 1)[0][2:], inline(intro_of(md), lang)])
            body.append(f'<main lang="{lang}" id="{lang}-r-{slug}" hidden>{convert(with_risks(md, lang), lang)}</main>')
        body.append(f'<section lang="{lang}" id="{lang}-cards" hidden><h2>{cfg["cards"]}</h2>')
        for path in sorted(glob.glob(os.path.join(ROOT, 'principles', cfg['dir'], '*.md'))):
            slug = os.path.basename(path)[:-3]
            title, rest = read(path).split('\n', 1)
            rest = human(rest, lang)
            body.append(f'<details class="card" id="{lang}-p-{slug}"><summary><b>{title[2:]}</b></summary>'
                        f'{convert(rest, lang)}</details>')
        body.append('</section>')
    catalog = json.loads(read(os.path.join(ROOT, 'recipes', 'catalog.json')))
    missing = {slug for slug, *_ in dishes['zh']} ^ set(catalog['dishes'])
    if missing:
        raise SystemExit(f'recipes/catalog.json 和 recipes/ 对不上 / out of sync: {missing}')
    places = [c for region in catalog['regions'] for c in region['countries']]
    known = {p['id'] for c in places for p in [c, *c.get('cuisines', [])]}
    unknown = {d['cuisine'] for d in catalog['dishes'].values()} - known
    if unknown:
        raise SystemExit(f'recipes/catalog.json 里没有这个菜系 / unknown cuisine: {unknown}')
    kinds = {c['id'] for c in catalog['courses']}
    for name, d in catalog['dishes'].items():
        if not d.get('course') or set(d['course']) - kinds:
            raise SystemExit(f'recipes/catalog.json 里 {name} 的类型没写或不对 / missing or unknown course: {d.get("course")}')
    feels = {t['id'] for t in catalog['textures']}
    for name, d in catalog['dishes'].items():
        if not d.get('texture') or set(d['texture']) - feels:
            raise SystemExit(f'recipes/catalog.json 里 {name} 的口感没写或不对 / missing or unknown texture: {d.get("texture")}')
    for name, d in catalog['dishes'].items():
        if d.get('prep') not in (5, 15, 30, 60) or not isinstance(d.get('spicy'), bool):
            raise SystemExit(f'recipes/catalog.json 里 {name} 的 prep（5、15、30、60）或 spicy（true、false）没写或不对 / missing or wrong prep or spicy')
    shapes = json.loads(read(os.path.join(ROOT, 'scripts', 'map.json')))
    areas = {*shapes['areas'], *(a for rows in shapes['deep'].values() for a, _ in rows)}
    for name, d in catalog['dishes'].items():  # 来源地：查不到具体地方的写 null
        place = d.get('place', '')
        if place is not None and not (place and place.get('zh') and place.get('en') and len(place.get('at', [])) == 2 and place.get('area', '') in areas | {''}):
            raise SystemExit(f'recipes/catalog.json 里 {name} 的 place（来源地）没写或不对 / missing or wrong place: {place}')
    items = {i['id']: {p['id'] for part in i.get('parts', []) for p in part['items']} for g in catalog['ingredients'] for i in g['items']}
    for name, d in catalog['dishes'].items():
        wrong = [i for i in d['ingredients'] if i not in items or (items[i] and not d.get('parts', {}).get(i))]
        wrong += [f'{i}/{p}' for i, ps in d.get('parts', {}).items() for p in ps if i not in d['ingredients'] or p not in items.get(i, ())]
        if wrong:
            raise SystemExit(f'recipes/catalog.json 里 {name} 的食材或部位不对 / wrong ingredient or cut: {wrong}')
    spices = {i['id'] for g in catalog['seasonings'] for i in g['items']}
    if spices & set(items):
        raise SystemExit(f'recipes/catalog.json 里调料和主料重名 / same id twice: {spices & set(items)}')
    for name, d in catalog['dishes'].items():
        wrong = {i.rstrip('?') for i in d.get('seasonings', [])} - spices - set(items)
        if wrong or not d.get('seasonings'):
            raise SystemExit(f'recipes/catalog.json 里 {name} 的小料和调料没写或不对 / missing or unknown seasonings: {wrong}')
    amounts = json.loads(read(os.path.join(ROOT, 'recipes', 'amounts.json')))
    for name, plan in amounts.items():  # 菜谱改了字，这里没跟着改，就停下来
        for lang, cfg in LANG.items():
            md = read(os.path.join(ROOT, 'recipes', cfg['dir'], name + '.md'))
            lost = [x[lang] for x in plan['lines'] + plan['cases'] if md.count(f'\n- {x[lang]}\n') != 1]
            lost += [c['row'][lang] for c in plan['cells'] + [{'row': plan['row']}] if md.count(f'\n| {c["row"][lang]} |') != 1]
            lost += [] if f'\n## {plan["table"][lang]}\n' in md else [plan['table'][lang]]
            if lost:
                raise SystemExit(f'recipes/amounts.json 里 {name} 的这些文字在菜谱里找不到 / not found in the recipe: {lost}')
    data = json.dumps({'lang': LANG, 'amounts': amounts, 'dishes': dishes, 'md': texts, 'uses': uses, 'catalog': catalog, 'map': shapes}, ensure_ascii=False).replace('</', '<\\/')
    page = (f'<!DOCTYPE html>\n<html lang="zh"><head><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width,initial-scale=1"><title>Don\'t Cook Blind</title>'
            '<meta name="claude:search" content="A bilingual Chinese and English cookbook for beginners. Pick a dish by region or by the ingredients at hand, choose your hob and pan, then follow folded steps that explain the physics and chemistry behind each one. 中英双语菜谱：先懂原理，再动手做饭。">'
            f'<style>{CSS}</style></head><body><nav><button id="home"></button><span></span><button id="fold"></button><button id="lang"></button><button id="md"></button></nav><footer id="bar"></footer>'
            f'<dialog><div class="bar"><button id="copy"></button><button id="close"></button></div>'
            f'<textarea readonly></textarea></dialog>'
            f'<p id="nojs">这个预览不能运行脚本，所以菜单出不来。请用浏览器打开，或者改用 pages/html 里的版本。<br>This preview can\'t run scripts. Open the file in a browser, or use the version in pages/html.</p>'
            f'<div id="menu" hidden></div>{"".join(body)}<script>document.getElementById("nojs").remove();const DATA={data};\n{JS}</script></body></html>')
    return page, texts


CSS = '''
body{font:16px/1.7 system-ui,"Microsoft YaHei",sans-serif;max-width:680px;margin:0 auto;padding:0 16px 110px;color:#222;background:#fff}
[hidden]{display:none!important}
button{cursor:pointer}
nav{position:sticky;top:0;z-index:1;display:flex;gap:8px;padding:10px 0;background:#fff;border-bottom:1px solid #eee}
nav span{flex:1}nav button{white-space:nowrap;padding:6px 9px;font-size:14px}nav{gap:6px}
blockquote{margin:12px 0;padding:2px 14px;background:#faf6f2;border-left:3px solid #a33c12;border-radius:4px;font-size:15px}
#bar{position:fixed;left:0;right:0;bottom:0;z-index:2;display:flex;justify-content:center;gap:6px;padding:6px 12px calc(6px + env(safe-area-inset-bottom));background:rgba(255,255,255,.94);-webkit-backdrop-filter:blur(12px);backdrop-filter:blur(12px);border-top:1px solid #eee}#bar[hidden]{display:none}
#bar button{flex:1;max-width:130px;display:flex;flex-direction:column;align-items:center;padding:6px 0 3px;border:0;border-radius:18px;background:none;color:#777;font-size:11px;line-height:1.4}#bar button.on{color:#a33c12;background:#f6eee8}
#bar svg{width:24px;height:24px;fill:none;stroke:currentColor;stroke-width:1.7;stroke-linecap:round;stroke-linejoin:round}
.chip.on{color:#fff;background:#a33c12;border-color:#a33c12}
.hint{color:#666;font-size:15px}.tabs{display:flex;gap:8px;margin:8px 0 16px}.tabs .on{color:#fff;background:#a33c12}.find{display:block;box-sizing:border-box;width:100%;font:inherit;font-size:16px;padding:12px 14px 12px 44px;margin:8px 0 12px;border:0;border-radius:14px;-webkit-appearance:none;appearance:none;background:#f3efeb url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='%23776a60' stroke-width='2' stroke-linecap='round'%3E%3Ccircle cx='11' cy='11' r='6.5'/%3E%3Cpath d='M16 16l4.5 4.5'/%3E%3C/svg%3E") 12px 50%/22px no-repeat}.find::placeholder{color:#776a60;opacity:1}#menu h3{font-size:16px;margin:20px 0 6px}
.dish{display:block;border:1px solid #ddd;border-radius:8px;padding:11px 14px;margin:8px 0;text-decoration:none}.dish small{display:block;color:#666}
.face{display:flex;gap:12px;align-items:flex-start}.name{flex:0 0 30%;max-width:130px;line-height:1.4}.name b{color:#a33c12;overflow-wrap:break-word}.name small{font-size:12px;line-height:1.4;margin-top:3px}.name .tags{font-size:11px;letter-spacing:-1px;white-space:nowrap}.legend{font-size:13px}.intro{flex:1;min-width:0;color:#444;font-size:14px;line-height:1.65}.intro b{color:#222}.note{margin-top:8px;font-size:13px;line-height:1.5}
.chip small{display:block;color:#777;font-size:13px;line-height:1.4}.chip.on small{color:#fff}.parts .place{background:#fff}.chips{display:flex;flex-wrap:wrap;gap:8px}.parts{margin:10px 0 0;padding:10px 12px;border-left:3px solid #a33c12;background:#faf6f1;border-radius:4px}.parts p{margin:0 0 8px}.chip:disabled,.chip.none:not(.on){color:#999;background:#f5f5f5;border-color:#eee}
.place>summary small{margin-left:10px;color:#666}.place[open]:has(>.chips)>summary small{display:none}.place .dish{background:none;border:0;border-top:1px solid #eadfd5;border-radius:0;margin:0;padding:12px 0}.place .place{padding:0 10px}.place h3{margin:12px 0 4px!important}
select,button{font:inherit;color:#a33c12;background:#faf6f2;border:1px solid #eadfd5;border-radius:8px;padding:5px 10px}
.extra{margin-top:28px;padding:18px 16px;border:0;border-radius:18px;background:#f6eee8}.extra b{color:#a33c12;font-size:17px}
.crumbs{display:flex;flex-wrap:wrap;align-items:center;gap:4px;margin:4px 0 6px;color:#999;font-size:15px}.crumbs button{padding:6px 8px 6px 0;border:0;background:none}.crumbs b{color:#222;padding:6px 0}
.map-hint{margin:4px 0 6px;padding:6px 0}.map{position:relative;overflow:hidden;margin:10px 0 0;border-radius:22px;background:#dfe9e3}.map svg{position:absolute;left:0;top:0;display:block;width:100%;height:100%}
.map.moving .land,.map.moving .layer{pointer-events:none}
.land path{fill:#ddd6cd;stroke:#fff;stroke-width:1;stroke-linejoin:round;vector-effect:non-scaling-stroke;transition:fill .5s}
.layer{opacity:0;pointer-events:none;transition:opacity .45s}.layer.on{opacity:1;pointer-events:auto}.layer .has{fill:var(--c);cursor:pointer}.layer .home{fill:#f3e6d6}.layer .area{fill:color-mix(in srgb,var(--c) 78%,#4a2410);cursor:pointer}.layer.back .has,.layer.back .area{fill:#ddd6cd;cursor:default}
.isles{opacity:0;pointer-events:none;transition:opacity .45s}.map.sea .isles{opacity:1;pointer-events:auto}.map.sea .land{opacity:0;pointer-events:none}.isles path{stroke-linejoin:round;vector-effect:non-scaling-stroke}.rings{fill:none;transition:opacity .2s}.map.moving .rings{opacity:0}.isle{fill:var(--c);stroke:var(--c);stroke-width:1;cursor:pointer;transition:filter .2s}.isle:hover{filter:brightness(1.08)}
.port{position:absolute;display:flex;flex-direction:column;align-items:center;padding:4px;border:0;background:none;color:#fffaf0;font-weight:700;line-height:1.12;text-align:center;text-shadow:1.5px 0 var(--c),-1.5px 0 var(--c),0 1.5px var(--c),0 -1.5px var(--c),1px 1px var(--c),-1px -1px var(--c),1px -1px var(--c),-1px 1px var(--c);transform:translate(-50%,-50%)}.pins>.port{animation:none}.port svg{position:static;width:2.2em;height:2.2em;margin-bottom:.1em;fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}
.lines{pointer-events:none}.lines path{stroke:#4a2a1a;stroke-width:1.2;fill:none}.lines circle{fill:#4a2a1a;stroke:#fff;stroke-width:1.5}.pins{position:absolute;inset:0;pointer-events:none}@media(max-width:600px){.pins .food{max-width:8.6em;padding:3px 8px;font-size:12px}}.pins.tight .food{max-width:8.4em;padding:2px 6px;font-size:10.5px}.pins>*{pointer-events:auto;animation:rise .3s both}@keyframes rise{from{opacity:0;transform:translateY(6px)}}
.pin{position:absolute;display:flex;gap:5px;max-width:9.5em;padding:4px 9px;border:0;border-radius:13px;background:#fff;color:#222;font-size:13px;font-weight:600;line-height:1.3;text-align:left;box-shadow:0 1px 5px rgba(80,40,20,.28)}.pin::after{content:"";position:absolute;inset:-7px -3px}.pin small{color:#a33c12;font-size:13px;font-weight:600}.pin.on{z-index:1;color:#fff;background:#a33c12}.pin.on small{color:#fff}
.bubble{position:absolute;z-index:3;width:min(300px,calc(100% - 20px));overflow:hidden;border-radius:16px;background:#fff;color:#222;text-decoration:none;box-shadow:0 6px 24px rgba(60,30,10,.32)}.bubble>*{display:block;margin:0 14px}.bubble .photo{margin:0;padding:20px 14px 12px;background:var(--c)}.photo b{font-size:20px;line-height:1.25}.bubble .where{display:flex;justify-content:space-between;gap:8px;margin-top:10px;color:#a33c12;font-size:14px}.bubble .intro{display:-webkit-box;-webkit-box-orient:vertical;-webkit-line-clamp:7;overflow:hidden;margin:4px 14px 14px;font-size:14px;line-height:1.55}
.deck{position:absolute;left:0;right:0;bottom:0;z-index:2;display:flex;align-items:flex-end;gap:10px;overflow:auto hidden;touch-action:pan-x;padding:10px max(8px,calc(50% - 132px)) 12px;scroll-snap-type:x mandatory;scrollbar-width:none;overscroll-behavior-x:contain;transition:opacity .25s}.deck::-webkit-scrollbar{display:none}.deck[hidden]{display:none}.map.moving .deck{opacity:0}@media(hover:hover){.deck{scroll-snap-type:none}}
.dish{flex:none;display:block;width:264px;height:122px;transition:height .28s cubic-bezier(.3,.8,.4,1);padding:0;overflow:hidden;scroll-snap-align:center;border:0;border-radius:16px;background:#fff;color:#222;font-size:13px;line-height:1.45;text-align:left;text-decoration:none;box-shadow:0 2px 10px rgba(60,30,10,.25)}.dish>*{display:block;margin:0 12px}.dish .photo{margin:0;padding:8px 12px;background:var(--c);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.dish .photo b{font-size:17px}.dish .where{display:flex;justify-content:space-between;gap:8px;margin-top:6px;color:#a33c12;white-space:nowrap}.dish .where span{overflow:hidden;text-overflow:ellipsis}.dish .intro{display:-webkit-box;-webkit-box-orient:vertical;-webkit-line-clamp:2;overflow:hidden;margin-top:2px;font-size:13px;line-height:1.45}.dish.tall .photo{padding:20px 14px 12px;white-space:normal}.dish.tall .photo b{font-size:20px;line-height:1.25}.dish.tall .intro{font-size:14px;line-height:1.55}.map svg{overflow:visible}.map:not(.moving) .land,.lines,.pins{transition:transform .28s cubic-bezier(.3,.8,.4,1),opacity .45s}
@media(prefers-reduced-motion:reduce){.dish,.lines,.pins,.map:not(.moving) .land,.map,.land path,.layer{transition:none}.pins>*{animation:none}}
.list h2{margin:22px 0 2px}.list h2 small{margin-left:8px;color:#777;font-weight:400;font-size:15px}.list .dish{border:0;border-top:1px solid #eee;border-radius:0;margin:0;padding:14px 0}
.tiles{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:12px;margin:14px 0}
.tile{position:relative;overflow:hidden;aspect-ratio:1/.86;display:flex;flex-direction:column;align-items:flex-start;text-align:left;padding:14px;border:0;border-radius:18px;color:#fff}.tile b{position:relative;font-size:19px;line-height:1.3}.tile small{position:relative;margin-top:2px;font-size:14px}
.tile svg{position:absolute;right:-6px;bottom:-6px;width:72%;fill:none;stroke:#fff;stroke-width:5;stroke-linecap:round;stroke-linejoin:round;opacity:.3}
.chain{list-style:none;padding:0;margin:14px 0}.chain>li{position:relative;margin:0;padding:0 0 14px 40px;scroll-margin-top:70px}
.chain>li::before{content:"";position:absolute;left:14px;top:30px;bottom:-2px;width:2px;background:#eadfd5}.chain>li:last-child::before{display:none}
.num{position:absolute;left:0;top:0;width:30px;height:30px;line-height:30px;text-align:center;border-radius:50%;color:#a33c12;background:#faf6f2;border:1px solid #eadfd5;box-sizing:border-box;line-height:28px}.full>.num{color:#fff;background:#a33c12}
.slot{border:1px solid #ddd;border-radius:8px;padding:9px 12px}.slot small{display:block;color:#666}.empty>.slot{border-style:dashed}.slot>button:first-child{scroll-margin:80px 0 20px;display:block;width:100%;text-align:left;padding:0;border:0;background:none;color:#222}.empty .slot>button:first-child b{color:#a33c12}
.acts{display:flex;flex-wrap:wrap;gap:6px;margin-top:8px}.acts>*{font-size:14px;padding:4px 9px;text-decoration:none;border:1px solid #eadfd5;border-radius:8px;background:#faf6f2}.acts button:disabled{color:#bbb}
.choose{margin-top:10px;padding-top:4px;border-top:1px solid #eee}.choose p{margin:8px 0 6px}.choose .dish{width:100%;text-align:left;background:#fff;color:#222}.choose .dish:disabled{color:#999;background:#f5f5f5}
.done{border:1px solid #a33c12;border-radius:8px;padding:10px 14px;margin:14px 0;background:#faf6f2}.done p{margin:4px 0 8px}
main{scroll-margin-top:80px}
.risk{margin:12px 0;padding:8px 14px;background:#fff6d9;border-left:3px solid #d99a00;border-radius:4px}
summary i{font-style:normal;font-size:12px;line-height:1;white-space:nowrap;padding:2px 7px;border-radius:9px;background:#fff0c2;color:#7a5200}
.here{margin:12px 0;padding:10px 14px;background:#fbeee6;border-radius:8px}.here>b{color:#a33c12}.here p{margin:4px 0 0}.here p+p{margin-top:10px}.here small{display:block;color:#777;font-size:13px}
h1+p{color:#444;margin:0 0 14px}
h1{font-size:26px;line-height:1.35;margin:18px 0 8px}h2{font-size:19px;margin:32px 0 10px}
a{color:#a33c12;overflow-wrap:anywhere}p,ul,ol{margin:8px 0}ul,ol{padding-left:24px}li{margin:5px 0}
details{border:1px solid #ddd;border-radius:8px;margin:8px 0;padding:0 14px;scroll-margin-top:64px}details[open]{padding-bottom:10px}
summary{cursor:pointer;padding:11px 0}
details details{background:#faf6f2;border-color:#eadfd5}details details summary{padding:7px 0;color:#a33c12}
.pick{border:1px solid #ddd;border-radius:8px;padding:2px 14px;margin:8px 0 14px}
.pick label{display:flex;align-items:center;justify-content:space-between;gap:10px;padding:8px 0;border-top:1px solid #eee}
.pick label:first-child{border-top:0}.pick select{max-width:62%}.pick input{box-sizing:border-box;width:6.5em;font:inherit;padding:5px 10px;border:1px solid #eadfd5;border-radius:8px}
.gram{white-space:nowrap}.gram input{width:5em}.quick{display:flex;flex-wrap:wrap;gap:6px;padding-bottom:6px}.quick button{font-size:14px;padding:4px 9px}.quick .on{color:#fff;background:#a33c12}.pick .hint{margin:0 0 10px;font-size:13px}
.lv{font-size:.85em;white-space:nowrap;color:#a33c12;font-weight:400}
table{border-collapse:collapse;width:100%;font-size:15px}
table:has(th:nth-child(4)){font-size:14px}td,th{-webkit-hyphens:auto;hyphens:auto;overflow-wrap:break-word}table:has(th:nth-child(4)) :is(td,th){padding-right:5px}:lang(zh) table:has(th:nth-child(4)) td:first-child{min-width:4.1em}:lang(en) table:has(th:nth-child(4)) td:first-child{min-width:0}
td,th{border-top:1px solid #ddd;padding:7px 8px 7px 0;text-align:left;vertical-align:top}td:first-child{min-width:4.6em}
dialog{box-sizing:border-box;width:min(680px,94vw);height:88vh;max-height:none;border:1px solid #ddd;border-radius:12px;padding:12px}
dialog[open]{display:flex;flex-direction:column;gap:10px}dialog::backdrop{background:#0006}
.bar{display:flex;gap:8px}#copy{flex:1;color:#fff;background:#a33c12}
textarea{flex:1;font:16px/1.6 ui-monospace,Consolas,"Microsoft YaHei",monospace;color:#222;border:1px solid #eee;border-radius:8px;padding:10px;resize:none}
'''

JS = r'''
const $ = s => document.querySelector(s);
const store = {get: k => { try { return localStorage.getItem(k) } catch (e) { return null } },
               set: (k, v) => { try { localStorage.setItem(k, v) } catch (e) {} }};
// 前两列是选项名，要拿来比对，把不换行空格换成普通空格
const rows = t => [...t.rows].slice(1).map(r => [...r.cells].map((c, i) => i < 2 ? c.textContent.replace(/\u00a0/g, ' ') : c.textContent));

// 炉子、烤箱、油烟机是厨房的，换一次，所有菜都跟着变；锅和做法是这道菜的，不记
// 这三类在每道菜、两种语言里的选项顺序都一样（scripts/check_recipes.py 会检查），所以只记第几个
const KINDS = [['hob', /^(炉子|Hob)/], ['oven', /^(烤箱|Oven)/], ['hood', /^(油烟|Fumes)/]];
let kit = {};
try { kit = JSON.parse(store.get('kit')) || {} } catch (e) {}

function picker(name, options, onchange) {
  const label = document.createElement('label'), select = document.createElement('select');
  options.forEach(o => select.add(new Option(o)));
  select.onchange = onchange;
  label.append(name, select);
  return {label, select};
}

// 火力词换算成档位。WATTS：28 cm 的锅、电陶炉，每个词大约要多少 W；CURVE：9 档的炉子每一档约占最大功率的几成。
// 两组数都是估的（厂家只说明中间档不到一半），有实测就改这里
const WATTS = {max: 9999, high: 2000, mhigh: 1200, med: 700, mlow: 450, low: 270, min: 130};
const CURVE = [0, .03, .07, .12, .19, .28, .38, .5, .7, 1];
const RINGS = [2200, 1200, 800];
const HEAT = {
  zh: [/(最大|最小的?|中大|中高|中小|大|中|小)火/g, {最大: 'max', 最小: 'min', 最小的: 'min', 中大: 'mhigh', 中高: 'mhigh', 中小: 'mlow', 大: 'high', 中: 'med', 小: 'low'}],
  en: [/\b(?:the )?(highest|lowest) (?:heat|setting)\b|\b(medium-high|medium-low)(?: heat)?\b|(?:\b(?:on|to|over) )?\b(high|medium|low) heat\b|\b(?:on|to|over) (high|medium|low)\b(?!-| (?:heat|speed|shelf|rack|power))/gi,
    {highest: 'max', lowest: 'min', 'medium-high': 'mhigh', 'medium-low': 'mlow', high: 'high', medium: 'med', low: 'low'}]};

function stove() {
  const own = kit.ring === 3, ok = (v, lo, hi, or) => v >= lo && v <= hi ? +v : or;
  return {watt: own ? ok(kit.watt, 300, 5000, 2200) : RINGS[kit.ring] || RINGS[0], top: own ? ok(kit.top, 3, 20, 9) : 9};
}

function levelOf(key, scale) {
  const {watt, top} = stove(), need = WATTS[key] * scale;
  if (key === 'max') return top;
  let best = top, gap = 9;
  for (let l = 1; l <= top; l++) {
    const x = l / top * 9, i = Math.min(8, Math.floor(x));
    const off = Math.abs(Math.log(watt * (CURVE[i] + (CURVE[i + 1] - CURVE[i]) * (x - i)) / need));
    if (off < gap) { gap = off; best = l }
  }
  return best;
}

// 备料到备查之间，每个火力词后面挂一个空标记；“为什么”里讲的是道理，不挂
function markHeat(main, from, cfg) {
  const marks = [], [re, names] = HEAT[main.lang], texts = [];
  const walk = document.createTreeWalker(main, NodeFilter.SHOW_TEXT);
  const end = [...main.querySelectorAll('h2')].find(h => h.textContent === cfg.ref);
  while (walk.nextNode()) {
    const n = walk.currentNode, p = n.parentElement;
    if (!(from.compareDocumentPosition(n) & 4) || from.contains(n) || !(end.compareDocumentPosition(n) & 2)) continue;
    const box = p.closest('details'), title = box && box.querySelector('summary').textContent;
    if (title !== cfg.whyName) texts.push(n);
  }
  texts.forEach(n => {
    const found = [...n.data.matchAll(re)].filter(m => !/(不要|不用|没有|别)[开在用]?$|\b(no|not|without) (the )?$|\bgrill $/i.test(n.data.slice(0, m.index)));
    found.reverse().forEach(m => {
      const s = document.createElement('small');
      s.className = 'lv';
      marks.push([s, names[m.slice(1).find(Boolean).toLowerCase()]]);
      n.splitText(m.index + m[0].length).before(s);
    });
  });
  return marks;
}

// 按手上有多少主料算用量（recipes/amounts.json）。不是全部乘一个倍数：
// 没写的调料跟着主料变；写了 at 的，用记下的几个点，中间连线，最后一个点以后接着往上推，只有一个点就是不变
const tidy = x => x < 1 ? Math.round(x * 10) / 10 : x < 10 ? Math.round(x * 2) / 2 : x < 30 ? Math.round(x) : Math.round(x / 5) * 5;
const RANGE = /(\d+(?:\.\d+)?)(?:–(\d+(?:\.\d+)?))?/;
const span = (a, b) => a === b ? `${a}` : `${a}–${b}`;

function between(at, m) {
  const p = Object.keys(at).map(Number).sort((a, b) => a - b);
  if (p.length === 1 || m <= p[0]) return at[p[0]];
  let i = p.findIndex(x => x >= m);
  if (i < 0) i = p.length - 1;
  const t = (m - p[i - 1]) / (p[i] - p[i - 1]);
  return at[p[i]].map((v, k) => at[p[i - 1]][k] + (v - at[p[i - 1]][k]) * t);
}

function scaled(text, k) {
  // 一粒、一瓣、一只这种数得出来的，取整数
  const whole = x => Math.max(1, Math.round(x * k));
  return text.replace(/(\d+)(?:–(\d+))?(\s*)(瓣|只全|cloves|whole legs)/g, (_, a, b, s, u) =>
      `#${span(whole(a), whole(b || a))}${s}${whole(b || a) === 1 ? u.replace(/s$/, '') : u}#`)
    .replace(/(\d+)( 多粒|-odd)/g, (_, a, u) => `#${Math.max(10, Math.floor(a * k / 10) * 10)}${u}#`)
    .split('#').map((part, i) => i % 2 ? part : part.replace(/(\d+(?:\.\d+)?)(?:–(\d+(?:\.\d+)?))?(?=\s*(?:g|ml)(?![a-z]))/g, (_, a, b) => span(tidy(a * k), tidy((b || a) * k)))).join('');
}

// 一格材料表：row 是第一列的名字，note 是“怎么处理”那一列，只改数得出来的
function cellAt(plan, lang, row, col, text, m, note) {
  if (m === plan.base) return text;
  const c = plan.cells.find(c => c.row[lang] === row && c.col === col);
  // use：数不出小数的（几个蛋、几勺），按克数分段，每段手写一句；%s 是填的克数
  if (c && c.use) return c.use.find(([top]) => m <= top)[1][lang].replace('%s', m);
  if (row.startsWith(plan.row[lang]) && col === 1) return text.replace(RANGE, m);
  if (c) return text.replace(RANGE, () => span(...between(c.at, m).map(tidy)));
  return note ? text.replace(/\d+(?:–\d+)?\s*(?:瓣|只全|cloves|whole legs)/g, x => scaled(x, m / plan.base)) : scaled(text, m / plan.base);
}
const NOTE = /怎么处理|用在哪|how to prepare|where it goes/i;
// perBatch 的看每一锅放多少，并按锅的大小折算：小锅放 150 g，就和大锅放 200 多 g 一样满
const caseOf = (c, m, full) => c.use.find(([top]) => (c.perBatch ? full : m) <= top)[1];

// 把用量接到页面上：amounts[菜] 是填的克数，中英文共用，重新打开就回到原菜谱的量
const amounts = {};
function portion(main, cfg) {
  const slug = main.id.slice(5), plan = DATA.amounts[slug], lang = main.lang;
  if (!plan) return null;
  const flat = e => e.textContent.replace(/\u00a0/g, ' ');
  const now = () => amounts[slug] || plan.base;
  const head = [...main.querySelectorAll('h2')].find(h => h.textContent === plan.table[lang]);
  const cells = [], echo = el('p', 'hint');
  for (let e = head.nextElementSibling; e.tagName !== 'H2'; e = e.nextElementSibling) {
    if (e.tagName !== 'TABLE') continue;
    const titles = [...e.rows[0].cells].map(c => c.textContent);
    [...e.rows].slice(1).forEach(r => [...r.cells].slice(1).forEach((c, i) =>
      cells.push([c, flat(r.cells[0]), i + 1, flat(c), NOTE.test(titles[i + 1])])));
  }
  head.after(echo);
  const items = [...main.querySelectorAll('li')];
  const lines = plan.lines.map(l => [items.find(x => flat(x) === l[lang]), l[lang]]);
  // 不同分量做法不同的句子：几种都放进页面，只露出合适的那一种
  const cases = plan.cases.map(c => {
    const li = items.find(x => flat(x) === c[lang]);
    const all = c.use.map(([, t]) => el('li', '', t[lang]));
    li.replaceWith(...all);
    return [c, all];
  });
  const input = el('input'), label = el('label', '', plan.ask[lang], el('span', 'gram', input, ' g')), quick = el('div', 'quick');
  Object.assign(input, {type: 'number', inputMode: 'numeric', min: plan.min, max: plan.max});
  const set = v => { amounts[slug] = v; main.sync() };
  const ok = v => v >= plan.min && v <= plan.max;
  input.oninput = () => { if (ok(+input.value)) set(Math.round(+input.value)) };
  input.onchange = () => set(Math.round(Math.min(plan.max, Math.max(plan.min, +input.value || plan.base))));
  const chips = plan.quick.map(v => { const b = el('button', '', `${v} g`); b.onclick = () => { input.value = v; set(v) }; quick.append(b); return [b, v] });
  const hint = el('p', 'hint', cfg.amtRange.replace('%s', plan.min).replace('%s', plan.max).replace('%s', plan.base));
  let room = plan.pan[''];  // 选的锅一次放得下多少
  const batches = () => Math.ceil(now() / room), full = () => now() / batches() * plan.pan[''] / room;
  const line = () => {
    const m = now(), n = batches();
    return cfg.amtBy.replace('%s', m).replace('%s', plan.name[lang]) + (n > 1 ? cfg.amtMany.replace('%s', n).replace('%s', tidy(m / n)) + plan.many[lang] : cfg.amtOne) + cfg.space + plan.why[lang];
  };
  return {nodes: [label, quick, hint], line, draw(pans) {
    const m = now();
    room = plan.pan[Object.keys(plan.pan).find(k => k && pans.some(p => p.includes(k))) || ''];
    if (document.activeElement !== input) input.value = m;
    chips.forEach(([b, v]) => { b.className = v === m ? 'on' : ''; b.setAttribute('aria-pressed', v === m) });
    cells.forEach(([c, row, col, text, note]) => { const t = cellAt(plan, lang, row, col, text, m, note); if (flat(c) !== t) c.textContent = t.replace(/(\d) (g|ml)\b/g, '$1\u00a0$2') });
    lines.forEach(([li, text]) => { li.textContent = scaled(text, m / plan.base) });
    cases.forEach(([c, all]) => all.forEach((li, i) => { li.hidden = c.use[i][1] !== caseOf(c, m, full()) }));
    echo.textContent = cfg.amtEcho.replace('%s', m).replace('%s', plan.name[lang]);
  }, markdown(md) {
    const m = now(), k = m / plan.base;
    plan.lines.forEach(l => { md = md.replace('- ' + l[lang], () => '- ' + scaled(l[lang], k)) });
    plan.cases.forEach(c => { md = md.replace('- ' + c[lang], () => '- ' + caseOf(c, m, full())[lang]) });
    let on = false, titles = null;
    return md.split('\n').map(x => {
      if (x.startsWith('## ')) { on = x.slice(3) === plan.table[lang]; titles = null; return on ? `${x}\n\n${cfg.amtEcho.replace('%s', m).replace('%s', plan.name[lang])}` : x }
      if (!on || !x.startsWith('|')) { titles = null; return x }
      const c = x.slice(1, -1).split('|').map(t => t.trim());
      if (!titles) { titles = c; return x }
      if (/^\|[-|]+$/.test(x)) return x;
      return `| ${c.map((t, i) => i ? cellAt(plan, lang, c[0], i, t, m, NOTE.test(titles[i])) : t).join(' | ')} |`;
    }).join('\n');
  }};
}

function setup(main) {
  const cfg = DATA.lang[main.lang];
  const heads = [...main.querySelectorAll('h2')];
  const notes = heads.find(h => h.textContent === cfg.notes);
  let panel = notes;
  while (panel.tagName !== 'DETAILS') panel = panel.nextElementSibling;
  const [optionTable, ruleTable] = panel.querySelectorAll('table');
  const rules = rows(ruleTable), box = document.createElement('div'), list = document.createElement('ol');
  box.className = 'pick';
  const picks = rows(optionTable).map(([name, opts]) => {
    const p = picker(name, opts.split(cfg.sep), () => {
      if (p.kind) { kit[p.kind] = p.select.selectedIndex; store.set('kit', JSON.stringify(kit)) }
      main.sync();
    });
    p.kind = (KINDS.find(([, re]) => re.test(name)) || [])[0];
    return p;
  });
  // 选了电炉，再选灶圈；自己填的只要两个数
  const ring = picker(cfg.ring, cfg.rings, () => { kit.ring = ring.select.selectedIndex; save() });
  const save = () => { store.set('kit', JSON.stringify(kit)); main.sync() };
  const number = (name, key, hint) => {
    const label = document.createElement('label'), input = document.createElement('input');
    Object.assign(input, {type: 'number', inputMode: 'numeric', placeholder: hint});
    input.onchange = () => { kit[key] = input.value; save() };
    label.append(name, input);
    return {label, input, key};
  };
  const own = [number(cfg.watt, 'watt', '2200'), number(cfg.top, 'top', '9')];
  const hob = picks.find(p => p.kind === 'hob');
  const amount = portion(main, cfg);
  let marks = [];
  main.sync = () => {
    ring.select.selectedIndex = cfg.rings[kit.ring] ? kit.ring : 0;
    own.forEach(o => { o.input.value = kit[o.key] || '' });
    picks.forEach(p => { if (p.kind && kit[p.kind] < p.select.length) p.select.selectedIndex = kit[p.kind] });
    draw();
  };

  // 菜有多个版本时，“版本”标题下面就是版本表
  const vhead = heads.find(h => h.textContent === cfg.versions), first = vhead && vhead.nextElementSibling;
  let version = null, tagged = [];
  if (first) {
    const names = rows(first).map(r => r[0]);
    version = picker(cfg.version, names, draw);
    const vbox = document.createElement('div');
    vbox.className = 'pick';
    vbox.append(version.label);
    first.after(vbox);
    main.querySelectorAll('summary b, td:first-child').forEach(e => names.forEach(v => {
      const mark = cfg.mark.replace('%s', v);
      if (!e.textContent.includes(mark)) return;
      e.textContent = e.textContent.replace(mark, '');
      tagged.push([e.closest('tr') || e.closest('details'), v]);
    }));
  }

  function draw() {
    const all = (version ? [version] : []).concat(picks).map(p => p.select.value);
    tagged.forEach(([e, v]) => { e.hidden = v !== version.select.value });
    list.replaceChildren();
    rules.filter(r => r[1].split(' + ').every(k => all.some(x => x.includes(k)))).forEach(r => {
      const li = document.createElement('li'), b = document.createElement('b');
      b.textContent = r[0];
      li.append(b, cfg.colon + r[2]);
      list.append(li);
    });
    if (amount) {
      amount.draw(picks.map(p => p.select.value));
      const li = el('li', '', el('b', '', cfg.amt), cfg.colon + amount.line());
      list.prepend(li);
    }
    drawHeat();
  }
  function drawHeat() {
    const used = Object.keys(WATTS).filter(k => marks.some(m => m[1] === k && !m[0].closest('li[hidden]')));
    const electric = used.length && hob && hob.select.selectedIndex < 2;
    ring.label.hidden = !electric;
    own.forEach(o => { o.label.hidden = !electric || ring.select.selectedIndex !== 3 });
    main.ring = electric ? (ring.select.selectedIndex === 3 ? `${stove().watt} W` : ring.select.value) : '';
    // 锅小，底面积小，要的热也少；电磁炉直接热锅，浪费得少
    const scale = (picks.some(p => p.select.value.includes('24 cm')) ? (24 / 28) ** 2 : 1) * (hob && hob.select.selectedIndex === 1 ? .9 : 1);
    marks.forEach(([s, k]) => { s.textContent = electric ? cfg.level.replace('%s', levelOf(k, scale)) : '' });
    if (!electric) return;
    const big = used.includes('high') || used.includes('max');
    const fry = marks.some(([s, k]) => (k === 'high' || k === 'max') && /炒|stir-fr|toss/i.test(s.closest('li,summary,p').textContent));
    const li = document.createElement('li'), b = document.createElement('b');
    b.textContent = cfg.heat;
    li.append(b, cfg.colon + cfg.heatLine.replace('%s', used.map(k => cfg.heatOne.replace('%s', cfg.heats[k]).replace('%s', levelOf(k, scale))).join(cfg.heatSep))
      + (big ? stove().watt < WATTS.high * scale * .85 ? cfg.heatWeak : fry && !amount ? cfg.heatHalf.replace('%s', levelOf('mhigh', scale)) : '' : ''));
    list.prepend(li);
  }
  picks.forEach(p => box.append(p.label, ...(p === hob ? [ring.label, ...own.map(o => o.label)] : [])));
  if (amount) box.append(...amount.nodes);
  while (notes.nextElementSibling !== panel) notes.nextElementSibling.remove();
  panel.replaceWith(box, list);
  marks = markHeat(main, list, cfg);
  main.sync();
  // 复制出去的 Markdown 要和屏幕上选的版本、设备一致
  main.markdown = () => (amount ? amount.markdown(DATA.md[main.id]) : DATA.md[main.id]).replace(/(\n## (.+)\n\n[^\n*]*\*\*)[^\n]*?(\*\*\n\n)(?:\d+\. .*\n)+/g, (all, head, title, tail) =>
    title !== cfg.notes ? all : head + (version ? [version] : []).concat(picks).map(p => p.select.value + (p === hob && main.ring ? ' · ' + main.ring : '')).join(' · ') + tail +
      [...list.children].map((li, i) => `${i + 1}. **${li.firstChild.textContent}**${li.lastChild.textContent}\n`).join(''));
}

let lang = store.get('lang') || 'zh';
let dish = '';  // 空的就是目录
let tab = 'cuisine';
let spot = [];   // 地图点到哪：[大洲, 国家]
let feel = '';   // 点开的口感
const picked = new Set();
// 家里的小料和调料不常变，点过的存下来
const spiceIds = new Set(DATA.catalog.seasonings.flatMap(g => g.items.map(i => i.id)));
try { JSON.parse(store.get('pantry')).forEach(i => spiceIds.has(i) && picked.add(i)) } catch (e) {}

function el(tag, cls, ...kids) {
  const e = document.createElement(tag);
  if (cls) e.className = cls;
  e.append(...kids);
  return e;
}

// 左边菜名，右边介绍。菜名后面的括号只留最后一段（多半是原名），放在下面的小字里
function dishFace(slug) {
  const [, title, intro] = DATA.dishes[lang].find(d => d[0] === slug);
  const name = title.split(/（| \(|, /)[0];
  const extra = (title.match(/[（(](.+?)[）)]/) || [])[1] || title.slice(name.length).replace(/^, /, '');
  const text = el('span', 'intro');
  text.innerHTML = intro;
  // 备菜时长只用几个小钟表表示，不写分钟；辣只分辣和不辣
  const {prep, spicy} = DATA.catalog.dishes[slug], cfg = DATA.lang[lang], n = [5, 15, 30, 60].indexOf(prep) + 1;
  const tags = el('small', 'tags', '🕒'.repeat(n) + (spicy ? ' 🌶️' : ''));
  tags.setAttribute('role', 'img');
  tags.setAttribute('aria-label', cfg.prepIs.replace('%s', n) + (spicy ? cfg.sep + cfg.spicyIs : ''));
  return el('span', 'face', el('span', 'name', el('b', '', name), el('small', '', extra.split('，').pop()), tags), text);
}

function dishLink(slug, note) {
  const a = el('a', 'dish', dishFace(slug));
  a.href = `#${lang}-r-${slug}`;
  if (note) a.append(el('small', 'note', note));
  return a;
}

function button(text, on, click) {
  const b = el('button', on ? 'on' : '', text);
  b.setAttribute('aria-pressed', on);
  b.onclick = () => { click(); menu() };
  return b;
}

// 没有菜的显示成灰色；下面还分部位的，灰色也能点开看
function chip(item, id, used, open) {
  const b = button(item[lang], picked.has(id), () => {
    if (!picked.delete(id)) picked.add(id);
    else [...picked].filter(p => p.startsWith(id + '/')).forEach(p => picked.delete(p));
    if (spiceIds.has(id)) store.set('pantry', JSON.stringify([...picked].filter(p => spiceIds.has(p))));
  });
  b.classList.add('chip');
  if (item.use) b.append(el('small', '', item.use[lang]));
  if (!used) b.classList.add('none');
  b.disabled = !used && !open;
  return b;
}

// 所有板块默认收起，不自动展开；手动打开过的，这次浏览里记住
const folds = {};
function group(key, title, names, ...kids) {
  const box = el('details', 'place', el('summary', '', el('b', '', title), el('small', '', names)), ...kids);
  box.open = !!folds[key];
  box.firstChild.onclick = () => { folds[key] = !box.open };
  return box;
}

// 目录的四个入口，固定在屏幕最下面，拇指够得着；进了菜谱就收起来，屏幕全留给菜谱。最多四个，要加就换掉一个
// 每个图标按 t（0 到 1）画一帧，t = 0 是平时的样子；点一下播一遍：地球转一圈，篮子抖一抖，波浪流过去，放大镜的圆变大、柄变短
const swell = t => Math.sin(Math.PI * t), glide = t => t * t * (3 - 2 * t);
const BAR = [
  ['cuisine', 'byCuisine', t => '<circle cx="12" cy="12" r="9"/><path d="M3 12h18' + [0, 1, 2, 3, 4, 5].map(k => (k + .5) * Math.PI / 3 + glide(t) * 2 * Math.PI).filter(a => Math.cos(a) > .01)
    .map(a => (12 + 12 * Math.sin(a)).toFixed(2)).map(x => `M12 3C${x} 3 ${x} 21 12 21`).join('') + '"/>'],
  ['food', 'byFood', t => `<path transform="rotate(${(Math.sin(t * 6 * Math.PI) * 13 * (1 - t)).toFixed(2)} 12 7)" d="M4 10h16l-1.5 9h-13zM8 10l4-6 4 6"/>`],
  ['texture', 'byTexture', t => '<path d="' + [8, 12, 16].map(y => 'M' + Array.from({length: 33}, (_, i) => `${4 + i / 2} ${(y - (.7 + .8 * swell(t)) * Math.sin(i * Math.PI / 8 - glide(t) * 4 * Math.PI)).toFixed(2)}`).join('L')).join('') + '"/>'],
  ['find', 'bySearch', t => { const r = 6.5 + 2 * swell(t), a = 11 + r * .72, b = 20.5 - 1.2 * swell(t); return `<circle cx="11" cy="11" r="${r.toFixed(2)}"/><path d="M${a.toFixed(2)} ${a.toFixed(2)}L${b.toFixed(2)} ${b.toFixed(2)}"/>` }],
];
let tapped = '';
function wiggle(svg, icon) {
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  let start;
  const frame = now => {
    start ??= now;
    const t = Math.min(1, (now - start) / 750);
    svg.innerHTML = icon(t < 1 ? t : 0);
    if (t < 1 && svg.isConnected) requestAnimationFrame(frame);
  };
  requestAnimationFrame(frame);
  setTimeout(() => { svg.innerHTML = icon(0); svg = {} }, 1100);  // 动画被浏览器停住时，也回到原样
}
function bar() {
  $('#bar').replaceChildren(...BAR.map(([id, key, icon]) => {
    const b = el('button', tab === id ? 'on' : '');
    b.innerHTML = `<svg viewBox="0 0 24 24" aria-hidden="true">${icon(0)}</svg>`;
    if (tapped === id) wiggle(b.firstChild, icon);
    b.append(el('span', '', DATA.lang[lang][key]));
    b.setAttribute('aria-pressed', tab === id);
    // 再点一次正开着的那一格，就回到它的第一层
    b.onclick = () => { if (tab === id) { spot = []; feel = '' } tab = tapped = id; menu(); scrollTo(0, 0) };
    return b;
  }));
  tapped = '';
}

// 按菜名搜索：中文名、英文名、拼音（文件名）都能搜到。输入框只建一次，打字时不重画整页，键盘才不会收起来
const finder = {input: el('input', 'find'), list: el('div')};
finder.input.type = 'search';
finder.input.oninput = find;
function find() {
  const flat = t => t.toLowerCase().replace(/[\s\-'’]/g, ''), q = flat(finder.input.value);
  const names = slug => ['zh', 'en'].map(l => DATA.dishes[l].find(d => d[0] === slug)[1]).concat(slug);
  const hits = q ? DATA.dishes[lang].map(d => d[0]).filter(slug => names(slug).some(n => flat(n).includes(q))) : [];
  $('#menu .extra')?.toggleAttribute('hidden', !!q);
  finder.list.replaceChildren(...(hits.length ? [listOf('', hits)] : q ? [el('p', 'hint', DATA.lang[lang].noHit)] : []));
}

// 一组菜：标题和菜名。地图、口感和搜索共用
function listOf(title, slugs) {
  const cfg = DATA.lang[lang];
  return el('div', 'list', ...(title ? [el('h2', '', title, el('small', '', cfg.count.replace('%s', slugs.length)))] : []),
    ...slugs.map(s => dishLink(s)));
}
function step(cls, click, ...kids) {
  const b = el('button', cls, ...kids);
  b.onclick = () => { click(); menu(); scrollTo(0, 0) };
  return b;
}
// 最后一项是现在的位置，前面的都能点回去
function crumbs(...steps) {
  const last = steps.pop();
  return el('div', 'crumbs', ...steps.flatMap(([name, click]) => [step('', click, name), '›']), el('b', '', last[0]));
}

// 口感的方块：底色和一笔画的图案
const TILES = {
  crisp: ['#a8551b', '<path d="M8 70l14-22 12 14 14-30 13 24 12-16 19 30M14 92l12-14 14 12 16-16 14 14 20-10"/>'],
  tender: ['#b0544a', '<path d="M50 12c16 22 26 34 26 50a26 26 0 0 1-52 0c0-16 10-28 26-50zM38 64c0 8 5 13 12 14"/>'],
  melting: ['#6b3226', '<path d="M18 10c12 20-10 34 2 54s-4 22 2 30M40 10c12 20-10 34 2 54s-4 22 2 30M62 10c12 20-10 34 2 54s-4 22 2 30M84 10c12 20-10 34 2 54s-4 22 2 30"/>'],
  saucy: ['#96291c', '<path d="M4 26h92M16 26v34a8 8 0 0 0 16 0V44a8 8 0 0 1 16 0v36a8 8 0 0 0 16 0V50a8 8 0 0 1 16 0v10a6 6 0 0 0 12 0V26"/>'],
  creamy: ['#86683a', '<path d="M52 52c4-6 14-2 12 7s-18 13-26 2 0-32 18-32 34 14 30 34-26 32-44 26S12 64 14 46 34 12 54 12"/>'],
  crunchy: ['#4a7530', '<path d="M50 94V34M50 80C24 80 12 58 14 26c24 2 36 18 36 40M50 72c0-26 12-44 36-48 4 32-10 52-36 54M50 52L32 40M50 60l20-16"/>'],
  chewy: ['#7d5a3a', '<path d="M4 34c18-24 34 24 52 0s26-8 40 0M4 54c18-24 34 24 52 0s26-8 40 0M4 74c18-24 34 24 52 0s26-8 40 0"/>'],
  loose: ['#866010', '<path d="M20 26l8-8M50 20l10 4M80 28l-6 10M26 52l10 4M56 46l-6 10M82 58l-10 4M18 82l8-8M46 78l10 4M78 84l-6-9"/>'],
};

// 地图：世界 → 大洲 → 国家，一层层放大；菜浮在它的来源地上。分的是菜，不是国界
// 轮廓在 DATA.map（scripts/map_shapes.py 生成），每道菜的来源地在 catalog.json 的 place；place 是 null 的归到“各地都有”
const HUES = ['#e3935f', '#7fae7b', '#6fa3c7', '#dcb04a', '#bb88ab', '#5daaa1', '#d27b78', '#9191c8'];
const HUB = {cn: [106, 34.5], fr: [2.4, 46.8], us: [-98, 39]};
// 主界面的六座岛。keep：只留这个范围里的陆地；at：图案和名字的位置（都是地图坐标）；phone、wide：在竖屏、宽屏里占的格子（占宽高的几分之几）
const ISLES = {
  'north-america': {c: '#2f6680', keep: [0, 185, 320, 482], at: [182, 330], phone: [.03, .03, .49, .27], wide: [.03, .06, .32, .4], art: '<path d="M17 26c-3-8 0-19 8-21 8-1 13 6 10 13-2 6-9 10-16 10l-5 4c1 4-3 6-5 3-4 1-5-3-2-5-2-3 2-6 5-3zM28 10c2 1 3 3 3 5"/>'},
  europe: {c: '#66743a', keep: [430, 205, 657, 397], at: [590, 296], phone: [.54, .03, .43, .23], wide: [.38, .06, .27, .3], art: '<path d="M8 18h24v11a5 5 0 0 1-5 5H13a5 5 0 0 1-5-5zM8 22H4v4h4M32 22h4v4h-4M6 18c2-7 26-7 28 0M18 12a2 2 0 1 1 4 0"/>'},
  asia: {c: '#b4492a', keep: [540, 140, 999, 530], at: [748, 326], phone: [.37, .27, .6, .32], wide: [.62, .08, .36, .48], art: '<path d="M5 20h30c0 8-5 12-10 14v2H15v-2C10 32 5 28 5 20zM21 20L33 6M26 20L38 9M10 15c-2-3 2-4 0-8M16 15c-2-3 2-4 0-8"/>'},
  'south-america': {c: '#a8690f', keep: [244, 460, 374, 690], at: [317, 524], phone: [.04, .33, .35, .33], wide: [.13, .5, .2, .45], art: '<path d="M28 12c5 10-4 22-21 23 8-5 11-11 12-17 1-7 6-9 9-6zM27 11c0-3 2-5 6-5"/>'},
  africa: {c: '#7c4362', keep: [418, 386, 622, 606], at: [533, 456], phone: [.1, .69, .42, .28], wide: [.39, .43, .24, .43], art: '<path d="M4 29h32c-1 4-4 6-8 6H12c-4 0-7-2-8-6zM8 29c6-3 9-9 10-17h4c1 8 4 14 10 17M17 12a3 3 0 1 1 6 0M13 23c4 2 10 2 14 0"/>'},
  oceania: {c: '#2b7a6c', keep: [780, 505, 970, 650], at: [842, 567], phone: [.52, .7, .45, .24], wide: [.68, .63, .28, .31], art: '<path d="M5 20h30l-4 13H9zM5 20c1-9 29-9 30 0M13 17l3-4M20 16v-4M27 17l-3-4"/>'},
};
const flat2 = ([lon, lat]) => [(lon + 169) / 360 * 1000, 500 - Math.log(Math.tan(Math.PI / 4 + lat * Math.PI / 360)) * 500 / Math.PI];
const globe = {key: '', view: null, run: 0, last: {}};

function atlas(out, cfg, cat, dishes) {
  const name = p => p[lang].split(/（| \(/)[0];
  const under = p => [p, ...(p.cuisines || []), ...(p.countries || []).flatMap(c => [c, ...(c.cuisines || [])])].map(x => x.id);
  const got = p => dishes.filter(([, d]) => under(p).includes(d.cuisine)).map(([s]) => s);
  const full = r => r.countries.filter(c => got(c).length);
  const deepOf = c => c && DATA.map.deep[c.id] && got(c).length > 1;
  const region = cat.regions.find(r => r.id === spot[0]);
  const country = region?.countries.find(c => c.id === spot[1] && deepOf(c));
  const only = r => full(r).length === 1 && deepOf(full(r)[0]);   // 这个洲只有一个国家有菜，直接放大到它
  if (region) out.push(crumbs([cfg.world, () => { spot = [] }], ...(country && !only(region) ? [[name(region), () => { spot = [region.id] }]] : []), [name(country || region)]));
  else out.push(el('p', 'hint map-hint', cfg.cuisineHint));
  const zoom = r => { spot = only(r) ? [r.id, full(r)[0].id] : [r.id]; menu(); scrollTo(0, 0) };
  const dive = c => { spot = [region.id, c.id]; menu(); scrollTo(0, 0) };
  const cuisineOf = d => cat.regions.flatMap(r => r.countries).flatMap(c => [c, ...(c.cuisines || []).map(x => x.id === 'other' ? {...x, [lang]: c[lang]} : x)]).find(c => c.id === d.cuisine);

  if (!globe.box) {
    globe.box = el('div', 'map');
    globe.box.innerHTML = '<svg class="land" aria-hidden="true"></svg><svg class="isles" aria-hidden="true"></svg><svg class="lines" aria-hidden="true"></svg><div class="pins"></div><div class="deck"></div>';
    [globe.land, globe.isles, globe.lines, globe.pins, globe.deck] = globe.box.children;
    globe.land.innerHTML = '<g>' + DATA.map.world.map(([, , d]) => `<path d="${d}"/>`).join('') + '</g>';
    // 每座岛：挑出范围里的陆地，量出边界
    const ids = cat.regions.map(r => r.id).filter(id => ISLES[id]);
    ids.forEach(id => {
      const isle = ISLES[id], [x0, y0, x1, y1] = isle.keep, box = isle.box = [1e9, 1e9, -1e9, -1e9];
      isle.d = DATA.map.world.filter(([r]) => r === id).flatMap(([, , d]) => d.match(/M[^M]+/g)).filter(part => {
        const n = part.match(/-?[\d.]+/g).map(Number), x = n.filter((_, i) => !(i % 2)), y = n.filter((_, i) => i % 2);
        const b = [Math.min(...x), Math.min(...y), Math.max(...x), Math.max(...y)];
        if (b[0] < x0 || b[1] < y0 || b[2] > x1 || b[3] > y1 || (b[2] - b[0]) * (b[3] - b[1]) < 25) return false;   // 太碎的小岛不画
        box.forEach((v, i) => { box[i] = i < 2 ? Math.min(v, b[i]) : Math.max(v, b[i]) });
        return true;
      }).join('');
    });
    const each = (cls, extra) => ids.map(id => `<path class="${cls}" data-r="${id}" ${extra(id)} d="${ISLES[id].d}"/>`).join('');
    // 水纹：同一条海岸线，由宽到窄叠几层
    globe.isles.innerHTML = '<g class="rings">' + [['#d3e1da', 30], ['#dfe9e3', 27], ['#cbdcd4', 18], ['#dfe9e3', 15], ['#fffaf0', 6]].map(([c, w]) => each('', () => `stroke="${c}" stroke-width="${w}"`)).join('') + '</g>' + each('isle', id => `style="--c:${ISLES[id].c}"`);
  }
  const layer = (id, html) => globe.land.querySelector(`[data-layer="${id}"]`) || (globe.land.insertAdjacentHTML('beforeend', `<g class="layer" data-layer="${id}">${html()}</g>`), globe.land.lastChild);
  const hue = {};
  if (region) full(region).forEach((c, i) => { hue[c.id] = HUES[i % 8] });
  globe.isles.onclick = e => {
    const r = cat.regions.find(r => r.id === e.target.dataset.r);
    if (r && !region && got(r).length) zoom(r);
  };
  const near = region && layer(region.id, () => DATA.map.near[region.id].map(([, id, d]) => `<path data-c="${id}" class="${hue[id] ? 'has' : ''}" style="--c:${hue[id] || ''}" d="${d}"/>`).join('')
    + full(region).filter(c => !deepOf(c)).flatMap(got).map(s => [s, cat.dishes[s].place?.area]).filter(([, a]) => DATA.map.areas[a]).map(([s, a]) =>
      `<path class="area" data-s="${s}" style="--c:${hue[full(region).find(c => got(c).includes(s)).id]}" d="${DATA.map.areas[a]}"/>`).join(''));
  const tint = {};
  if (country) DATA.map.deep[country.id].filter(([a]) => a && got(country).some(s => cat.dishes[s].place?.area === a)).forEach(([a], i) => { tint[a] = HUES[i % 8] });
  const deep = country && layer(country.id, () => DATA.map.deep[country.id].map(([a, d]) => `<path data-a="${a}" class="${tint[a] ? 'has' : 'home'}" style="--c:${tint[a] || ''}" d="${d}"/>`).join(''));

  // 这一层上浮着什么
  const items = [], loose = [], whereOf = (s, place) => [name(cuisineOf(cat.dishes[s])), place].join(' · ');
  if (region) (country ? [country] : full(region)).forEach(c => {
    if (!country && deepOf(c)) return items.push({at: HUB[c.id], text: name(c), count: got(c).length, color: hue[c.id], open: () => dive(c)});
    got(c).forEach(s => {
      const {place} = cat.dishes[s];
      place ? items.push({at: place.at, slug: s, color: tint[place.area] || hue[c.id], where: whereOf(s, place[lang])}) : loose.push({slug: s, color: hue[c.id], where: whereOf(s, cfg.everywhere)});
    });
  });
  // 卡片从西到东排，往右滑地图上也往右走；各地都有的没有点，排在最后
  const cards = [...items.sort((a, b) => !!a.slug - !!b.slug || a.at[0] - b.at[0]), ...loose];
  globe.land.onclick = e => {
    const path = e.target.closest('path');
    if (!path) { fold(); return card() }
    if (!region) return;
    const c = full(region).find(c => c.id === path.dataset.c);
    if (!country && deepOf(c)) return dive(c);
    const hit = items.find(i => i.slug && (path.dataset.s ? i.slug === path.dataset.s : path.dataset.a ? cat.dishes[i.slug].place.area === path.dataset.a : c && got(c).includes(i.slug)));
    card();
    if (!hit) return fold();
    pick(hit);
    if (!globe.mouse) grow(hit);
  };

  // 鼠标停在菜名上弹出的小卡片：上面一条色带以后放图片，现在放名字
  let timer;
  const title = s => DATA.dishes[lang].find(d => d[0] === s)[1].split(/（| \(|, /)[0];
  function card(item) {
    clearTimeout(timer);
    globe.pins.querySelector('.bubble')?.remove();
    if (!item) return;
    const face = dishFace(item.slug), box = el('a', 'bubble', el('span', 'photo', el('b', '', title(item.slug))), el('span', 'where', item.where, face.querySelector('.tags')), face.querySelector('.intro'));
    box.href = `#${lang}-r-${item.slug}`;
    box.style.setProperty('--c', item.color);
    box.onpointerenter = () => clearTimeout(timer);
    box.onpointerleave = e => { if (e.pointerType === 'mouse') timer = setTimeout(card, 250) };
    globe.pins.append(box);
    const W = globe.box.clientWidth, H = globe.H, b = item.button, w = box.offsetWidth, h = box.offsetHeight;
    const low = b.offsetTop + b.offsetHeight + 8, high = b.offsetTop - h - 8;
    box.style.left = Math.max(10, Math.min(W - w - 10, b.offsetLeft + b.offsetWidth / 2 - w / 2)) + 'px';
    box.style.top = (low + h < H - 8 ? low : high > 8 ? high : b.offsetTop > H / 2 ? 8 : H - h - 8) + 'px';
  }

  // 地图底部一排横滑的卡片：滑到哪张，地图上哪道菜变色；点地图上的菜，卡片滑过去
  const mark = item => {
    globe.last[globe.key] = cards.indexOf(item);
    items.forEach(i => i.button?.classList.toggle('on', i === item));
    globe.active = item;
  };
  const middle = i => i.card.offsetLeft + i.card.offsetWidth / 2 - globe.deck.clientWidth / 2;
  function pick(item, behavior = 'smooth') {
    globe.aim = item;
    mark(item);
    globe.deck.scrollTo({left: middle(item), behavior});
  }
  // 手机上没有悬停：滑到正中的卡片自己往上长高，露出完整介绍，地图上对应的菜同时变色；点地图空白处收起，点卡片进菜谱。
  // 菜名会被挡住时，地图往上让一让
  const lift = d => [globe.land, globe.lines, globe.pins].forEach(x => { x.style.transform = d ? `translateY(${-d}px)` : '' });
  function shrink() {
    clearTimeout(globe.rest);
    const c = globe.deck.querySelector('.tall');
    if (c) { c.classList.remove('tall'); c.style.height = c.querySelector('.intro').style.webkitLineClamp = '' }
    lift(0);
  }
  const fold = () => { shrink(); globe.shut = globe.active };   // 自己收起的，换一张之前不再弹开
  function grow(item) {
    globe.shut = null;
    if (item.card.classList.contains('tall')) return;
    shrink();
    const c = item.card, b = item.button;
    c.classList.add('tall');
    c.style.height = 'auto';
    // 最多占地图的三分之二，菜名一定还看得见；介绍再长就在末尾省略
    const text = c.querySelector('.intro'), room = Math.min(globe.H * .66, globe.H - 130) - (text.offsetTop - c.offsetTop) - 14;
    text.style.webkitLineClamp = Math.max(2, Math.floor(room / parseFloat(getComputedStyle(text).lineHeight)));
    const h = c.offsetHeight + 12;
    c.style.height = '122px';
    c.offsetHeight;
    c.style.height = h + 'px';
    if (b) lift(Math.max(0, Math.round(b.offsetTop + b.offsetHeight + 14 - (globe.H - h - 12))));
  }
  // 手指离开、停稳了才换高矮：滑动途中一改高度，iPhone 会把卡片拉回原位
  const settle = wait => {
    clearTimeout(globe.rest);
    if (globe.touch) return;
    const from = globe.deck.scrollLeft;
    globe.rest = setTimeout(() => {
      const i = globe.active, at = globe.deck.scrollLeft;
      if (globe.mouse || i === globe.shut || !i?.card?.isConnected) return;
      if (Math.abs(at - middle(i)) < 3) return grow(i);
      if (at === from) globe.deck.scrollTo({left: middle(i), behavior: 'smooth'});   // 停在半路，先对齐
      settle(140);
    }, wait);
  };
  globe.mouse ??= matchMedia('(hover: hover)').matches;
  globe.box.onpointerdown = e => { globe.mouse = e.pointerType === 'mouse' };
  globe.deck.replaceChildren(...(region ? cards : []).map(i => {
    const face = i.slug && dishFace(i.slug);
    const c = i.card = el('a', 'dish', el('span', 'photo', el('b', '', i.text || title(i.slug))),
      ...(face ? [el('span', 'where', el('span', '', i.where), face.querySelector('.tags')), face.querySelector('.intro')] : [el('span', 'where', cfg.count.replace('%s', i.count)), el('span', 'intro', got(full(region).find(c => name(c) === i.text)).map(title).join(cfg.sep))]));
    c.draggable = false;
    c.style.setProperty('--c', i.color);
    c.href = i.slug ? `#${lang}-r-${i.slug}` : `#${lang}-home`;
    if (i.open) c.onclick = e => { e.preventDefault(); e.stopPropagation(); i.open() };
    return c;
  }));
  globe.deck.hidden = !region;
  globe.deck.onscroll = () => {
    if (!region || !cards.length || !globe.deck.clientWidth) return;
    const near = cards.reduce((a, b) => Math.abs(middle(b) - globe.deck.scrollLeft) < Math.abs(middle(a) - globe.deck.scrollLeft) ? b : a);
    if (globe.aim && near !== globe.aim) return;   // 正滑向点中的那张，路过的不算
    globe.aim = null;
    if (near !== globe.active) { mark(near); globe.shut = null }
    settle(140);
  };
  globe.deck.onpointerdown = () => { globe.aim = null };
  globe.touch = false;
  globe.deck.ontouchstart = () => { globe.touch = true; clearTimeout(globe.rest) };
  globe.deck.ontouchend = globe.deck.ontouchcancel = e => { globe.touch = e.touches.length > 0; settle(140) };
  // 卡片旁边的空白也能滑；在那里点一下，算点在下面的地图上
  globe.deck.onclick = e => {
    if (e.target !== globe.deck) return;
    const under = document.elementsFromPoint(e.clientX, e.clientY).find(x => globe.box.contains(x) && !globe.deck.contains(x));
    under?.dispatchEvent(new MouseEvent('click', {bubbles: true, cancelable: true, detail: 1}));
  };
  globe.deck.onwheel = e => { globe.aim = null; if (Math.abs(e.deltaY) > Math.abs(e.deltaX)) { e.preventDefault(); globe.deck.scrollLeft += e.deltaY } };

  // 名字围着自己的点找空位，不互相挡住；离得远就连一条线
  function pins(W, full, H, view) {
    const px = at => { const [x, y] = flat2(at); return [(x - view[0]) / view[2] * W, (y - view[1]) / view[3] * full] };
    globe.pins.classList.remove('tight');
    globe.pins.replaceChildren(...items.map(i => {
      const b = i.button = el('button', 'pin' + (i.slug ? ' food' : ''), i.text || title(i.slug), ...(i.count ? [el('small', '', String(i.count))] : []));
      b.onclick = e => {
        if (i.open) return i.open();
        if (!globe.mouse || !e.detail) { pick(i); return grow(i) }
        card();
        location.hash = `#${lang}-r-${i.slug}`;
      };
      if (!i.open) {
        b.onpointerenter = e => { if (e.pointerType === 'mouse') card(i) };
        b.onpointerleave = e => { if (e.pointerType === 'mouse') timer = setTimeout(card, 250) };
      }
      return b;
    }));
    const dots = items.map(i => px(i.at)), sizes = items.map(i => [i.button.offsetWidth, i.button.offsetHeight]), fixed = [], food = [];
    const put = (i, x, y) => { i.button.style.left = x + 'px'; i.button.style.top = y + 'px' };
    items.forEach((i, n) => {
      if (i.slug) return food.push(n);
      const [x, y] = dots[n], [w, h] = sizes[n], X = Math.max(6, Math.min(W - w - 6, x - w / 2)), Y = Math.max(6, Math.min(H - h - 6, y - h / 2));
      put(i, X, Y);
      fixed.push([X, Y, X + w, Y + h]);
    });
    // 换几种先后顺序各排一遍，留下离点最近、都不打架的那种
    const arrange = order => {
      const taken = [...fixed], spots = [];
      let far = 0;
      for (const n of order) {
        const [x, y] = dots[n], [w, h] = sizes[n];
        let best;
        for (let r = 10; r < 190 && !best; r += 12) for (let k = 0; k < 16 && !best; k++) {
          const a = k * Math.PI / 8, X = x + Math.cos(a) * (r + w / 2) - w / 2, Y = y + Math.sin(a) * (r + h / 2) - h / 2;
          if (X >= 4 && Y >= 4 && X + w <= W - 4 && Y + h <= H - 4 && !taken.some(t => X - 4 < t[2] && t[0] < X + w + 4 && Y - 4 < t[3] && t[1] < Y + h + 4)
            && !food.some(m => { const [u, v] = dots[m]; return u > X - 6 && u < X + w + 6 && v > Y - 6 && v < Y + h + 6 })) { best = [X, Y]; far += r * r }
        }
        if (!best) { best = [Math.max(4, Math.min(W - w - 4, x + 8)), Math.max(4, Math.min(H - h - 4, y + 8))]; far += 1e6 }
        taken.push([best[0], best[1], best[0] + w, best[1] + h]);
        spots.push([n, ...best]);
      }
      return {far, spots};
    };
    const best = () => {
      let good = arrange(food), seed = 7;
      for (let k = 0; k < 60; k++) {
        const order = [...food];
        for (let i = order.length - 1; i > 0; i--) { seed = seed * 16807 % 2147483647; const j = seed % (i + 1); [order[i], order[j]] = [order[j], order[i]] }
        const next = arrange(order);
        if (next.far < good.far) good = next;
      }
      return good;
    };
    // 小屏幕排不下，就把名字缩小一点再排
    let good = best();
    if (good.far >= 1e6) {
      globe.pins.classList.add('tight');
      items.forEach((i, n) => { sizes[n] = [i.button.offsetWidth, i.button.offsetHeight] });
      good = best();
    }
    let lines = '';
    good.spots.forEach(([n, X, Y]) => {
      const [x, y] = dots[n], [w, h] = sizes[n];
      put(items[n], X, Y);
      lines += `<path d="M${x} ${y}L${Math.max(X + 6, Math.min(X + w - 6, x))} ${Math.max(Y + 6, Math.min(Y + h - 6, y))}"/><circle cx="${x}" cy="${y}" r="4"/>`;
    });
    globe.lines.innerHTML = lines;
  }

  globe.show = still => {
    const key = country?.id || region?.id || 'world', f = DATA.map.frames[key], W = globe.box.clientWidth;
    if (!W) return;
    // 从地图上边到底部栏之间全用上，每一层都一样高
    shrink();
    const room = Math.max(320, innerHeight - globe.box.getBoundingClientRect().top - scrollY - $('#bar').offsetHeight - 14), pad = 14;
    const H = globe.H = Math.round(Math.min(room, W * 1.8)), run = ++globe.run, moved = globe.key !== key, was = globe.region, from = globe.view;
    globe.box.style.height = H + 'px';
    globe.box.style.marginBottom = $('#bar').offsetHeight + 12 - parseFloat(getComputedStyle(document.body).paddingBottom) + 'px';
    // 六座岛各就各位；home 把真地图上的一块画面，换算成它在岛上的位置
    const spots = {};
    Object.entries(ISLES).forEach(([id, {box, phone, wide}]) => {
      if (!box) return;
      const [x, y, w, h] = W < 600 ? phone : wide, k = Math.min(w * W / (box[2] - box[0]), h * H / (box[3] - box[1]));
      const dx = (x + w / 2) * W - (box[0] + box[2]) / 2 * k, dy = (y + h / 2) * H - (box[1] + box[3]) / 2 * k;
      spots[id] = [k, dx, dy];
      globe.isles.querySelectorAll(`[data-r="${id}"]`).forEach(p => p.setAttribute('transform', `translate(${dx} ${dy}) scale(${k})`));
    });
    const home = (id, v) => { const [k, dx, dy] = spots[id]; return [dx + v[0] * k, dy + v[1] * k, v[2] * k, v[3] * k] };
    // 岛图和真地图永远对准同一块地方，换图时只见淡入淡出，不见跳动
    const view = (svg, v) => svg.setAttribute('viewBox', v.join(' '));
    const sail = (v, id) => { view(globe.isles, v); if (id) { const [k, dx, dy] = spots[id]; view(globe.land, [(v[0] - dx) / k, (v[1] - dy) / k, v[2] / k, v[3] / k]) } };
    const look = v => { view(globe.land, v); view(globe.isles, home(region.id, v)) };
    const port = id => { const [k, dx, dy] = spots[id], {at} = ISLES[id]; return [dx + at[0] * k, dy + at[1] * k] };
    const free = H - 144, sea = [0, 0, W, H];   // 底下 144 px 留给卡片
    const s = Math.min((W - pad * 2) / f[2], (free - pad * 2) / f[3]), to = [f[0] + f[2] / 2 - W / s / 2, f[1] + f[3] / 2 - free / s / 2, W / s, H / s];
    globe.key = key;
    globe.region = region?.id;
    globe.view = to;
    globe.lines.setAttribute('viewBox', `0 0 ${W} ${H}`);
    globe.land.querySelectorAll('.layer').forEach(g => { g.classList.toggle('on', g === near || g === deep); g.classList.toggle('back', !!deep && g === near) });
    const done = () => {
      globe.run++;
      globe.box.classList.remove('moving');
      globe.box.classList.toggle('sea', !region);
      region ? look(to) : sail(sea, was);
      if (!region) {
        globe.lines.innerHTML = '';
        return globe.pins.replaceChildren(...cat.regions.filter(r => spots[r.id] && got(r).length).map(r => {
          const b = el('button', 'port'), [x, y] = port(r.id);
          b.innerHTML = `<svg viewBox="0 0 40 40" aria-hidden="true">${ISLES[r.id].art}</svg>`;
          b.append(...name(r).split(' ').map(word => el('span', '', word)));
          b.setAttribute('aria-label', name(r) + cfg.sep + cfg.count.replace('%s', got(r).length));
          const {box, c} = ISLES[r.id];
          b.style.cssText = `left:${x}px;top:${y}px;--c:${c};font-size:${Math.max(13, Math.min(24, Math.sqrt((box[2] - box[0]) * (box[3] - box[1])) * spots[r.id][0] * .112))}px`;   // 岛大字就大
          b.onclick = () => zoom(r);
          return b;
        }));
      }
      pins(W, H, free, to);
      if (cards.length) { pick(cards[globe.last[key]] || cards[0], 'instant'); settle(250) }
    };
    if (still || !moved || !from || document.hidden || matchMedia('(prefers-reduced-motion: reduce)').matches) return done();
    globe.pins.replaceChildren();
    globe.lines.innerHTML = '';
    // 进出大洲时动的是岛那张图，到位后换成真地图，两张正好重合；大洲和国家之间动的是真地图
    const inland = region && was, move = inland ? look : v => sail(v, region?.id || was);
    const a = !was ? sea : region ? from : home(was, from), b = region && !was ? home(region.id, to) : region ? to : sea;
    globe.box.classList.add('moving');
    globe.box.classList.toggle('sea', !inland);
    const time = Math.min(720, 360 + 180 * Math.abs(Math.log(b[2] / a[2])));
    let start;
    const frame = now => {
      if (run !== globe.run) return;
      start ??= now;
      const t = Math.min(1, (now - start) / time), k = t * t * (3 - 2 * t);
      const w = a[2] * (b[2] / a[2]) ** k, part = Math.abs(b[2] - a[2]) < 1 ? k : (a[2] - w) / (a[2] - b[2]), h = w * H / W;
      const mid = i => a[i] + a[i + 2] / 2 + (b[i] + b[i + 2] / 2 - a[i] - a[i + 2] / 2) * part;
      move([mid(0) - w / 2, mid(1) - h / 2, w, h]);
      t < 1 ? requestAnimationFrame(frame) : done();
    };
    frame(performance.now());
    setTimeout(() => { if (run === globe.run) done() }, time + 200);  // 动画被浏览器停住时，直接到位
  };
  out.push(globe.box);
}
addEventListener('resize', () => { if (globe.box?.isConnected) globe.show(true) });

function menu() {
  const cfg = DATA.lang[lang], cat = DATA.catalog, dishes = Object.entries(cat.dishes), out = [];
  finder.input.placeholder = cfg.find;
  finder.input.setAttribute('aria-label', cfg.find);
  bar();
  $('#fold').hidden = tab !== 'food';  // 只有“材料”这一格有能收起的块
  if (tab === 'find') {
    out.push(finder.input, finder.list);
  } else if (tab === 'texture') {
    const got = id => dishes.filter(([, d]) => d.texture.includes(id)).map(([s]) => s);
    const t = cat.textures.find(t => t.id === feel);
    if (t) out.push(crumbs([cfg.byTexture, () => { feel = '' }], [t[lang]]), listOf(t[lang], got(t.id)));
    else out.push(el('p', 'hint', cfg.textureHint), el('div', 'tiles', ...cat.textures.map(t => {
      const [color, art] = TILES[t.id] || ['#7a5a45', ''];
      const b = step('tile', () => { feel = t.id }, el('b', '', t[lang]), el('small', '', cfg.count.replace('%s', got(t.id).length)));
      b.style.background = color;
      b.insertAdjacentHTML('afterbegin', `<svg viewBox="0 0 100 100" aria-hidden="true">${art}</svg>`);
      return b;
    })));
  } else if (tab === 'cuisine') {
    atlas(out, cfg, cat, dishes);
  } else {
    out.push(el('p', 'hint', cfg.foodHint), el('h3', '', cfg.mains));
    const uses = (d, id) => d.ingredients.includes(id) || d.seasonings.some(x => x.replace('?', '') === id);
    const names = {}, parts = {}, pickedParts = i => parts[i].filter(p => picked.has(i + '/' + p.id));
    cat.ingredients.forEach(g => {
      const row = el('div', 'chips');
      g.items.forEach(i => {
        names[i.id] = i[lang];
        parts[i.id] = (i.parts || []).flatMap(p => p.items);
        row.append(chip(i, i.id, dishes.some(([, d]) => uses(d, i.id)), parts[i.id].length));
      });
      const kids = [row];
      // 选了肉，再选部位；不选部位就当作不确定，照样匹配
      g.items.filter(i => picked.has(i.id) && i.parts).forEach(i => {
        const used = p => dishes.some(([, d]) => d.parts?.[i.id]?.[p.id]);
        const chips = list => el('div', 'chips', ...list.map(p => chip(p, i.id + '/' + p.id, used(p), true)));
        kids.push(el('div', 'parts', el('p', 'hint', cfg.part.replace('%s', i[lang])), ...i.parts.map(p => p[lang]
          ? group(i.id + p.en, p[lang], p.items.filter(x => picked.has(i.id + '/' + x.id)).map(x => x[lang]).join(cfg.sep), chips(p.items))
          : chips(p.items))));
      });
      // 收起来也看得见选了什么
      out.push(group(g.en, g[lang], g.items.filter(i => picked.has(i.id)).map(i => i[lang]).join(cfg.sep), ...kids));
    });
    out.push(el('h3', '', cfg.pantry));
    cat.seasonings.forEach(g => {
      g.items.forEach(i => { names[i.id] = i[lang].split(/（| \(/)[0] });
      const mine = g.items.filter(i => picked.has(i.id)).map(i => names[i.id]);
      out.push(group(g.en, g[lang], mine.join(cfg.sep), el('div', 'chips', ...g.items.map(i => chip(i, i.id, dishes.some(([, d]) => uses(d, i.id)))))));
    });
    // 一样调料都没点，就列出全部；点过了，只写还差的，能省的放后面
    const anySpice = [...picked].some(i => spiceIds.has(i));
    const lack = d => d.seasonings.filter(i => !picked.has(i.replace('?', '')));
    const must = d => lack(d).filter(i => !i.endsWith('?')), label = list => list.map(i => names[i.replace('?', '')].replaceAll(cfg.sep, lang === 'zh' ? '或' : ' or ')).join(cfg.sep);
    const spiceNote = d => {
      if (!anySpice) return cfg.season + label(d.seasonings);
      const skip = lack(d).filter(i => i.endsWith('?'));
      return [must(d).length ? cfg.seasonNeed + label(must(d)) : cfg.seasonAll, ...(skip.length ? [cfg.seasonSkip + label(skip)] : [])].join(' · ');
    };
    // 部位合适才算“已有”。还要买的，写出哪些部位能用
    const fits = (d, i) => pickedParts(i).filter(p => !d.parts?.[i] || d.parts[i][p.id]);
    const has = (d, i) => picked.has(i) && (!pickedParts(i).length || fits(d, i).length > 0);
    const haveName = (d, i) => fits(d, i).map(p => p[lang]).join(cfg.sep) || names[i];
    const needName = (d, i) => {
      const ok = parts[i].filter(p => d.parts?.[i]?.[p.id]).map(p => p[lang]).join(cfg.sep);
      return names[i] + (ok ? (lang === 'zh' ? `（${ok}）` : ` (${ok})`) : '');
    };
    // 手上有首选部位时，不用再提替代部位
    const tips = d => d.ingredients.filter(i => has(d, i)).flatMap(i => {
      const t = fits(d, i).map(p => d.parts?.[i]?.[p.id]?.[lang]);
      return t.every(Boolean) ? t : [];
    });
    const hits = dishes.map(([s, d]) => [s, d, d.ingredients.filter(i => has(d, i)), d.ingredients.filter(i => !has(d, i))])
      .filter(h => h[2].length).sort((a, b) => a[3].length - b[3].length || (anySpice ? must(a[1]).length - must(b[1]).length : 0));
    // 还没点主料就什么都不写
    if ([...picked].some(i => !spiceIds.has(i))) out.push(el('h3', '', cfg.results));
    if (hits.length) out.push(...hits.map(([s, d, have, need]) => {
      const link = dishLink(s, need.length ? cfg.have + have.map(i => haveName(d, i)).join(cfg.sep) + ' · ' + cfg.need + need.map(i => needName(d, i)).join(cfg.sep) : cfg.all);
      link.append(el('small', 'note', spiceNote(d)));
      tips(d).forEach(t => link.append(el('small', 'tip', t)));
      return link;
    }));
    else if ([...picked].some(i => !spiceIds.has(i))) out.push(el('p', 'hint', cfg.noDish));
  }
  const extra = el('a', 'dish extra', el('b', '', cfg.course));
  extra.href = `#${lang}-course`;
  $('#menu').replaceChildren(el('h1', '', "Don't Cook Blind"), ...out, ...(tab === 'find' ? [extra] : []));
  if (tab === 'find') find();
  if (tab === 'cuisine') globe.show();
}

// Course：自己挑四道或六道，连成一套。每一格有一个类型（只是位置的名字，放什么菜都行）和一道菜
const SIZES = {4: ['starter', 'soup', 'main', 'dessert'], 6: ['starter', 'soup', 'salad', 'main', 'side', 'dessert']};
let page = 'home';      // dish 是空的时候，看的是目录还是 course
let course = {size: 4, slots: {}};
try {
  const old = JSON.parse(store.get('course'));
  if (SIZES[old.size]) course = old;
} catch (e) {}
const kindIds = DATA.catalog.courses.map(c => c.id);
for (const n in SIZES) {  // 存过的可能对不上现在的菜，坏的那一格清空
  const old = Array.isArray(course.slots?.[n]) ? course.slots[n] : [];
  (course.slots ||= {})[n] = SIZES[n].map((type, i) => ({
    type: kindIds.includes(old[i]?.type) ? old[i].type : type,
    dish: DATA.catalog.dishes[old[i]?.dish] ? old[i].dish : ''}));
}
let slot = -1, changing = false;  // 点开的是第几格；是不是正在换菜。默认全部收起

function resize(n) {
  const before = course.slots[course.size], after = course.slots[n];
  if (!after.some(s => s.dish)) {  // 换成四道或六道时，把选好的带过去：先放同类型的格子，再放空格子
    const left = before.filter(s => s.dish).filter(s => {
      const same = after.find(x => !x.dish && x.type === s.type);
      if (same) same.dish = s.dish;
      return !same;
    });
    left.forEach(s => { const free = after.find(x => !x.dish); if (free) Object.assign(free, s) });
  }
  course.size = n;
  slot = -1;
}

function coursePage() {
  const cfg = DATA.lang[lang], cat = DATA.catalog, slots = course.slots[course.size], out = [];
  const title = slug => DATA.dishes[lang].find(d => d[0] === slug)[1];
  const kindName = id => cat.courses.find(c => c.id === id)[lang];
  // 拿别的菜顶上时，写这道菜本来的类型，不会把红烧肉标成甜点
  const label = s => kindName(!s.dish || cat.dishes[s.dish].course.includes(s.type) ? s.type : cat.dishes[s.dish].course[0]);
  const act = (text, click, off) => {
    const b = el('button', '', text);
    b.disabled = !!off;
    b.onclick = () => { click(); store.set('course', JSON.stringify(course)); coursePage() };
    return b;
  };
  // 选菜的小板块，也都收着
  const fold = (name, count, ...kids) => el('details', 'place', el('summary', '', el('b', '', name), el('small', '', count ? cfg.count.replace('%s', count) : '')), ...kids);
  const all = Object.entries(cat.dishes);
  const ofKind = id => all.filter(([, d]) => d.course.includes(id));
  const dishButton = (s, slug) => {
    const at = slots.findIndex(x => x.dish === slug);
    const b = act('', () => { s.dish = slug; slot = -1 }, at >= 0);
    b.className = 'dish';
    b.append(dishFace(slug));
    if (at >= 0) b.append(el('small', '', cfg.courseUsed.replace('%s', at + 1)));
    return b;
  };
  // 一类里的菜：三道以内直接列，多了按国家收起来
  const dishList = (s, id) => {
    const list = ofKind(id);
    if (list.length <= 3) return list.map(([slug]) => dishButton(s, slug));
    return cat.regions.flatMap(r => r.countries).map(c => {
      const ids = [c.id, ...(c.cuisines || []).map(x => x.id)], here = list.filter(([, d]) => ids.includes(d.cuisine));
      return here.length && fold(c[lang], here.length, ...here.map(([slug]) => dishButton(s, slug)));
    }).filter(Boolean);
  };
  out.push(el('h1', '', cfg.course));
  out.push(el('div', 'tabs', ...Object.keys(SIZES).map(n => {
    const b = act(cfg.courseSize.replace('%s', n), () => { if (+n !== course.size) resize(+n) });
    b.className = +n === course.size ? 'on' : '';
    b.setAttribute('aria-pressed', +n === course.size);
    return b;
  })));
  const got = slots.filter(s => s.dish).length;

  const chain = el('ol', 'chain', ...slots.map((s, i) => {
    const head = act('', () => { slot = slot === i ? -1 : i; changing = false });
    head.append(el('small', '', label(s)), el('b', '', s.dish ? title(s.dish) : cfg.courseEmpty));
    head.setAttribute('aria-expanded', slot === i);
    const box = el('div', 'slot', head);
    if (slot === i && s.dish) {
      const open = el('a', '', cfg.courseOpen);
      open.href = `#${lang}-r-${s.dish}`;
      const arrow = (sign, name, to) => {
        const b = act(sign, () => { [slots[i], slots[to]] = [slots[to], slots[i]]; slot = to }, !slots[to]);
        b.title = name;
        b.setAttribute('aria-label', name);
        return b;
      };
      box.append(el('div', 'acts', open, act(cfg.courseChange, () => { changing = !changing }), arrow('↑', cfg.courseUp, i - 1),
        arrow('↓', cfg.courseDown, i + 1), act(cfg.courseRemove, () => { s.dish = ''; slot = -1 })));
    }
    if (slot === i && (!s.dish || changing)) {
      const own = dishList(s, s.type);
      const others = cat.courses.filter(c => c.id !== s.type && ofKind(c.id).length).map(c => fold(c[lang], ofKind(c.id).length, ...dishList(s, c.id)));
      box.append(el('div', 'choose', ...(own.length ? [...own, fold(cfg.courseType, 0, ...others)] : [el('p', 'hint', cfg.courseNone), ...others])));
    }
    return el('li', s.dish ? 'full' : 'empty', el('span', 'num', String(i + 1)), box);
  }));
  out.push(chain);
  if (got === slots.length) {
    const copy = el('button', '', cfg.courseCopy);
    copy.onclick = () => openText(cfg.course + '\n\n' + slots.map((s, i) => `${i + 1}. ${label(s)}${cfg.colon}${title(s.dish)}`).join('\n') + '\n');
    out.push(el('div', 'done', el('b', '', cfg.courseDone), el('p', '', slots.map(s => title(s.dish).split(/（| \(|, /)[0]).join(' → ')), el('div', 'acts', copy)));
  }
  if (got) out.push(el('div', 'acts', act(cfg.courseClear, () => {
    course.slots[course.size] = SIZES[course.size].map(type => ({type, dish: ''}));
    slot = -1;
  })));
  const at = slot < 0 ? coursePage.last : slot, moved = coursePage.last !== slot;
  coursePage.last = slot;
  $('#menu').replaceChildren(...out);
  // 上面的格子收起来以后，点的那一格不要跑出屏幕
  if (moved && at >= 0) chain.children[at]?.querySelector('button').scrollIntoView({block: 'nearest'});
}

// 卡的“一句话”下面，马上接这道菜自己的例子；通用的例子收进“别的菜里”
function here(card) {
  const cfg = DATA.lang[lang], uses = DATA.uses[lang][dish][card.id.slice(5)];
  card.querySelector('.here')?.remove();
  const more = card.querySelector('details>summary[data-eg]') ||
    [...card.querySelectorAll('details>summary')].find(s => ['例子', 'Examples'].includes(s.textContent));
  more.dataset.eg ||= more.textContent;
  more.textContent = uses ? cfg.others : more.dataset.eg;
  if (!uses) return;
  const box = el('div', 'here', el('b', '', cfg.here));
  uses.forEach(([step, text]) => {
    const p = el('p');
    p.innerHTML = text;
    if (uses.length > 1) p.prepend(el('small', '', step));
    box.append(p);
  });
  card.querySelector('p').after(box);
}

function show() {
  document.documentElement.lang = lang;
  document.querySelectorAll('main,section').forEach(e => {
    e.hidden = !dish || (e.id !== `${lang}-r-${dish}` && e.id !== `${lang}-cards`);
  });
  // 原理卡放在“备查”前面，只留这道菜用到的
  if (dish) [...$(`#${lang}-r-${dish}`).querySelectorAll('h2')].find(h => h.textContent === DATA.lang[lang].ref).before($(`#${lang}-cards`));
  if (dish) document.querySelectorAll(`#${lang}-cards>details`).forEach(c => {
    c.hidden = !$(`#${lang}-r-${dish}`).querySelector(`a[href="#${c.id}"]`);
    if (!c.hidden) here(c);
  });
  $('#menu').hidden = !!dish;
  $('#bar').hidden = !!dish || page !== 'home';
  $('#md').hidden = !dish;
  $('#home').hidden = !dish && page === 'home';
  // 从 course 点进来的菜，返回时回到 course
  $('#home').textContent = '‹ ' + (dish && page === 'course' ? 'Course' : DATA.lang[lang].home);
  $('#fold').textContent = DATA.lang[lang].fold;
  $('#fold').hidden = false;
  $('#md').textContent = DATA.lang[lang].forAI;
  $('#lang').textContent = DATA.lang[lang === 'zh' ? 'en' : 'zh'].name;
  if (!dish) page === 'course' ? coursePage() : menu();
}

// 手机预览等沙盒环境会禁止改地址栏，所以切换只靠内存里的状态，地址栏能改就顺便改
function go(hash, keepScroll) {
  const home = hash.match(/^#(zh|en)-(home|course)$/);
  if (home) {
    lang = home[1];
    if (dish || page !== home[2]) slot = -1;  // 从别处进来，全部收起；只是换语言就不动
    page = home[2];
    coursePage.last = slot;
    dish = '';
    store.set('lang', lang);
    try { history.replaceState(null, '', hash) } catch (err) {}
    const at = scrollY;
    show();
    return scrollTo(0, keepScroll ? at : 0);
  }
  const m = hash.match(/^#(zh|en)-([rp])-(.+)$/), e = m && document.getElementById(hash.slice(1));
  if (!e) return show();
  lang = m[1];
  // 从目录进菜谱留一条记录，手机上滑一下就能退回目录；其他跳转不留，免得要退很多次
  const step = !dish && location.hash !== hash ? 'pushState' : 'replaceState';
  if (m[2] === 'r') dish = m[3];
  else if (!dish) dish = DATA.dishes.zh[0][0];
  store.set('lang', lang);
  try { history[step](null, '', hash) } catch (err) {}
  const y = scrollY;
  document.getElementById(`${lang}-r-${dish}`).sync();
  show();
  if (m[2] === 'p') { e.hidden = false; e.open = true; e.scrollIntoView() } else scrollTo(0, keepScroll ? y : 0);
}

document.querySelectorAll('main').forEach(setup);
$('#home').onclick = () => go(`#${lang}-${dish ? page : 'home'}`);
$('#lang').onclick = () => {
  const to = lang === 'zh' ? 'en' : 'zh';
  go(dish ? `#${to}-r-${dish}` : `#${to}-${page}`, true);
};
// 全部收起：回到刚打开时的样子，停在正在看的那一块；选好的设备和材料不动
$('#fold').onclick = () => {
  const top = $('nav').getBoundingClientRect().bottom + 1;
  const root = dish ? $(`#${lang}-r-${dish}`) : $('#menu');
  // 最外层的块里，正好在屏幕上方的那一块；原理卡再往里找一层
  const at = box => [...box.children].find(e => e.getBoundingClientRect().height && e.getBoundingClientRect().bottom > top);
  let here = at(root), i = -1;
  if (here?.tagName === 'SECTION') here = at(here) || here;
  root.querySelectorAll('details[open]').forEach(d => { d.open = false });
  for (const k in folds) delete folds[k];
  if (!dish) {
    i = [...root.children].indexOf(here);
    slot = -1;
    page === 'course' ? coursePage() : menu();
    here = root.children[i];
  }
  if (here && here.getBoundingClientRect().top < top) scrollBy(0, here.getBoundingClientRect().top - top - 8);
};
const dialog = $('dialog'), area = $('textarea');
function openText(text) {
  const cfg = DATA.lang[lang];
  area.value = text;
  $('#copy').textContent = cfg.copy;
  $('#close').textContent = cfg.close;
  dialog.showModal();
  area.scrollTop = 0;
}
$('#md').onclick = () => openText($(`#${lang}-r-${dish}`).markdown());
$('#copy').onclick = async () => {
  const cfg = DATA.lang[lang];
  // 先用老办法，沙盒里更可能成功；不行再试新接口；都不行就全选，让用户自己复制
  area.focus();
  area.setSelectionRange(0, area.value.length);
  let ok = false;
  try { ok = document.execCommand('copy') } catch (e) {}
  if (!ok) try { await navigator.clipboard.writeText(area.value); ok = true } catch (e) {}
  $('#copy').textContent = ok ? cfg.copied : cfg.manual;
};
$('#close').onclick = () => dialog.close();
addEventListener('hashchange', () => go(location.hash));
document.addEventListener('click', e => {
  const a = e.target.closest('a[href^="#"]');
  if (!a) return;
  e.preventDefault();
  go(a.getAttribute('href'));
});
go(location.hash);
'''

if __name__ == '__main__':
    out_dir = os.path.dirname(os.path.abspath(OUT))
    html, markdown = build()
    files = {OUT: html}
    for key, text in markdown.items():  # 和网页放在一起：zh/<菜>.md、en/<菜>.md
        lang, slug = key.split('-r-')
        files[os.path.join(out_dir, lang, slug + '.md')] = text
    for path, text in files.items():
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        with open(path, 'w', encoding='utf8', newline='\n') as f:
            f.write(text)
        print('OK', os.path.abspath(path))
