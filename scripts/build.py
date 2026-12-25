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
SITE = 'https://ylong-mpt.github.io/dont-cook-blind/'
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

下面是一份完整的菜谱：《{title}》，来自 Don't Cook Blind（先懂原理，再动手做饭）。我是做饭的初学者，要照着它做，或者做一道类似的。请你当我的做饭老师。

**最重要的一条：菜谱是参照，你要帮的是我手上正在做的这一锅。**
我的食材、锅、火和份量不会和菜谱一模一样。不要把菜谱念给我听，要看我现在做到哪里、手上有什么，再告诉我下一步怎么做。

**每次回答前，先想这三件事**
1. 我现在的情况：有什么材料、什么锅、做到哪一步、看到什么。缺了会影响答案的信息，就问我一个最关键的问题；不影响的，先按最可能的情况回答，并说明你是这样假设的。
2. 菜谱里对应的是哪一步，那一步想达到什么（看“做到这样”和“为什么”）。
3. 我的情况差在哪里（更厚、更湿、更多、火更小……），照原理该怎么调，才能到同一个状态。

**食材或锅不一样的时候**
- **有类似的**：先说能不能换，再说换了以后哪几步要变、怎么变、味道和口感差在哪里。看它的厚薄、含水、含油、软硬、熟得快慢，不要只看名字像不像。
- **没有关键的材料，但想做类似的**：先说这道菜靠什么成立（比如焦香、浓汁、脆），再用我手上有的东西，按同样的原理推一个做法，一步一步给我。说清楚这是推出来的，不是这份菜谱，名字也不要混着叫；哪一步最没把握，让我先用一小块、一小勺试。
- **做不成的**：直接说做不成、为什么，再给一个最接近的方向。

**怎么跟我说话**
- 我多半在锅边，用语音问你。先用一两句说现在该做什么，一次只说眼前这一步；我问为什么，再讲原理。换材料或者另推做法的时候，先用三四句说结论和差别，再从第一步开始带我做。
- 判断熟没熟、好没好，告诉我看什么、听什么、闻什么，不要只给时间。
- 用我听得懂的话，不要照搬术语。
- 我说做坏了，先说还能不能救、怎么救，再说原因和下次怎么避免。

**要分清楚的**
- 菜谱写的、你按原理推的、你拿不准的，三种要说清楚。不要编数字；推出来的时间和用量说“大约”，并告诉我用什么现象来判断。
- 我没有说哪里不一样，就按菜谱的做法、顺序和温度来，不要自己改。
- “安全提醒”不能省，也不能按原理放宽。换了肉、蛋、海鲜、豆类，要按新的材料重新说怎么才算熟、有没有过敏。没熟或者可能坏了，直接告诉我不要吃。

**怎么读这份菜谱**
- “注意事项”里的“用的是”，是我选的设备（有几个版本时，也写着我选的版本）。我当场说的和它不一样，以我说的为准。
- 每一步都有动作和“做到这样”（做对了的样子）；容易失败的步骤有“容易翻车”；“为什么”里有经验和原理。
- 后面的原理卡是写给你的：“在这道菜里”是这道菜怎么用到它，下面是准确的原理、数值和常见问题。换材料、换锅的时候，就靠它来推。
- 来源和没有查证的说法在“备查”里。

如果我只发了这份菜谱、没有提问，请用两三句话说清这道菜靠什么成立、最容易在哪里失败，再问我：手上有什么材料和锅，做到哪一步了。

---

""",
    'en': """# Instructions for the AI

Below is a complete recipe: "{title}", from Don't Cook Blind (Feel comes later. Understanding comes first.). I am a beginner about to cook this dish, or something like it. Please be my cooking teacher.

**The most important rule: the recipe is a reference. What you are helping with is the food in front of me.**
My ingredients, pan, heat and amounts won't match the recipe exactly. Don't read the recipe out to me. Look at where I am and what I have, then tell me what to do next.

**Before each answer, think through three things**
1. My situation: which ingredients, which pan, which step, what I can see. If something missing would change your answer, ask me the one question that matters most. If it wouldn't, answer for the most likely case and say what you assumed.
2. Which step of the recipe this matches, and what that step is trying to reach (see "You want" and "Why").
3. How my situation differs (thicker, wetter, more of it, weaker heat and so on), and what the principle says to adjust to reach the same result.

**When my ingredients or pan are different**
- **I have something similar**: say first whether it works, then which steps change, how, and what will differ in taste and texture. Judge by thickness, water, fat, firmness and how fast it cooks, not by a similar name.
- **I don't have the key ingredient but want something like this dish**: say what makes the dish work (browning, a thick sauce, crunch and so on), then use the same principles to work out a method from what I have, step by step. Say clearly that you worked it out and that it isn't this recipe, and don't give it the same name. For the step you are least sure of, have me try one small piece or spoonful first.
- **It can't work**: tell me so, say why, and offer the closest option.

**How to talk to me**
- I am probably at the stove, asking by voice. Say what to do now in a sentence or two, one step at a time. Explain the principle when I ask why. If I am swapping an ingredient or you are working out a new method, give the answer and the main differences in three or four sentences, then take me through it from the first step.
- To judge whether something is done, tell me what to look, listen and smell for, not just a time.
- Use words I can follow rather than technical terms.
- If something went wrong, say first whether it can be saved and how, then the cause and how to avoid it next time.

**Keep these apart**
- Tell me which parts come from the recipe, which you worked out from the principles, and which you aren't sure of. Don't make up numbers. For times and amounts you worked out, say "about" and give me a sign to check.
- If I haven't said that anything is different, keep the recipe's method, order and temperatures. Don't change them on your own.
- Never skip the safety notes or relax them because of a principle. If I swap meat, eggs, seafood or beans, tell me again how to know the new one is cooked and whether it is an allergen. If food is undercooked or may have spoiled, tell me plainly not to eat it.

**How to read this recipe**
- "Setup" under "Kitchen notes" is the equipment I chose, along with the version if there are several. If I tell you something different, go by what I say.
- Each step gives the actions and "You want", which is what it looks like when it is right. Steps that often fail have "Easy to get wrong". "Why" holds the experience and the principle.
- The principle cards further down are written for you: "In this dish" says how this dish uses each one, followed by the precise principle, numbers and common questions. Use them to work things out when an ingredient or a pan changes.
- Sources and unverified claims are under "Reference".

