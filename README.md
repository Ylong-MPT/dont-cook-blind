# Don't Cook Blind

**Feel comes later. Understanding comes first.**
**先懂原理，再谈手感。**

[中文](#中文) · [English](#english)

## 中文

写给想做饭、但迈不出第一步的人。经验没人教，视频看完记不住，家里的锅和炉子又和视频不一样。所以我们先讲原理，把可能遇到的问题提前说清楚，经验可以慢慢积累。完整的想法见 [GOAL.md](GOAL.md)。

菜谱告诉你怎么做，这里还讲清**为什么这么做**：每个关键做法都追到物理或化学原理，再用论文或常识支撑，并标明哪些查证过、哪些是推断。

普通菜谱这样写：

> 开七档，炒两分钟。

换一个炉子、换一口锅，这句话就没用了。我们这样写：

> 大火，鸡丁铺成一层，先停约 10 秒再翻散。应该一直有持续的滋滋声；声音变闷、锅底出水，说明锅温不够。炒到表面变白、切面还有一点粉色，就加芡汁。

菜谱分三层：外面是一句话做法，点开是具体怎么做，再点开是为什么。想深究，再去看原理卡，比如这一张：

| | 锅里的热量账（节选） |
|---|---|
| **做法** | 肉铺成一层，不堆叠；铺不下就分两锅 |
| **机制** | 冷肉和水都要吸热。供热跟不上，锅温就掉到 100 °C 附近，炒变成了煮 |
| **前提条件** | 要求表面干爽、上色的快炒和煎 |
| **失效条件** | 炖、煮、蒸不适用；不粘锅不能靠空烧来多存热 |
| **证据状态** | 不粘锅的安全温度已查证；热量是按物理算的，属于合理推断 |

完整的卡：[锅里的热量账](principles/pan-heat-budget.md)

### 里面有什么
- [`recipes/`](recipes/)：每道菜一个文件。先讲安全，再按自己的厨房选设备，然后是材料、容器和备料；开火前过一遍哪里容易翻车，再看步骤和原因。现在有 40 道：[宫保鸡丁](recipes/gong-bao-ji-ding.md)、[辣椒炒肉](recipes/la-jiao-chao-rou.md)、[红烧肉](recipes/hong-shao-rou.md)、[石锅豆腐](recipes/shi-guo-dou-fu.md)、[麻婆豆腐](recipes/ma-po-dou-fu.md)、[醋溜白菜](recipes/cu-liu-bai-cai.md)、[炒土豆丝](recipes/chao-tu-dou-si.md)、[黄金蛋炒饭](recipes/huang-jin-chao-fan.md)、[葱油拌面](recipes/cong-you-ban-mian.md)、[圆白菜炒粉条](recipes/yuan-bai-cai-chao-fen-tiao.md)、[西红柿炒蛋](recipes/xi-hong-shi-chao-dan.md)、[土豆炖牛肉](recipes/tu-dou-dun-niu-rou.md)、[卤肉饭](recipes/lu-rou-fan.md)；西餐有[博洛尼亚肉酱面](recipes/ragu-bolognese.md)、[勃艮第红酒炖牛肉](recipes/beef-bourguignon.md)、[西班牙土豆蛋饼](recipes/tortilla-de-patatas.md)、[希腊茄盒](recipes/moussaka.md)、[德式脆皮猪肘](recipes/schweinshaxe.md)、[牧羊人派](recipes/shepherds-pie.md)、[匈牙利炖牛肉](recipes/hungarian-goulash.md)、[香草黄油牛排](recipes/steak.md)、[法式黑胡椒牛排](recipes/steak-au-poivre.md)、[红酒骨髓菲力](recipes/fillet-bordelaise.md)、[油封鸭腿](recipes/duck-confit.md)；还有[北非蛋](recipes/shakshuka.md)。沙拉和凉菜有[乾隆白菜](recipes/qian-long-bai-cai.md)、[青木瓜沙拉](recipes/som-tum.md)、[烤小番茄配布拉塔](recipes/tomato-burrata.md)；汤有[法式洋葱汤](recipes/french-onion-soup.md)、[烤南瓜浓汤](recipes/pumpkin-veloute.md)、[老姜鸡汤](recipes/lao-jiang-ji-tang.md)；南美和大洋洲有[秘鲁炒牛柳](recipes/lomo-saltado.md)、[阿根廷青酱](recipes/chimichurri.md)、[澳式牛肉派](recipes/aussie-meat-pie.md)；甜点有[抹茶奶冻](recipes/matcha-panna-cotta.md)、[焦糖布丁](recipes/creme-brulee.md)、[柠檬蛋白霜蛋糕](recipes/lemon-pavlova.md)、[地中海脆皮海鲈鱼](recipes/sea-bass.md)、[摩洛哥柠檬橄榄炖鸡](recipes/chicken-tagine.md)、[卡真鸡肉香肠焖饭](recipes/jambalaya.md)。英文版在 [`recipes/en/`](recipes/en/)。
- [`principles/`](principles/)：每条原理一张卡，几道菜共用。卡的最后列出还有哪些菜用到它。英文版在 [`principles/en/`](principles/en/)。
- [`scripts/build.py`](scripts/build.py)：运行 `python scripts/build.py`，生成网页 `pages/index.html`，可以按地区选菜（大洲、国家、菜系），也可以按材料选（肉还能细分到部位，光牛肉就有 40 种，包括各种牛排），还能切换版本、语言和设备。首页最下面可以自己配一套 Course：挑四道或六道菜，连成一套。菜系、类型和食材登记在 [`recipes/catalog.json`](recipes/catalog.json)。右上角的 `.md` 可以复制整道菜（含原理卡），直接贴给 AI 提问；同样的内容也会存成 `pages/zh/` 和 `pages/en/` 里的 `.md` 文件。
- [`scripts/pdf.py`](scripts/pdf.py)：运行 `python scripts/pdf.py`，生成手机尺寸的 PDF（`pages/pdf/`），每道菜一份，加一本合集，适合在聊天软件里直接发。需要装有 Chrome 或 Edge。
- [`scripts/offline.py`](scripts/offline.py)：运行 `python scripts/offline.py`，生成不含脚本的 HTML（`pages/html/`），每道菜一份，加一本合集。折叠能用，适合在 iPhone 的“文件”里直接点开；设备选择换成了完整的对照表。
- [`SKILL.md`](SKILL.md)：给 Claude 用的录菜流程。
- [`kitchen.example.md`](kitchen.example.md)：厨房模板。复制成 `kitchen.md`，填自己的设备和火力，可以写多个厨房；这个文件不会进 git。

### 原理一览
现在有 28 张卡，按做菜的顺序分成四组：
- **备料**：[切匀](principles/cut-for-heat.md)、[底味](principles/salt-first.md)、[上浆](principles/starch-coating.md)、[切口要大](principles/rough-surface.md)、[冷水焯肉](principles/cold-blanch.md)、[粉条](principles/glass-noodles.md)、[放凉的淀粉](principles/cooled-starch.md)
- **出香**：[炝香料](principles/spice-oil-window.md)、[花生冷油下锅](principles/cold-oil-nuts.md)、[先煸出油](principles/render-fat.md)、[干煸辣椒](principles/dry-blister.md)、[焙花椒](principles/toast-pepper.md)、[炒糖色](principles/caramel-color.md)
- **火候**：[一次别下太多](principles/pan-heat-budget.md)、[肥瘦分开](principles/split-fat-lean.md)、[按终点倒推](principles/carryover-timing.md)、[慢的先下](principles/slow-first.md)、[菜要脆，就要快](principles/quick-veg.md)、[胶原和明胶](principles/collagen-braise.md)、[豆腐越煮越紧](principles/tofu-firm.md)、[水汽撑开](principles/egg-puff.md)、[番茄出汁](principles/tomato-juice.md)
- **收尾**：[碗芡分次下](principles/split-sauce.md)、[锅边醋](principles/late-vinegar.md)、[脆的最后放](principles/crisp-last.md)、[收汁](principles/reduce-sauce.md)、[石锅](principles/stone-pot.md)

### 怎么用
把这个文件夹放进 Claude 的 skills 目录，然后贴上一道菜的视频总结或菜谱，说“录这道菜”。

### 范围
现在做三件事：录菜、拆原理、写注意事项。以中餐为主，开始加西餐，其他地区先在目录里留好位置。暂时不做配菜和味道预测，也不讨论调料比例。

## English

This is for people who want to cook but can't take the first step. Nobody teaches the experience-based parts, videos fade as soon as they end, and your stove and pan never match the ones on screen. So we start with the principles and answer likely questions before you begin. Experience can come later. The full idea is in [GOAL.md](GOAL.md), in Chinese.

Recipes tell you what to do. This project also explains **why it works**: each key step is traced to the physics or chemistry behind it, backed by published research or basic science, and labelled as verified or inferred.

A typical recipe says:

> Set the stove to 7 and stir-fry for two minutes.

Change the stove or the pan and that line stops working. We write this instead:

> High heat. Spread the chicken in one layer, leave it for about 10 seconds, then toss. You should hear a steady sizzle. If it goes dull and water pools in the pan, the pan is too cool. Add the sauce when the outside is white and the inside is still slightly pink.

Recipes open in three layers: a one-line step, then how to do it, then why. To go deeper, follow the link to a principle card, such as this one:

| | The pan's heat budget (excerpt) |
|---|---|
| **What to do** | Keep the meat in one layer; cook in two batches if it doesn't fit |
| **Why it works** | Cold meat and water absorb heat. If the stove can't keep up, the pan falls to around 100 °C and frying turns into boiling |
| **Works when** | You are stir-frying or searing and want a dry, browned surface |
| **Fails when** | You are braising, boiling or steaming. Never preheat an empty non-stick pan to store more heat |
| **Evidence** | Non-stick safety limit: verified. Heat figures: calculated, so a reasonable inference |

Full card: [The pan's heat budget](principles/en/pan-heat-budget.md)

### What's inside
- [`recipes/en/`](recipes/en/): one file per dish. Each starts with safety, ingredients, containers and prep, then gives the steps, the reasons and notes for your kitchen. There are 40 so far: [Kung Pao chicken](recipes/en/gong-bao-ji-ding.md), [Hunan pork with peppers](recipes/en/la-jiao-chao-rou.md), [red-braised pork belly](recipes/en/hong-shao-rou.md), [stone-pot tofu](recipes/en/shi-guo-dou-fu.md), [mapo tofu](recipes/en/ma-po-dou-fu.md), [vinegar napa cabbage](recipes/en/cu-liu-bai-cai.md), [stir-fried shredded potatoes](recipes/en/chao-tu-dou-si.md), [golden egg fried rice](recipes/en/huang-jin-chao-fan.md), [Shanghai scallion oil noodles](recipes/en/cong-you-ban-mian.md), [cabbage with glass noodles](recipes/en/yuan-bai-cai-chao-fen-tiao.md), [tomato and eggs](recipes/en/xi-hong-shi-chao-dan.md), [beef and potato stew](recipes/en/tu-dou-dun-niu-rou.md), [lu rou fan](recipes/en/lu-rou-fan.md); and from Europe [ragù alla bolognese](recipes/en/ragu-bolognese.md), [beef bourguignon](recipes/en/beef-bourguignon.md), [Spanish tortilla](recipes/en/tortilla-de-patatas.md), [Greek moussaka](recipes/en/moussaka.md), [Schweinshaxe](recipes/en/schweinshaxe.md), [shepherd's pie](recipes/en/shepherds-pie.md), [Hungarian goulash](recipes/en/hungarian-goulash.md); also [herb butter steak](recipes/en/steak.md), [steak au poivre](recipes/en/steak-au-poivre.md), [fillet bordelaise](recipes/en/fillet-bordelaise.md), [duck confit](recipes/en/duck-confit.md), and [shakshuka](recipes/en/shakshuka.md) from North Africa. Salads: [Qianlong cabbage](recipes/en/qian-long-bai-cai.md), [green papaya salad](recipes/en/som-tum.md), [roasted tomatoes with burrata](recipes/en/tomato-burrata.md). Soups: [French onion soup](recipes/en/french-onion-soup.md), [pumpkin velouté](recipes/en/pumpkin-veloute.md), [Hunan ginger chicken soup](recipes/en/lao-jiang-ji-tang.md). From South America and Oceania: [lomo saltado](recipes/en/lomo-saltado.md), [chimichurri](recipes/en/chimichurri.md), [Aussie meat pies](recipes/en/aussie-meat-pie.md). Desserts: [matcha panna cotta](recipes/en/matcha-panna-cotta.md), [crème brûlée](recipes/en/creme-brulee.md), [lemon pavlova](recipes/en/lemon-pavlova.md), [Mediterranean sea bass](recipes/en/sea-bass.md), [Moroccan chicken tagine](recipes/en/chicken-tagine.md), [Cajun jambalaya](recipes/en/jambalaya.md). Chinese versions are in [`recipes/`](recipes/).
- [`principles/en/`](principles/en/): one card per principle, shared by several dishes. Each card ends with the dishes that use it. Chinese versions are in [`principles/`](principles/).
- [`scripts/build.py`](scripts/build.py): run `python scripts/build.py` to create `pages/index.html`, where you can choose a dish by region (continent, country, cuisine) or by what you have (down to the cut: beef alone has 40, steaks included), and switch version, language and equipment. At the bottom of the menu you can build your own course by picking four or six dishes. Cuisines, dish types and ingredients are listed in [`recipes/catalog.json`](recipes/catalog.json). The `.md` button at the top right copies a whole dish, principle cards included, ready to paste into an AI chat. The same text is saved as `.md` files in `pages/zh/` and `pages/en/`.
- [`scripts/pdf.py`](scripts/pdf.py): run `python scripts/pdf.py` to create phone-sized PDFs in `pages/pdf/`, one per dish plus the whole book, easy to send in chat apps. Needs Chrome or Edge.
- [`scripts/offline.py`](scripts/offline.py): run `python scripts/offline.py` to create script-free HTML in `pages/html/`, one file per dish plus the whole book. Folds still work, so it suits previews such as the iPhone Files app; the equipment picker becomes a full table.
- [`SKILL.md`](SKILL.md): the workflow Claude follows.
- [`kitchen.example.md`](kitchen.example.md): a kitchen template. Copy it to `kitchen.md` and fill in your own equipment and heat settings; it can hold several kitchens. Git ignores that file.

### The principles so far
There are 26 cards, in four groups that follow the order of cooking:
- **Prep**: [cut thin and even](principles/en/cut-for-heat.md), [season early](principles/en/salt-first.md), [starch coating](principles/en/starch-coating.md), [more cut surface](principles/en/rough-surface.md), [blanch from cold](principles/en/cold-blanch.md), [glass noodles](principles/en/glass-noodles.md), [cooled starch](principles/en/cooled-starch.md)
- **Aroma**: [bloom spices in oil](principles/en/spice-oil-window.md), [start nuts in cold oil](principles/en/cold-oil-nuts.md), [render the fat first](principles/en/render-fat.md), [dry-blister peppers](principles/en/dry-blister.md), [toast the peppercorns](principles/en/toast-pepper.md), [caramel color](principles/en/caramel-color.md)
- **Heat**: [don't overload the pan](principles/en/pan-heat-budget.md), [split fat and lean](principles/en/split-fat-lean.md), [move on before it is done](principles/en/carryover-timing.md), [slow things first](principles/en/slow-first.md), [quick for crisp](principles/en/quick-veg.md), [collagen and gelatin](principles/en/collagen-braise.md), [tofu firms as it cooks](principles/en/tofu-firm.md), [steam puffs it up](principles/en/egg-puff.md), [tomato juice](principles/en/tomato-juice.md)
- **Finish**: [add the sauce in stages](principles/en/split-sauce.md), [late vinegar](principles/en/late-vinegar.md), [crisp things go in last](principles/en/crisp-last.md), [reduce the sauce](principles/en/reduce-sauce.md), [the hot stone bowl](principles/en/stone-pot.md)

### How to use it
Put this folder in your Claude skills directory, paste a video summary or recipe for a dish, and ask Claude to record it.

### Scope
It does three things: record the dish, explain the principles and give notes for your kitchen. Most dishes are Chinese, Western ones have started, and the menu has places for other regions. It does not cover side dishes, flavour prediction or seasoning ratios.

## 许可 / License
代码用 MIT；`recipes/` 和 `principles/` 的内容用 [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/)。
Code is MIT. Content in `recipes/` and `principles/` is [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). See [LICENSE](LICENSE).