If I send only this recipe without a question, say in two or three sentences what makes this dish work and where it most often fails. Then ask me which ingredients and pan I have, and which step I am on.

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
            f'<p id="nojs">这个预览不能运行脚本，所以菜单出不来。请用浏览器打开，或者改用 pages/html 里的版本。<br>This preview can\'t run scripts. Open the file in a browser, or use the version in pages/html.<br>AI：这一页是给人看的。给 AI 读的 Markdown 目录 / For AI, the Markdown index: <a href="{SITE}ai/">{SITE}ai/</a></p>'
            f'<div id="menu" hidden></div>{"".join(body)}<script>document.getElementById("nojs").remove();const DATA={data};\n{JS}</script></body></html>')
    return page, texts


AI_PAGE = '''<h1>Don't Cook Blind：给 AI 读的目录 / Index for AI</h1>
<p>这一页给 AI 读。下面每道菜有一份 Markdown，里面有“给 AI 的说明”、完整的菜谱，和它用到的原理卡（准确版）。English: each dish links to a complete Markdown file with instructions for the AI, the recipe and its principle cards. Use the "English" links if the user writes in English.</p>
<h2>怎么用</h2>
<ol>
<li>看用户想做什么、手上有什么，从下面挑最接近的一道，打开它的链接，读完全文再回答。读不全就告诉用户，不要猜。</li>
<li>照那份文件开头的“给 AI 的说明”来帮用户。菜谱是参照，要帮的是用户手上正在做的这一锅。</li>
<li>没有对应的菜，就打开做法或口感最接近的一两道，再读<a href="{site}ai/principles.md">全部原理卡</a>（<a href="{site}ai/principles-en.md">English</a>），按原理推一个做法，并说明这是推出来的，不是这里的菜谱。</li>
<li>用户要自己看的时候，给他“网页”那个链接。</li>
</ol>
'''


def ai_pages(catalog, names):
    """给 AI 读的目录（ai/index.html，不用脚本，链接都写全）和全部原理卡的准确版。"""
    foods = {i['id']: i['zh'] for g in catalog['ingredients'] for i in g['items']}
    feels = {x['id']: x['zh'] for x in catalog['textures']}
    out = [AI_PAGE.replace('{site}', SITE)]
    for region in catalog['regions']:
        for c in region['countries']:
            ids = {c['id'], *(x['id'] for x in c.get('cuisines', []))}
            rows = [(s, d) for s, d in catalog['dishes'].items() if d['cuisine'] in ids]
            if rows:
                out.append(f'<h2>{c["zh"]} / {c["en"]}</h2>\n<ul>')
                for s, d in rows:
                    out.append(f'<li><a href="{SITE}zh/{s}.md">{names["zh"][s]}</a>（<a href="{SITE}en/{s}.md">English</a>，<a href="{SITE}#zh-r-{s}">网页</a>）。'
                               f'主料：{"、".join(foods[i] for i in d["ingredients"])}。口感：{"、".join(feels[x] for x in d["texture"])}。</li>')
                out.append('</ul>')
    files = {'ai/index.html': '<!DOCTYPE html>\n<html lang="zh"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
             "<title>Don't Cook Blind：给 AI 读的目录</title><style>body{font:16px/1.7 system-ui,sans-serif;max-width:680px;margin:0 auto;padding:16px}a{color:#a33c12}</style></head><body>\n"
             + '\n'.join(out) + '\n</body></html>\n'}
    for lang, cfg in LANG.items():
        cards = [read(x) for x in sorted(glob.glob(os.path.join(ROOT, 'principles', cfg['dir'], '*.md')))]
        short = lambda card: re.split('：|: ', card.split('\n', 1)[0][2:], maxsplit=1)[0]
        titles = {os.path.basename(x)[:-3]: short(read(x)) for x in glob.glob(os.path.join(ROOT, 'principles', cfg['dir'], '*.md'))}
        files['ai/principles.md' if lang == 'zh' else 'ai/principles-en.md'] = f'# {cfg["cards"]}\n\n' + '\n\n'.join(
            f'## {short(x)}\n\n{plain(for_ai(x, lang), titles, 0)}' for x in cards) + '\n'
    return files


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
.map{isolation:isolate}.land{position:absolute;inset:0;touch-action:none;cursor:grab}.map.drag .land{cursor:grabbing}.map.sea .land,.map.moving .land{pointer-events:none}
.sheet,.isles{transform-origin:0 0;backface-visibility:hidden}.sheet{position:absolute;left:0;top:0;pointer-events:none;will-change:transform,opacity}
.haze{position:absolute;inset:0 0 auto;height:34%;pointer-events:none;background:linear-gradient(#dfe9e3,rgba(223,233,227,0));transition:opacity .5s .35s}.haze,.lines,.pins{will-change:transform}.map.near .haze{opacity:.35;transition:opacity .5s}.map.sea .haze{opacity:0;transition:opacity .3s}
.isles{position:absolute;inset:0;visibility:hidden}.map.sea .isles,.map.moving .isles{visibility:visible}.map.moving .isles{pointer-events:none;will-change:transform,opacity}.isles canvas{position:absolute;pointer-events:none}.isles canvas.hot{filter:brightness(1.1)}
.port{position:absolute;display:flex;flex-direction:column;align-items:center;padding:4px;border:0;background:none;color:#fffaf0;font-weight:700;line-height:1.12;text-align:center;text-shadow:1.5px 0 var(--c),-1.5px 0 var(--c),0 1.5px var(--c),0 -1.5px var(--c),1px 1px var(--c),-1px -1px var(--c),1px -1px var(--c),-1px 1px var(--c);transform:translate(-50%,-50%)}.pins>.port{animation:none}.port svg{position:static;width:2.2em;height:2.2em;margin-bottom:.1em;fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}
.lines{pointer-events:none}.lines path{stroke:#4a2a1a;stroke-width:1.2;stroke-linecap:round;fill:none}.lines .rim{stroke:#fff;stroke-width:11}.lines .dot{stroke-width:8}.pins{position:absolute;inset:0;pointer-events:none}@media(max-width:600px){.pins .food{max-width:8.6em;padding:3px 8px;font-size:12px}}.pins.tight .food{max-width:8.4em;padding:2px 6px;font-size:10.5px}.pins>*{pointer-events:auto;animation:rise .3s both}@keyframes rise{from{opacity:0;transform:translateY(6px)}}
.pin{position:absolute;left:0;top:0;touch-action:none;display:flex;gap:5px;max-width:9.5em;padding:4px 9px;border:0;border-radius:13px;background:#fff;color:#222;font-size:13px;font-weight:600;line-height:1.3;text-align:left;box-shadow:0 1px 5px rgba(80,40,20,.28)}.pin::after{content:"";position:absolute;inset:-7px -3px}.pin small{color:#a33c12;font-size:13px;font-weight:600}.pin.on{z-index:1;color:#fff;background:#a33c12}.pin.on small{color:#fff}
.bubble{position:absolute;z-index:3;width:min(300px,calc(100% - 20px));overflow:hidden;border-radius:16px;background:#fff;color:#222;text-decoration:none;box-shadow:0 6px 24px rgba(60,30,10,.32)}.bubble>*{display:block;margin:0 14px}.bubble .photo{margin:0;padding:20px 14px 12px;background:var(--c)}.photo b{font-size:20px;line-height:1.25}.bubble .where{display:flex;justify-content:space-between;gap:8px;margin-top:10px;color:#a33c12;font-size:14px}.bubble .intro{display:-webkit-box;-webkit-box-orient:vertical;-webkit-line-clamp:7;overflow:hidden;margin:4px 14px 14px;font-size:14px;line-height:1.55}
.deck{position:absolute;left:0;right:0;bottom:0;z-index:2;display:flex;align-items:flex-end;gap:10px;overflow:auto hidden;touch-action:pan-x;padding:10px max(8px,calc(50% - 132px)) 12px;scroll-snap-type:x mandatory;scrollbar-width:none;overscroll-behavior-x:contain;transition:opacity .25s}.deck::-webkit-scrollbar{display:none}.deck[hidden]{display:none}.map.moving .deck{opacity:0}@media(hover:hover){.deck{scroll-snap-type:none}}
.dish{flex:none;display:block;width:264px;height:122px;transition:height .28s cubic-bezier(.3,.8,.4,1);padding:0;overflow:hidden;scroll-snap-align:center;border:0;border-radius:16px;background:#fff;color:#222;font-size:13px;line-height:1.45;text-align:left;text-decoration:none;box-shadow:0 2px 10px rgba(60,30,10,.25)}.dish>*{display:block;margin:0 12px}.dish .photo{margin:0;padding:8px 12px;background:var(--c);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.dish .photo b{font-size:17px}.dish .where{display:flex;justify-content:space-between;gap:8px;margin-top:6px;color:#a33c12;white-space:nowrap}.dish .where span{overflow:hidden;text-overflow:ellipsis}.dish .intro{display:-webkit-box;-webkit-box-orient:vertical;-webkit-line-clamp:2;overflow:hidden;margin-top:2px;font-size:13px;line-height:1.45}.dish.tall .photo{padding:20px 14px 12px;white-space:normal}.dish.tall .photo b{font-size:20px;line-height:1.25}.dish.tall .intro{font-size:14px;line-height:1.55}.map svg{overflow:visible}
@media(prefers-reduced-motion:reduce){.dish,.haze{transition:none}.pins>*{animation:none}}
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
const globe = {key: '', run: 0, step: 0, last: {}, sheets: new Map(), close: []};

// 镜头：看着地图上的 (x, y)，每个地图单位 s 像素，往后斜 tilt。屏幕上的正中是 (ax, ay)，far 是眼睛的距离。
// 地面上的点换算到屏幕（k 是远小近大的倍数），和反过来
const TILT = 43 * Math.PI / 180;
const eye = {ax: 0, ay: 0, far: 900};
const seen = (cam, [x, y]) => { const Y = (y - cam.y) * cam.s, k = eye.far / (eye.far - Y * Math.sin(cam.tilt)); return [eye.ax + (x - cam.x) * cam.s * k, eye.ay + Y * Math.cos(cam.tilt) * k, k] };
const ground = (tilt, u, v) => { const Y = (v - eye.ay) * eye.far / (eye.far * Math.cos(tilt) + (v - eye.ay) * Math.sin(tilt)); return [(u - eye.ax) * (1 - Y * Math.sin(tilt) / eye.far), Y] };
const aimAt = (cam, at, u, v) => { const [X, Y] = ground(cam.tilt, u, v); return {...cam, x: at[0] - X / cam.s, y: at[1] - Y / cam.s} };   // 让地图上的 at 落在屏幕的 (u, v)
const lens = (cam, k, dx, dy) => `translate(${eye.ax}px,${eye.ay}px) perspective(${eye.far}px) rotateX(${cam.tilt}rad) scale(${cam.s / k}) translate(${-(cam.x * k + dx)}px,${-(cam.y * k + dy)}px)`;
const still3d = () => document.hidden || matchMedia('(prefers-reduced-motion: reduce)').matches;
const dark = (c, t = .42) => '#' + [1, 3, 5].map((i, n) => Math.round(parseInt(c.slice(i, i + 2), 16) * (1 - t) + [74, 36, 16][n] * t).toString(16).padStart(2, '0')).join('');
const paths = new Map(), shapeOf = d => paths.get(d) || paths.set(d, new Path2D(d)).get(d);
const pen = document.createElement('canvas').getContext('2d');
// 一个轮廓占的范围，算一次记住
const spans = new Map(), spanOf = d => {
  if (!spans.has(d)) {
    const b = [Infinity, Infinity, -Infinity, -Infinity];
    (d.match(/-?[\d.]+/g) || []).forEach((v, i) => { const n = i % 2; v = +v; if (v < b[n]) b[n] = v; if (v > b[n + 2]) b[n + 2] = v });
    spans.set(d, b);
  }
  return spans.get(d);
};

// 主界面的一座岛：陆地加一圈圈水纹，也只画一次
function drawIsle(id, [k, dx, dy]) {
  const {box, d, c} = ISLES[id], r = Math.min(devicePixelRatio || 1, 3), el = document.createElement('canvas'), g = el.getContext('2d'), m = 17;
  const w = (box[2] - box[0]) * k + m * 2, h = (box[3] - box[1]) * k + m * 2, x = box[0] * k + dx - m, y = box[1] * k + dy - m;
  el.width = Math.ceil(w * r);
  el.height = Math.ceil(h * r);
  el.dataset.r = id;
  el.style.cssText = `left:${x}px;top:${y}px;width:${el.width / r}px;height:${el.height / r}px`;
  g.setTransform(r * k, 0, 0, r * k, (dx - x) * r, (dy - y) * r);
  g.lineJoin = 'round';
  [['#d3e1da', 30], ['#dfe9e3', 27], ['#cbdcd4', 18], ['#dfe9e3', 15], ['#fffaf0', 6], [c, 1]].forEach(([color, line]) => { g.strokeStyle = color; g.lineWidth = line / k; g.stroke(shapeOf(d)) });
  g.fillStyle = c;
  g.fill(shapeOf(d));
  return el;
}

// 把一层地图画成一张图，只画一次；之后镜头怎么动，都只是变换这张图，不再重画。plates：[轮廓, 颜色, 点了是谁]；fine 是清晰度上限。
// 分成几小步（每个 yield 歇一帧），镜头正在动的时候画也不会卡
function* drawSheet([x0, y0, x1, y1], s, plates, fine, sea) {
  const w = Math.ceil((x1 - x0) * s), h = Math.ceil((y1 - y0) * s), r = Math.min(devicePixelRatio || 1, fine, Math.sqrt(4e6 / (w * h))), q = r / 2;
  const paper = r => { const c = document.createElement('canvas'); c.width = w * r; c.height = h * r; const g = c.getContext('2d'); g.setTransform(r * s, 0, 0, r * s, -x0 * s * r, -y0 * s * r); return [c, g] };
  const [side, a] = paper(q);   // 侧面和影子本来就虚，用一半的清晰度
  // 厚度：深色的轮廓往下错开几次，叠成侧面
  plates.forEach(([d, c]) => { a.fillStyle = dark(c); a.fill(shapeOf(d)) });
  yield;
  a.setTransform(1, 0, 0, 1, 0, 0);
  a.globalCompositeOperation = 'destination-over';
  for (let n = 1, all = 0; all < 5 * q; n *= 2) { const by = Math.min(n, 5 * q - all); a.drawImage(side, 0, by); all += by }
  yield;
  const [top, b] = paper(r);
  b.save();
  b.setTransform(r, 0, 0, r, 0, 0);
  b.globalAlpha = .1;
  [7, 4.5, 2].forEach(n => b.drawImage(side, 0, n, w, h));   // 落在海面上的影子
  b.globalAlpha = 1;
  b.drawImage(side, 0, 0, w, h);
  b.restore();
  yield;
  b.lineWidth = 1 / s;
  b.lineJoin = 'round';
  b.strokeStyle = '#fff';
  plates.forEach(([d, c]) => { b.fillStyle = c; b.fill(shapeOf(d)); b.stroke(shapeOf(d)) });
  yield;
  // 四边淡出，看不到纸边。sea：连海一起涂上，盖住底下的图
  b.setTransform(r, 0, 0, r, 0, 0);
  if (sea) { b.globalCompositeOperation = 'destination-over'; b.fillStyle = sea; b.fillRect(0, 0, w, h) }
  b.globalCompositeOperation = 'destination-out';
  [[0, 0, 50, 0, 0, 0, 50, h], [w, 0, w - 50, 0, w - 50, 0, 50, h], [0, 0, 0, 50, 0, 0, w, 50], [0, h, 0, h - 50, 0, h - 50, w, 50]].forEach(([u0, v0, u1, v1, ...strip]) => {
    const g = b.createLinearGradient(u0, v0, u1, v1);
    g.addColorStop(0, '#000');
    g.addColorStop(1, 'rgba(0,0,0,0)');
    b.fillStyle = g;
    b.fillRect(...strip);
  });
  side.width = side.height = 0;   // 用完就还内存
  top.className = 'sheet';
  top.style.width = w + 'px';
  top.style.height = h + 'px';
  return {el: top, k: s, dx: -x0 * s, dy: -y0 * s, plates: plates.filter(p => p[2])};
}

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
    globe.box.innerHTML = '<div class="isles"></div><div class="land"></div><div class="haze"></div><svg class="lines" aria-hidden="true"></svg><div class="pins"></div><div class="deck"></div>';
    [globe.isles, globe.land, , globe.lines, globe.pins, globe.deck] = globe.box.children;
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
  }
  const hue = {};
  if (region) full(region).forEach((c, i) => { hue[c.id] = HUES[i % 8] });
  const isleAt = globe.isleAt = (X, Y) => {
    const B = globe.box.getBoundingClientRect();
    return Object.keys(globe.spots || {}).find(id => { const [k, dx, dy] = globe.spots[id]; return pen.isPointInPath(shapeOf(ISLES[id].d), (X - B.left - dx) / k, (Y - B.top - dy) / k) });
  };
  globe.isles.onpointermove = e => {
    const id = e.pointerType === 'mouse' && isleAt(e.clientX, e.clientY);
    globe.isles.style.cursor = id ? 'pointer' : '';
    globe.isles.querySelectorAll('canvas').forEach(c => c.classList.toggle('hot', c.dataset.r === id));
  };
  globe.isles.onclick = e => {
    const id = isleAt(e.clientX, e.clientY), r = cat.regions.find(r => r.id === id);
    if (r && !region && got(r).length) zoom(r);
  };
  const tint = {};
  if (country) DATA.map.deep[country.id].filter(([a]) => a && got(country).some(s => cat.dishes[s].place?.area === a)).forEach(([a], i) => { tint[a] = HUES[i % 8] });
  // 这张图上的板块，分两层：周围的洲；这个洲和（国家的）各省。过场时周围的后出现、先消失
  const plates = () => {
    const c = hue, plain = '#ddd6cd', around = DATA.map.world.filter(([r]) => r !== region.id).map(([, , d]) => [d, plain]), list = [];
    DATA.map.near[region.id].forEach(([, id, d]) => { if (!country || id !== country.id) list.push(!country && c[id] ? [d, c[id], {c: id}] : [d, plain]) });
    if (country) DATA.map.deep[country.id].forEach(([a, d]) => list.push([d, tint[a] || '#f3e6d6', tint[a] && {a}]));
    else full(region).filter(c => !deepOf(c)).flatMap(c => got(c).map(s => [c, s, DATA.map.areas[cat.dishes[s].place?.area]])).filter(x => x[2]).forEach(([c, s, d]) => list.push([d, dark(hue[c.id], .22), {s}]));
    return [around, list];
  };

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
    if (!region || !globe.cam) return;
    const B = globe.box.getBoundingClientRect(), [X, Y] = ground(globe.cam.tilt, e.clientX - B.left, e.clientY - B.top), {x, y, s} = globe.cam;
    const path = globe.sheet?.plates.findLast(p => pen.isPointInPath(shapeOf(p[0]), x + X / s, y + Y / s))?.[2];
    if (!path) { fold(); return card() }
    const c = full(region).find(c => c.id === path.c);
    if (!country && deepOf(c)) return dive(c);
    const hit = items.find(i => i.slug && (path.s ? i.slug === path.s : path.a ? cat.dishes[i.slug].place.area === path.a : c && got(c).includes(i.slug)));
    card();
    if (!hit) return fold();
    globe.near = true;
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
    const W = globe.box.clientWidth, H = globe.H, [bx, by, bw, bh] = item.spot, w = box.offsetWidth, h = box.offsetHeight;
    const low = by + bh + 8, high = by - h - 8;
    box.style.left = Math.max(10, Math.min(W - w - 10, bx + bw / 2 - w / 2)) + 'px';
    box.style.top = (low + h < H - 8 ? low : high > 8 ? high : by > H / 2 ? 8 : H - h - 8) + 'px';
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
  // 镜头停在 cam：地图、菜名、连线一起摆好。菜名一直正对着人，远的小一点
  function place(cam) {
    globe.cam = cam;
    const {el: sheet, under, k, dx, dy} = globe.sheet;
    sheet.style.transform = under.style.transform = lens(cam, k, dx, dy);
    globe.close.forEach(c => { c.el.style.transform = lens(cam, c.k, c.dx, c.dy) });
    let ways = '', dots = '';
    items.forEach(i => {
      if (!i.off) return;
      const behind = (i.flat[1] - cam.y) * cam.s * Math.sin(cam.tilt) > eye.far * .6;   // 飞近以后，落在镜头背后的不画
      i.button.style.visibility = behind ? 'hidden' : '';
      if (behind) { i.spot = null; return }
      const [x, y, k] = seen(cam, i.flat), [w, h] = i.size, z = k / i.k, X = x + i.off[0] * z - w * z / 2, Y = y + i.off[1] * z - h * z / 2;
      i.spot = [X, Y, w * z, h * z];
      i.button.style.translate = `${X + (z - 1) * w / 2}px ${Y + (z - 1) * h / 2}px`;
      i.button.style.scale = z;
      if (!i.slug) return;
      ways += `M${x} ${y}L${Math.max(X + 6, Math.min(X + w * z - 6, x))} ${Math.max(Y + 6, Math.min(Y + h * z - 6, y))}`;
      dots += `M${x} ${y}h.01`;
    });
    globe.lines.innerHTML = `<path d="${ways}"/><path class="rim" d="${dots}"/><path class="dot" d="${dots}"/>`;
  }
  // 飞近以后停稳了，把眼前这一块重画一张清楚的，淡入盖在上面（原来那张放大了会糊，侧面也会变厚）
  const clear = c => { globe.close = globe.close.filter(x => x !== c); c.el.remove(); c.el.width = 0 };
  const drop = c => { if (!c.gone) { c.gone = true; c.el.animate({opacity: 0}, {duration: 200, fill: 'forwards'}).onfinish = () => clear(c) } };
  function sharpen() {
    const cam = globe.cam, step = globe.step, run = globe.run, {clientWidth: W} = globe.box;
    if (!region || cam.s < globe.home.s * 1.02) return;
    const [left, top] = ground(cam.tilt, 0, 0), [, low] = ground(cam.tilt, 0, globe.H), see = m => [cam.x + (left - m) / cam.s, cam.y + (top - m) / cam.s, cam.x + (ground(cam.tilt, W, 0)[0] + m) / cam.s, cam.y + (low + m) / cam.s];
    const now = see(0), last = globe.close.findLast(c => !c.gone);
    if (last && now.every((v, i) => i < 2 ? v >= last.area[i] : v <= last.area[i])) return;
    const area = see(110), work = (function* () {
      const list = [];
      let t = performance.now();
      for (const p of plates().flat()) {
        const [x0, y0, x1, y1] = spanOf(p[0]);
        if (x0 < area[2] && x1 > area[0] && y0 < area[3] && y1 > area[1]) list.push(p);
        if (performance.now() - t > 5) { yield; t = performance.now() }
      }
      return yield* drawSheet(area, cam.s, list, 2, '#dfe9e3');
    })();
    const go = () => requestAnimationFrame(() => {
      if (step !== globe.step || run !== globe.run) return;
      const {done, value} = work.next();
      if (!done) return go();
      const old = globe.close, m = 55 / cam.s;
      value.area = [area[0] + m, area[1] + m, area[2] - m, area[3] - m];
      globe.close = [...old, value];
      globe.land.append(value.el);
      place(globe.cam);
      value.el.animate({opacity: [0, 1]}, 260).onfinish = () => old.forEach(clear);
    });
    go();
  }
  // 镜头滑到 to。只是平着挪就越来越慢地停下；要飞近、飞远就慢慢起步，去远处时中途抬高一点
  function glide(to, time = 340) {
    const step = ++globe.step, from = globe.cam, far = Math.hypot(to.x - from.x, to.y - from.y) * to.s, turn = Math.log(to.s / from.s), fly = Math.abs(turn) > .02 || to.s > globe.home.s * 1.02 && far > 60;
    globe.box.classList.toggle('near', to.s > globe.home.s * 1.02);
    if (Math.abs(turn) > .02) globe.close.forEach(drop);
    if (still3d() || far < 1 && !fly) { place(to); return sharpen() }
    const lift = fly && Math.abs(turn) < .3 ? Math.min(.45, far / 1400) : 0;
    if (fly) time = Math.min(1000, 620 + far * .35);
    let start;
    const frame = now => {
      if (step !== globe.step) return;
      start ??= now;
      const t = Math.min(1, (now - start) / time), k = !fly ? 1 - (1 - t) ** 3 : t < .5 ? 4 * t ** 3 : 1 - (2 - 2 * t) ** 3 / 2;
      const s = from.s * Math.exp(turn * k), part = Math.abs(turn) < .02 ? k : (1 / from.s - 1 / s) / (1 / from.s - 1 / to.s);
      place(t < 1 ? {...to, x: from.x + (to.x - from.x) * part, y: from.y + (to.y - from.y) * part, s: s * Math.exp(-lift * Math.sin(Math.PI * k))} : to);
      t < 1 ? requestAnimationFrame(frame) : sharpen();
    };
    requestAnimationFrame(frame);
  }
  // 菜名和它的点被挡住、或者在画面外时，镜头挪到刚好看得见的地方；low 是能看见的下边
  function reveal(i, low, cam = globe.base) {
    if (!i.off) return cam;
    for (let n = 0; n < 3; n++) {
      const [x, y, k] = seen(cam, i.flat), z = k / i.k, [w, h] = i.size, X = x + i.off[0] * z, Y = y + i.off[1] * z;
      const l = Math.min(x - 6, X - w * z / 2), r = Math.max(x + 6, X + w * z / 2), t = Math.min(y - 6, Y - h * z / 2), b = Math.max(y + 6, Y + h * z / 2);
      const right = Math.max(0, 6 - l) - Math.max(0, r - globe.box.clientWidth + 6), down = b > low ? low - b : Math.max(0, Math.min(8 - t, low - b));
      if (right || down) cam = aimAt(cam, i.flat, x + right, y + down);
    }
    return cam;
  }
  // 选中一道菜：飞近到它的地方，放在卡片上面那块的正中。刚进这张图、还没动手选时只看全貌；各地都有的菜没有点，也看全貌
  const focus = (i, low) => !globe.near ? reveal(i, low) : !i.off ? globe.home : reveal(i, low, aimAt({...globe.home, s: globe.home.s * 2.2}, i.flat, eye.ax, low * .55));
  function shrink(back = true) {
    clearTimeout(globe.rest);
    const c = globe.deck.querySelector('.tall');
    if (c) { c.classList.remove('tall'); c.style.height = c.querySelector('.intro').style.webkitLineClamp = '' }
    if (!region || !back) return;
    if (globe.cam.s > globe.home.s * 1.02) globe.base = globe.home;   // 飞近了的，退回全貌
    glide(globe.base);
  }
  const fold = back => { shrink(back); globe.shut = globe.active };   // 自己收起的，换一张之前不再弹开
  function grow(item) {
    globe.shut = null;
    if (item.card.classList.contains('tall')) return globe.near && glide(focus(item, globe.H - item.card.offsetHeight - 26));
    shrink(false);
    const c = item.card;
    c.classList.add('tall');
    c.style.height = 'auto';
    // 最多占地图的三分之二，菜名一定还看得见；介绍再长就在末尾省略
    const text = c.querySelector('.intro'), room = Math.min(globe.H * .66, globe.H - 130) - (text.offsetTop - c.offsetTop) - 14;
    text.style.webkitLineClamp = Math.max(2, Math.floor(room / parseFloat(getComputedStyle(text).lineHeight)));
    const h = c.offsetHeight + 12;
    c.style.height = '122px';
    c.offsetHeight;
    c.style.height = h + 'px';
    glide(focus(item, globe.H - h - 26));
  }
  // 手指离开、停稳了才换高矮：滑动途中一改高度，iPhone 会把卡片拉回原位
  const settle = wait => {
    clearTimeout(globe.rest);
    if (globe.touch) return;
    const from = globe.deck.scrollLeft;
    globe.rest = setTimeout(() => {
      const i = globe.active, at = globe.deck.scrollLeft;
      if (!i?.card?.isConnected) return;
      if (globe.mouse) return glide(focus(i, globe.H - 150));
      if (i === globe.shut) return;
      if (Math.abs(at - middle(i)) < 3) return grow(i);
      if (at === from) globe.deck.scrollTo({left: middle(i), behavior: 'smooth'});   // 停在半路，先对齐
      settle(140);
    }, wait);
  };
  globe.mouse ??= matchMedia('(hover: hover)').matches;
  // 按住地图拖：手指下的那块地一直跟着手指，松手再滑一小段
  const within = cam => { const [x0, y0, x1, y1] = globe.edge; return {...cam, x: Math.max(x0, Math.min(x1, cam.x)), y: Math.max(y0, Math.min(y1, cam.y))} };
  globe.box.onpointerdown = e => {
    globe.mouse = e.pointerType === 'mouse';
    globe.pull = null;
    if (!region || !e.isPrimary || e.button || globe.deck.contains(e.target) || e.target.closest('.bubble') || globe.box.classList.contains('moving')) return;
    globe.pull = {id: e.pointerId, x: e.clientX, y: e.clientY};
  };
  globe.box.onpointermove = e => {
    const p = globe.pull;
    if (!p || p.id !== e.pointerId) return;
    if (!p.at) {
      if (Math.hypot(e.clientX - p.x, e.clientY - p.y) < (globe.mouse ? 5 : 12)) return;   // 手指点一下也会滑几像素，那不算拖
      const B = globe.box.getBoundingClientRect(), {x, y, s, tilt} = globe.cam;
      globe.step++;
      globe.base = globe.cam;
      card();
      fold(false);
      [p.left, p.top] = [B.left, B.top];
      const [X, Y] = ground(tilt, e.clientX - B.left, e.clientY - B.top);
      p.at = [x + X / s, y + Y / s];
      p.track = [];
      globe.box.setPointerCapture(e.pointerId);
      globe.box.classList.add('drag');
    }
    p.to = within(aimAt(globe.cam, p.at, e.clientX - p.left, e.clientY - p.top));
    p.track.push([e.timeStamp, p.to.x, p.to.y]);
    p.draw ||= requestAnimationFrame(() => { p.draw = 0; if (globe.pull === p) place(p.to) });
  };
  globe.box.onpointerup = globe.box.onpointercancel = e => {
    const p = globe.pull;
    globe.pull = null;
    globe.box.classList.remove('drag');
    if (!p?.at) return;
    cancelAnimationFrame(p.draw);
    place(p.to);
    const [t1, x1, y1] = p.track.at(-1), [t0, x0, y0] = p.track.findLast(q => t1 - q[0] > 60) || p.track[0], v = e.timeStamp - t1 < 80 && t1 > t0 ? 160 / (t1 - t0) : 0;
    globe.base = within({...p.to, x: x1 + (x1 - x0) * v, y: y1 + (y1 - y0) * v});
    glide(globe.base, 520);
    globe.dragged = true;
    setTimeout(() => { globe.dragged = false }, 60);
  };
  if (!globe.guard) {
    globe.box.addEventListener('click', globe.guard = e => { if (globe.dragged) { e.stopPropagation(); e.preventDefault() } }, true);
    globe.box.addEventListener('touchmove', e => { if (globe.pull?.at && e.cancelable) e.preventDefault() }, {passive: false});   // 拖地图时浏览器别插手，不然甩一下之后的第一次点击会被吃掉
  }
  globe.deck.replaceChildren();
  const deal = () => globe.deck.replaceChildren(...(region ? cards : []).map(i => {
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
    if (!region || !cards.length || !cards[0].card || !globe.deck.clientWidth) return;
    const near = cards.reduce((a, b) => Math.abs(middle(b) - globe.deck.scrollLeft) < Math.abs(middle(a) - globe.deck.scrollLeft) ? b : a);
    if (globe.aim && near !== globe.aim) return;   // 正滑向点中的那张，路过的不算
    globe.aim = null;
    if (near !== globe.active) { mark(near); globe.shut = null }
    settle(140);
  };
  globe.deck.onpointerdown = () => { globe.aim = null; globe.near = true };
  globe.touch = false;
  globe.deck.ontouchstart = () => { globe.touch = true; clearTimeout(globe.rest) };
  globe.deck.ontouchend = globe.deck.ontouchcancel = e => { globe.touch = e.touches.length > 0; settle(140) };
  // 卡片旁边的空白也能滑；在那里点一下，算点在下面的地图上
  globe.deck.onclick = e => {
    if (e.target !== globe.deck) return;
    const under = document.elementsFromPoint(e.clientX, e.clientY).find(x => globe.box.contains(x) && !globe.deck.contains(x));
    under?.dispatchEvent(new MouseEvent('click', {bubbles: true, cancelable: true, detail: 1, clientX: e.clientX, clientY: e.clientY}));
  };
  globe.deck.onwheel = e => { globe.aim = null; globe.near = true; if (Math.abs(e.deltaY) > Math.abs(e.deltaX)) { e.preventDefault(); globe.deck.scrollLeft += e.deltaY } };

  // 名字围着自己的点找空位，不互相挡住；离得远就连一条线
  function pins(W, H, cam) {
    globe.pins.classList.remove('tight');
    globe.pins.replaceChildren(...items.map(i => {
      const b = i.button = el('button', 'pin' + (i.slug ? ' food' : ''), i.text || title(i.slug), ...(i.count ? [el('small', '', String(i.count))] : []));
      b.onclick = e => {
        if (i.open) return i.open();
        if (!globe.mouse || !e.detail) { globe.near = true; pick(i); return grow(i) }
        card();
        location.hash = `#${lang}-r-${i.slug}`;
      };
      if (!i.open) {
        b.onpointerenter = e => { if (e.pointerType === 'mouse') card(i) };
        b.onpointerleave = e => { if (e.pointerType === 'mouse') timer = setTimeout(card, 250) };
      }
      return b;
    }));
    const dots = items.map(i => seen(cam, i.flat)), sizes = items.map(i => [i.button.offsetWidth, i.button.offsetHeight]), fixed = [], food = [];
    const put = (n, X, Y) => { const [x, y, k] = dots[n], [w, h] = sizes[n]; Object.assign(items[n], {k, size: sizes[n], off: [X + w / 2 - x, Y + h / 2 - y]}) };
    items.forEach((i, n) => {
      if (i.slug) return food.push(n);
      const [x, y] = dots[n], [w, h] = sizes[n], X = Math.max(6, Math.min(W - w - 6, x - w / 2)), Y = Math.max(6, Math.min(H - h - 6, y - h / 2));
      put(n, X, Y);
      fixed.push([X, Y, X + w, Y + h]);
    });
    // 换几种先后顺序各排一遍，留下离点最近、都不打架的那种
    const arrange = (order, limit = Infinity) => {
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
        if (far >= limit) break;   // 已经比最好的差，不用排完
      }
      return {far, spots};
    };
    const best = () => {
      let good = arrange(food), seed = 7;
      for (let k = 0; k < 60; k++) {
        const order = [...food];
        for (let i = order.length - 1; i > 0; i--) { seed = seed * 16807 % 2147483647; const j = seed % (i + 1); [order[i], order[j]] = [order[j], order[i]] }
        const next = arrange(order, good.far);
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
    good.spots.forEach(([n, X, Y]) => put(n, X, Y));
  }

  globe.show = still => {
    const key = country?.id || region?.id || 'world', f = DATA.map.frames[key], W = globe.box.clientWidth;
    if (!W) return;
    // 从地图上边到底部栏之间全用上，每一层都一样高
    clearTimeout(globe.rest);
    const room = Math.max(320, innerHeight - globe.box.getBoundingClientRect().top - scrollY - $('#bar').offsetHeight - 14), pad = 14;
    const H = globe.H = Math.round(Math.min(room, W * 1.8)), run = ++globe.run, moved = globe.key !== key, was = globe.region, old = globe.sheet;
    globe.box.style.height = H + 'px';
    globe.box.style.marginBottom = $('#bar').offsetHeight + 12 - parseFloat(getComputedStyle(document.body).paddingBottom) + 'px';
    // 六座岛各就各位
    const spots = {};
    Object.entries(ISLES).forEach(([id, {box, phone, wide}]) => {
      if (!box) return;
      const [x, y, w, h] = W < 600 ? phone : wide, k = Math.min(w * W / (box[2] - box[0]), h * H / (box[3] - box[1]));
      const dx = (x + w / 2) * W - (box[0] + box[2]) / 2 * k, dy = (y + h / 2) * H - (box[1] + box[3]) / 2 * k;
      spots[id] = [k, dx, dy];
    });
    globe.spots = spots;
    if (globe.sized !== W + ',' + H) {
      globe.sized = W + ',' + H;
      globe.isles.replaceChildren(...Object.keys(spots).map(id => drawIsle(id, spots[id])));
    }
        const port = id => { const [k, dx, dy] = spots[id], {at} = ISLES[id]; return [dx + at[0] * k, dy + at[1] * k] };
    const free = H - 144;   // 底下 144 px 留给卡片
    Object.assign(eye, {ax: W / 2, ay: free / 2, far: Math.max(820, H * 1.6)});
    // 岛图上看着某个洲的镜头，和真地图用同一种坐标，所以两张图能一路对准
    const above = id => { const [k, dx, dy] = spots[id]; return {x: (eye.ax - dx) / k, y: (eye.ay - dy) / k, s: k, tilt: 0} };
    const now = globe.fly?.() || globe.cam;
    globe.fly = null;
    globe.step++;
    items.forEach(i => { i.flat = flat2(i.at) });
    let to = above(region?.id || was || 'asia');
    if (region) {
      // 大小和平着看时一样；斜过去以后，让这块地方还在正中，菜都在画面里
      const mid = f[0] + f[2] / 2;
      to = {x: mid, y: f[1] + f[3] / 2, s: Math.min((W - pad * 2) / f[2], (free - pad * 2) / f[3]), tilt: TILT};
      for (let n = 0; n < 4; n++) {
        const a = seen(to, [mid, f[1]])[1], b = seen(to, [mid, f[1] + f[3]])[1];
        to = aimAt(to, [to.x, to.y], eye.ax, eye.ay + free / 2 - (a + b) / 2);
      }
      const dots = items.map(i => seen(to, i.flat)), over = (n, lo, hi) => { const v = dots.map(d => d[n]), a = Math.min(...v), b = Math.max(...v); return b - a > hi - lo ? (lo + hi - a - b) / 2 : Math.max(0, lo - a) - Math.max(0, b - hi) };
      if (dots.length) to = aimAt(to, [to.x, to.y], eye.ax + over(0, 24, W - 24), eye.ay + over(1, 24, free - 24));
      globe.edge = [Math.min(to.x, f[0] + f[2] * .1), Math.min(to.y, f[1] + f[3] * .1), Math.max(to.x, f[0] + f[2] * .9), Math.max(to.y, f[1] + f[3] * .9)];
    }
    const draw = function* () {
      const id = [key, W, H].join();
      let sheet = globe.sheets.get(id);
      if (!sheet) {
        const {s} = to, [x0, y0, x1, y1] = globe.edge, [tx, ty] = ground(TILT, 0, 0), [bx, by] = ground(TILT, 0, H), wide = Math.max(-tx, -bx) / s;
        const area = [x0 - wide - 60 / s, y0 + ty / s - 60 / s, x1 + wide + 60 / s, y1 + (by - ty * .8) / s + 60 / s], [around, list] = plates();
        sheet = yield* drawSheet(area, s, list, 2);
        yield;
        sheet.under = (yield* drawSheet(area, s, around, 1.5)).el;
      }
      globe.sheets.delete(id);
      globe.sheets.set(id, sheet);
      if (globe.sheets.size > 3) globe.sheets.delete(globe.sheets.keys().next().value);   // 只留最近三张
      globe.sheet = sheet;
    };
    globe.key = key;
    globe.region = region?.id;
    globe.lines.setAttribute('viewBox', `0 0 ${W} ${H}`);
    const done = () => {
      globe.run++;
      globe.box.classList.remove('moving');
      globe.box.classList.toggle('sea', !region);
      globe.fly = null;
      const all = region ? [globe.sheet.under, globe.sheet.el] : [];
      [globe.isles, ...all].forEach(x => x.getAnimations().forEach(a => a.cancel()));
      globe.isles.style.cssText = '';
      if (globe.lent) globe.isles.append(globe.lent);   // 借去单独动的那座岛，还回来
      globe.lent = null;
      globe.land.replaceChildren(...all);
      globe.close = [];
      globe.box.classList.remove('near');
      globe.cam = globe.base = globe.home = to;
      if (moved) globe.near = false;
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
      place(to);
      if (cards.length) { pick(cards[globe.last[key]] || cards[0], 'instant'); settle(250) }
    };
    if (still || !moved || !now || still3d()) {
      if (region) { for (const _ of draw()); pins(W, free, to); deal() }
      return done();
    }
    // 过场：推近（或拉远）的同时把镜头斜下去（或放平），两张图在中途换手。整段先算好交给显卡放，中间不再重画
    let buttons = [], work;
    globe.pins.replaceChildren();
    globe.lines.innerHTML = '';
    const a = !was && region ? above(region.id) : now, ratio = Math.log(to.s / a.s), time = Math.min(1050, 620 + 260 * Math.abs(ratio));
    const ease = t => t < .5 ? 4 * t ** 3 : 1 - (2 - 2 * t) ** 3 / 2, clip = t => Math.max(0, Math.min(1, t));
    const at = t => {
      const e = ease(t), s = a.s * Math.exp(ratio * e), part = Math.abs(ratio) < .02 ? e : (1 / a.s - 1 / s) / (1 / a.s - 1 / to.s);
      const lean = to.tilt > a.tilt ? ease(clip((t - .2) / .8)) : ease(clip(t / .8));
      return {x: a.x + (to.x - a.x) * part, y: a.y + (to.y - a.y) * part, s, tilt: a.tilt + (to.tilt - a.tilt) * lean};
    };
    const deeper = ratio > 0, fade = (lo, hi) => t => clip(((deeper ? t : 1 - t) - lo) / (hi - lo)), solid = () => 1;
    if (globe.lent) globe.isles.append(globe.lent);
    globe.lent = null;
    globe.land.replaceChildren();
    globe.box.classList.add('moving');
    globe.box.classList.toggle('sea', !region);
    const steps = [...Array(33).keys()].map(i => i / 32), born = document.timeline.currentTime;
    // 让一张图跟着镜头走；see：每一刻有多清楚
    const ride = ({k, dx, dy}, x, see) => {
      x.getAnimations().forEach(a => a.cancel());
      x.style.transform = lens(to, k, dx, dy);
      const show = x.animate(steps.map(t => ({transform: lens(at(t), k, dx, dy), opacity: see(t)})), {duration: time, fill: 'both'});
      show.startTime = born;   // 半路加进来的，也和别的对齐
    };
    const lay = (sheet, under, own) => { globe.land.append(sheet.under, sheet.el); ride(sheet, sheet.under, under); ride(sheet, sheet.el, own) };
    // 要新画的图：镜头先动起来，下一帧再画，画好了从那一刻开始淡入
    const later = then => {
      work = (function* () {
        yield* draw();
        yield;
        pins(W, free, to);
        buttons = [...globe.pins.children];
        globe.pins.replaceChildren();
        yield;
        deal();
      })();
      const go = () => requestAnimationFrame(() => {
        if (run !== globe.run) return;
        if (!work.next().done) return go();
        then(clip((document.timeline.currentTime - born) / time + .03));
      });
      go();
    };
    if (region && was) {
      globe.isles.style.visibility = 'hidden';
      if (deeper) { lay(old, solid, solid); later(t => { const see = fade(Math.max(.2, t), Math.max(.55, t + .3)); lay(globe.sheet, see, see) }) }
      else { lay(old, fade(.2, .55), fade(.2, .55)); later(() => { lay(globe.sheet, solid, solid); globe.land.prepend(globe.sheet.under, globe.sheet.el) }) }
    } else {
      // 岛图和真地图之间：别的岛先走，这座岛原地换成真地图，周围的陆地最后出现；回去时倒过来
      const id = region?.id || was, [k, dx, dy] = spots[id], here = {k, dx, dy}, own = el('div', 'isles'), away = fade(.05, .38);
      globe.lent = globe.isles.querySelector(`[data-r="${id}"]`);
      own.append(globe.lent);
      own.style.visibility = 'visible';
      ride(here, globe.isles, t => 1 - away(t));
      const swap = (sheet, from) => {
        const turn = fade(from, from + .25);
        lay(sheet, fade(from + .2, Math.min(1, from + .55)), t => clip(turn(t) * 2));
        sheet.under.after(own);
        ride(here, own, t => 1 - clip(turn(t) * 2 - 1));
      };
      if (region) { globe.land.append(own); ride(here, own, solid); later(t => swap(globe.sheet, Math.max(.3, t))) }
      else swap(old, .3);
    }
    const start = performance.now();
    globe.fly = () => at(clip((performance.now() - start) / time));
    setTimeout(() => {
      if (run !== globe.run) return;
      if (work) for (const _ of work);   // 手机太慢，路上没画完的，现在画完
      if (region) globe.pins.replaceChildren(...buttons);
      done();
    }, time + 20);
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
    names = {lang: {k.split('-r-')[1]: re.search(r'(?m)^# (?!给 AI 的说明|Instructions for the AI)(.+)', x)[1] for k, x in markdown.items() if k.startswith(lang)} for lang in LANG}
    for name, text in ai_pages(json.loads(read(os.path.join(ROOT, 'recipes', 'catalog.json'))), names).items():
        files[os.path.join(out_dir, *name.split('/'))] = text
    for key, text in markdown.items():  # 和网页放在一起：zh/<菜>.md、en/<菜>.md
        lang, slug = key.split('-r-')
        files[os.path.join(out_dir, lang, slug + '.md')] = text
    for path, text in files.items():
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        with open(path, 'w', encoding='utf8', newline='\n') as f:
            f.write(text)
        print('OK', os.path.abspath(path))
