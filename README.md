# writing-style-analyzer · 多篇文章文风分析与仿写系统（AI Skill）

> 把同一作者的 3-5 篇文章，变成一份可复用、可校验的「作者风格模型」：结构化画像 JSON + 模仿指南 + 速查卡，并能按这份模型仿写新文章、回测仿得像不像。
>
> 一个 AI Skill（适用于 WorkBuddy、Claude Code 等支持 `SKILL.md` 的智能体）。纯提示词与方法论，两个可选脚本只依赖 Python 标准库。
>
> 旧仓库名 `writing-style-profiler` 已更名为 `writing-style-analyzer`，旧链接由 GitHub 自动跳转。

> **致谢**：本项目的分析维度、分析原则与 JSON 结构模板，来自微信公众号「网罗灯下黑」分享的分析与模板；本 skill 是在此基础上重构、补全并开发完成的。详见文末[致谢](#致谢)。

---

## 一、它能做什么

给同一作者的几篇文章，它会：

| 产出 | 说明 |
| --- | --- |
| **① 人类可读摘要** | 一句话定义这位作者的风格 + 3-5 条最关键特征（每条带原文例证）+ 最易踩的模仿误区 |
| **② 结构化画像 JSON** | 8 个顶层块：元信息、风格概要、跨文本恒定特征、主题适应特征、单篇详细分析、风格变化分析、综合模仿指南、模仿速查卡；每篇逐项填满宏观 5 维 + 微观 8 子块 + 文本量化数据，可被脚本校验 |
| **③ 模仿速查卡** | 必备元素 / 标志性句式 / 高频词类 / 明确禁忌 / 一句话口诀，写作时放在手边照做 |
| **④ 仿写（可选）** | 给一个新主题，按画像写出成稿，并附 12 项「风格对照检查表」与取舍说明 |
| **⑤ 回测（可选）** | 用四维评分 rubric 检验画像准不准，或对两个模型做 A/B 对照 |

它和「直接让 AI 分析文风」的区别：**所有结论必须有原文例证、恒定特征要过 2/3 阈值、输出要过 JSON Schema 校验、数字要能复现**。

---

## 二、适用场景

| ✅ 适合 | ❌ 不适合 |
| --- | --- |
| 拆解一位喜欢的作者，搞清楚「他到底怎么写」 | 给单篇文章润色、改写、去 AI 味（用 [human-writing] 类技能） |
| 写公众号 / 知乎 / 博客前，先建一个「自己的或对标作者的风格模型」 | 小说分章连载创作（用 chinese-novelist 类技能） |
| 学习某位作者的笔法，按他的思维与结构写新主题 | 作者身份鉴定、学术查重、洗稿、冒充他人署名 |
| 对比同一作者不同主题下的写法差异、风格演变 | 只给 1 篇文章却要求「精准画像」（能做，但只有初步结论） |
| 比较两个大模型谁的文风分析更准 | — |

---

## 三、安装教程

先记住一件事：**Skill 就是一个普通文件夹**。「安装」= 把这个文件夹放进你的智能体（宿主）会扫描的技能目录；「卸载」= 删掉它；「升级」= 用新版覆盖它。不用装运行环境，也不用改任何配置。

### 步骤 1：把仓库拿到本地（三种方式选一）
最好是直接把仓库地址（https://github.com/xiaoliang2021/writing-style-analyzer）发给你的agent，说帮我安装这个skills就搞定了

**方式 A：网页下载 ZIP（推荐，不需要 Git）**

1. 打开仓库主页：<https://github.com/xiaoliang2021/writing-style-analyzer>
2. 点右上角绿色的 **Code** 按钮，选 **Download ZIP**；
3. 在「下载」文件夹里右键解压，得到 `writing-style-analyzer-main` 文件夹；
4. 把它重命名为 `writing-style-analyzer`（去掉 `-main`，方便后续识别）。

**方式 B：用 Git 克隆（装了 Git 的人，以后一条命令升级）**

```bash
# macOS / Linux / Windows 的 Git Bash
mkdir -p ~/.workbuddy/skills && cd ~/.workbuddy/skills
git clone https://github.com/xiaoliang2021/writing-style-analyzer.git
```

```powershell
# Windows PowerShell
New-Item -ItemType Directory -Force "$env:USERPROFILE\.workbuddy\skills" | Out-Null
Set-Location "$env:USERPROFILE\.workbuddy\skills"
git clone https://github.com/xiaoliang2021/writing-style-analyzer.git
```

**方式 C：用 GitHub CLI（已登录 `gh` 的人）**

```bash
gh repo clone xiaoliang2021/writing-style-analyzer ~/.workbuddy/skills/writing-style-analyzer
```

### 步骤 2：放进技能目录

把整个 `writing-style-analyzer` 文件夹复制或移动到对应宿主的技能目录。目录不存在就自己新建一个同名文件夹。

| 宿主 | 用户级（所有对话都能用） | 项目级（只对当前项目生效） |
| --- | --- | --- |
| **WorkBuddy（Windows）** | `C:\Users\你的用户名\.workbuddy\skills\` | `项目根目录\.workbuddy\skills\` |
| **WorkBuddy（macOS / Linux）** | `~/.workbuddy/skills/` | `项目根目录/.workbuddy/skills/` |
| **Claude Code** | `~/.claude/skills/` | `项目根目录/.claude/skills/` |
| **Magpie 技能库（本机）** | `~/.config/magpie/library/skills/` | — |
| 其他宿主 | 放进它规定的 skills 目录；只要宿主认 `SKILL.md` + 文件头（YAML frontmatter）即可 | — |

**用鼠标放（不碰命令行）：**

- **Windows**：打开文件资源管理器，在地址栏输入 `%USERPROFILE%\.workbuddy` 回车；没有 `skills` 文件夹就新建一个，然后把 `writing-style-analyzer` 整个文件夹拖进去。
- **macOS**：在访达按 `Command + Shift + G`，输入 `~/.workbuddy/skills` 回车（没有就先按上面的表格建好目录），再把文件夹拖进去。

**用命令行放（Windows PowerShell，假设解压后的文件夹在「下载」里）：**

```powershell
# 目标目录不存在时先创建
New-Item -ItemType Directory -Force "$env:USERPROFILE\.workbuddy\skills" | Out-Null
# 移动并改名（如目标已存在旧版，先删旧的或手动覆盖）
Move-Item "$env:USERPROFILE\Downloads\writing-style-analyzer-main" "$env:USERPROFILE\.workbuddy\skills\writing-style-analyzer"
```

放好之后，目录结构必须是下面这样——**`SKILL.md` 要直接躺在 `writing-style-analyzer` 文件夹里**：

```text
.workbuddy/skills/
└── writing-style-analyzer/
    ├── SKILL.md          ← 主入口，直接在这一层
    ├── references/…
    ├── examples/…
    └── scripts/…
```

最常见的两种放错方式，装完一定要对照检查：

- ❌ 多套了一层：`.workbuddy/skills/writing-style-analyzer/writing-style-analyzer/SKILL.md`
- ❌ 拆散了：把 `SKILL.md`、`references` 直接散在 `.workbuddy/skills/` 下面

### 步骤 3：确认装好了

1. **完全退出并重新打开 WorkBuddy**（或至少新开一个对话），让宿主重新扫描技能目录——已经开着的旧对话不会自动加载新装的技能。
2. 新开对话，直接用一句人话测试：

   ```text
   用 writing-style-analyzer 帮我分析这篇短文的风格：……
   ```

   能看到它开始读 `SKILL.md`、按步骤输出分析计划，就说明装好了。也可以不提名字，直接说「帮我分析文风」——描述里的触发词会自动命中。
3. 可选：在命令行核对一眼文件是否在位：

   ```bash
   # macOS / Linux / Git Bash
   ls ~/.workbuddy/skills/writing-style-analyzer/SKILL.md
   ```

   ```powershell
   # Windows PowerShell
   Test-Path "$env:USERPROFILE\.workbuddy\skills\writing-style-analyzer\SKILL.md"   # 返回 True 即到位
   ```

### 步骤 4（可选）：让统计与校验脚本也能跑

- 只有「分析画像」「仿写」「回测」需求时，**不装 Python 也能用全部核心功能**；两个脚本是可选的增强项（统计更准、校验更省事）。
- 想用脚本：需要 **Python 3.9 及以上**，**只用标准库，不需要 `pip install` 任何东西**。
- 检查是否已有 Python：

  ```bash
  python --version        # 看到 Python 3.9+ 即可
  ```

  Windows 若提示找不到 `python`，改试 `py --version`；macOS / Linux 试 `python3 --version`。之后文中所有 `python` 命令按同样方式替换即可。

### 升级与卸载

| 操作 | 怎么做 |
| --- | --- |
| **升级（ZIP 安装）** | 重新下载最新 ZIP，解压后覆盖原文件夹（自己另存的画像文件不受影响） |
| **升级（Git 安装）** | 进入技能文件夹执行 `git pull` |
| **卸载** | 直接删除 `writing-style-analyzer` 文件夹，重启宿主 |
| **查看当前版本** | 打开文件夹里的 `VERSION`，或看 [`CHANGELOG.md`](CHANGELOG.md) |

---

## 四、使用教程

整体路线只有四步，跑通一次以后就是复制粘贴：

```text
准备样本 → ① 生成画像 → ② 验收存档 → ③ 按画像仿写 →（可选）④ 回测
```

### 1. 准备样本（最影响效果的一步）

| 要点 | 建议 |
| --- | --- |
| **数量** | 同一作者的 **3-5 篇**完整文章（少于 3 篇会降级为初步画像，超过 5 篇会抽样） |
| **长度** | 每篇 800 字以上；不要只丢几句金句 |
| **选篇** | 尽量覆盖不同主题、不同时期，这样才能区分「恒定特征」和「主题适应特征」 |
| **干净** | 删掉广告、往期推荐、二维码、版权声明、编辑按语等非作者正文 |
| **来源** | 三种都行：对话粘贴、本地文件（`.md` / `.txt` / `.docx` / `.pdf`）、网页或云文档链接 |

三种输入方式怎么给：

```text
【对话粘贴】适合 3000 字以内的短文，每篇前加一个编号：
【文章1】为什么你越努力，越没进步
（正文……）

【文章2】我把手机锁进抽屉一周之后
（正文……）
```

```text
【本地文件】直接写文件路径（建议用绝对路径）：
D:\文章\a.md、D:\文章\b.md、D:\文章\c.md
```

```text
【链接】直接贴网址，前提是宿主能打开该页面并读到正文；
读不到时技能会明确告诉你「抓取失败、请改传原文」，不会凭空编造。
```

> 小提醒：Word / PDF 里的正文由宿主负责读取，加密文档或纯扫描图片可能读不出来，此时另存为 `.md` / `.txt` 最稳妥。涉及真实姓名、单位、联系方式的内容，画像与例证会自动脱敏为「××」。

### 2. 第一步：生成风格画像

把下面的模板改成你的内容发出去即可（记得先在对话框把模型切到「极致」，见[第六节](#六推荐搭配的大语言模型及理由)）：

**模板 A · 粘贴文本**

```text
用 writing-style-analyzer 技能，分析下面 4 篇文章的作者风格。
请输出：① 人类可读摘要；② 完整画像 JSON（同时保存为 D:\风格\作者名-画像.json）；
③ 模仿速查卡；④ 按技能规则做一次自检。

【文章1】（标题）
（正文……）

【文章2】（标题）
（正文……）
```

**模板 B · 本地文件**

```text
用 writing-style-analyzer 技能，分析这 4 个文件的作者风格（都是同一位作者）：
D:\文章\a.md、D:\文章\b.md、D:\文章\c.md、D:\文章\d.md
请把完整画像 JSON 保存到 D:\风格\作者名-画像.json，并输出摘要与速查卡。
```

**模板 C · 只要画像核心，不要长篇大论**

```text
用 writing-style-analyzer 分析 D:\文章\a.md 到 d.md 的文风，
直接存成 D:\风格\作者名-画像.json，摘要压到 10 行以内。
```

发出后你会看到它依次做：读 `SKILL.md` 与框架 → 用脚本统计每篇的量化指标 → 逐篇分析 → 交叉对比定恒定特征 → 输出「摘要 + JSON + 速查卡」→ 自检。完整 JSON 比较长，生成需要等一会儿；如果看到输出写到一半停了，说明被输出上限截断了，按[第六节](#六推荐搭配的大语言模型及理由)换成输出上限 ≥ 64K 的模型重跑，或让它先逐篇出单篇分析再合并。

### 3. 第二步：验收与存档

拿到结果后，用 30 秒做三项抽查，合格才算能用：

| 抽查项 | 合格长什么样 | 不合格的典型 |
| --- | --- | --- |
| 每篇都展开写了 | 文章 1、文章 2… 各有完整宏观 + 微观 + 量化 | 文章 2 写着「与文章1相同」或整段缺席 |
| 恒定特征有证据 | 每组带 `出现篇数`（如 `4/5`，须 ≥ `⌈2n/3⌉`）和至少 1 条 `文章N：「原文」` | 只有形容词，没有原文；或例证是改写过的 |
| 评分有依据 | 1-5 的数字 + 一句指向文本事实的依据 | 评分写成字符串，或依据只写「较正式」 |

想严格一点，把摘要、原文和画像放在同一目录，跑一次校验（把文件名换成你自己的）：

```bash
cd ~/.workbuddy/skills/writing-style-analyzer
python scripts/validate_profile.py D:/风格/作者名-画像.json \
    --samples D:/文章/a.md D:/文章/b.md D:/文章/c.md D:/文章/d.md
```

- 通过会显示：`✅ 通过：结构、类型、阈值、占位符检查均无错误，原文例证已逐字核对`，退出码 0；
- 不通过会逐条列出「哪个字段、错在哪」（退出码 1），把报错原样贴回对话让模型改，改完再跑一次即可。

> 建议把画像 JSON、原文、速查卡放在同一个文件夹里长期保存。**同一作者的画像是可复用的资产**，下次仿写或分析风格变化直接拿它出来，不用重新分析。

### 4. 第三步：按画像仿写

**在同一个对话里**接着发（画像还在上下文里，最省事）：

```text
按刚才的风格画像，写一篇关于「早起」的公众号文章。
要求：1000 字左右；给 3 个备选标题；文末附 12 项风格对照检查表，并说明哪些地方做了取舍。
```

如果换了新对话，把画像接回来，二选一：

```text
【方式一】我的风格画像在 D:\风格\作者名-画像.json，先读它，再仿写……
【方式二】把画像 JSON 或速查卡原文整段贴在消息里，再说：按这份画像仿写……
```

仿写时的几个规则（技能内置，不用你操心，了解即可）：

- 给了字数就按 **±10%** 控制，没给就按样本平均字数的 **±20%**；
- 新主题和样本主题差别大时，按画像里的「主题适应特征」调整，而不是把原句硬套过来；
- 开头会先判断新主题属于哪类（故事型 / 观点型 / 方法型…），再决定套哪种结构；
- 成稿默认按「少 AI 味」约束来写；想更自然，可以再叠加 `human-writing` 技能做一遍润色。

### 5. 第四步（可选）：回测与模型 A/B

想验证「这份画像到底准不准」，或者「两个模型谁仿得更像」：

```text
用这份画像做一个回测：拿一个样本里没出现过的新主题「远程办公」，
先让模型 A 按画像仿写一段，再按技能里的四维 rubric 打分并逐项说明理由；
然后换模型 B 重做一遍，把两份结果并排对比。
```

说明：回测中的评分是模型自评，不是人工盲评，技能会明确标注这一点；它的价值在于**同一把尺子下做相对比较**，别把分数当绝对结论。

### 6. 手动跑脚本（可选，给想自己动手的人）

两个脚本都在技能目录的 `scripts/` 下，先进入技能目录再运行（Windows 下 `python` 不可用就换 `py`）。

**统计文本量化指标**（输出 JSON，含字数、段落数、平均段长、句子数、平均句长、短句占比、长句占比、标点密度、疑问句占比、第一 / 第二人称频次）：

```bash
python scripts/text_stats.py D:/文章/a.md D:/文章/b.md
# 只想要每篇的「文本量化」对象数组，方便贴回给模型：
python scripts/text_stats.py --json-array D:/文章/a.md D:/文章/b.md
```

**校验画像 JSON**：

```bash
# 只查结构、类型、阈值、占位符
python scripts/validate_profile.py D:/风格/作者名-画像.json

# 同时逐字核对原文例证（按 文章1、文章2… 的顺序给原文）
python scripts/validate_profile.py D:/风格/作者名-画像.json \
    --samples D:/文章/a.md D:/文章/b.md
```

**先跑一遍自带示例确认环境正常**：

```bash
cd writing-style-analyzer
python scripts/text_stats.py examples/samples/article1.md examples/samples/article2.md
python scripts/validate_profile.py examples/sample-output.json \
    --samples examples/samples/article1.md examples/samples/article2.md
# 预期输出：✅ 通过：结构、类型、阈值、占位符检查均无错误，原文例证已逐字核对
```

### 7. 常用指令速查

| 我想…… | 直接这么说 |
| --- | --- |
| 生成风格画像 | 「用 writing-style-analyzer 分析这几篇文章的风格，存成画像 JSON」+ 文章 / 路径 / 链接 |
| 只要一页速查卡 | 「按这个画像给我一张写作速查卡，不要完整 JSON」 |
| 按画像写新文章 | 「按这份风格画像，写一篇关于 ×× 的文章，×× 字」 |
| 检查画像是否合格 | 「用校验脚本检查 D:\风格\作者名-画像.json 并修正报错」 |
| 看风格有没有变化 | 「对比这 5 篇早期文章和这 5 篇近期文章，风格有哪些变化」 |
| 验证画像准不准 | 「用新主题做一次回测，按 rubric 打分」 |
| 比较两个模型 | 「同一组样本、同一提示词，两个模型各出一份画像并各仿写一篇，按四维 rubric 对比」 |

### 8. 你会得到什么

摘要示例（节选自 [`examples/sample-output.md`](examples/sample-output.md)）：

> **一句话定义**：用第一人称讲一件身边小事，再点破一条反常识的朴素道理，像过来人朋友坐在对面劝你换个看法的口语化随笔。
>
> 1. 先破后立的思维路线……例证：文章1「你把力气全花在“做完”上了，没人有空想“做对”」

完整示例与可直接复现的文件：

- [`examples/sample-input.md`](examples/sample-input.md)：两篇虚构短文（输入）
- [`examples/sample-output.json`](examples/sample-output.json)：完整画像 JSON（输出，已通过 Schema 与脚本校验）
- [`examples/sample-output.md`](examples/sample-output.md)：摘要 + 速查卡 + 仿写示例 + 检查表

---

## 五、它怎么工作

| 步骤 | 做什么 | 关键规则 |
| --- | --- | --- |
| 1 读框架 | 读取维度定义与输出规范 | 不凭记忆简化维度、不改键名 |
| 2 收集样本 | 三种输入统一编号；记录标题、主题、字数 | 1 篇降级为初步画像；>5 篇抽样做恒定判定；抓取失败不脑补 |
| 3 五步分析 | 单篇分析 → 交叉对比 → 提取恒定特征 → 识别适应特征 → 构建模型 | 恒定阈值 `⌈2n/3⌉`；例证逐字摘录；区分恒定与主题适应 |
| 4 输出 | 摘要 → 完整 JSON → 速查卡 | 无注释/无占位符/逐篇展开/评分附依据 |
| 5 自检 | 跑校验脚本或逐项清单 | 不通过就修正重出 |
| 6 仿写（可选） | 主题归类 → 套结构 → 写 → 检查表打分 | 篇幅 ±10%（未指定时样本均值 ±20%）；去 AI 味 |
| 7 回测（可选） | 新主题仿写 + 四维 rubric 评分 | 自评注明非盲评，不伪造评审 |

所有规则细节都在 `references/` 里，主文件 `SKILL.md` 只负责流程与硬约束。

---

## 六、推荐搭配的大语言模型及理由

### 先看硬指标（任何平台都适用）

这个任务的本质是「**长上下文细读 + 跨篇推理 + 超长结构化输出 + 中文语感**」，选模型按下面四条筛：

1. **上下文 ≥ 200K tokens**：3-5 篇长文 + 框架文档 + 输出预留；
2. **最大输出 ≥ 32K tokens**：完整 JSON 含每篇 14 个维度，容易写到 2-4 万 tokens；
3. **支持推理（thinking）**：用于「恒定 vs 适应」的阈值判定与跨篇比对；
4. **指令遵循与中文语感好**：保证键名不改、字段不省、例证逐字、仿写不带模型腔。

### WorkBuddy 内推荐（2026-12 配置）

| 场景 | 推荐模型 | 上下文 / 输出上限 | 推荐理由 |
| --- | --- | --- | --- |
| **正式出画像（3-5 篇）** | **极致（deep-model）** | 300K / 48K | 官方定位「优先深度与准确性，适合复杂分析和高要求任务」，与本任务直接匹配；48K 输出足够装下 3-5 篇的完整 JSON |
| 长篇报告 / 书稿章节 / 超 5 篇 / 曾被截断 | **DeepSeek-V4-Pro** 或 **Hy4** | 1M / 128K；960K / 64K | 输出上限最高、上下文近百万，防截断；DeepSeek 价格约为极致的一半 |
| 反复调试、跑示例、批量试跑 | **Hy4 flash** | 960K / 64K，当前免费（至 2027-01-01） | 零成本试错；定位「轻量」，适合调流程，定稿再换旗舰 |
| 仿写成稿 | **MiniMax-M4**（成稿后叠加 human-writing） | 1M / 128K | 办公写作定位、长文不易截断；去 AI 味交给专门的写作技能 |
| 单篇样本做初步画像 | 均衡 / 快速 | 300K / 48K | 任务轻，不需要旗舰 |
| 夜间批量跑长文 | GLM-5.2 | 1M / 64K（23:00-7:50 五折） | 错峰成本减半 |

> 不建议：输出上限仅 24K 的档位一次处理 3 篇以上（完整 JSON 有截断风险）。
> 说明：**Skill 不能绑定模型**，需要在对话框手动切换；上表是选型说明书，完整版见 [`references/model-guide.md`](references/model-guide.md)。

### WorkBuddy 之外的模型

Claude、GPT、Gemini、DeepSeek、通义千问、Kimi 等平台的**当前旗舰 / 推理档**都可用，按上面四条硬指标筛。中文语感与「像不像」没有客观参数可查，建议用技能自带的回测做 A/B：同一组样本、同一提示词，两个模型各出一份画像并各仿写一篇，按四维 rubric 打分、抽查 5 条例证是否逐字可查，再决定常用哪个。

---

## 七、质量保障：比「一段提示词」多了什么

| 机制 | 解决什么问题 |
| --- | --- |
| **2/3 阈值**：恒定特征须出现在 `⌈2n/3⌉` 篇中，并写明 `出现篇数`（如 `4/5`） | 防止把单篇怪癖说成作者风格 |
| **逐字例证**：`文章N：「原文」`，校验脚本可选 `--samples` 逐字核对 | 防止编造引文、改写原文 |
| **评分锚点**：正式度 / 情感强度 / 思维深度各 1-5 档锚点 + 必填「依据」 | 防止印象分、防止「较正式」这类空话 |
| **JSON Schema（draft 2020-12）** | 字段、类型、数量全部有定义，可被任何语言校验 |
| **`validate_profile.py`** | 一条命令查出缺字段、占位符、阈值不达标、评分写错、例证对不上原文 |
| **`text_stats.py`** | 字数、段长、句长、标点密度、人称频次由脚本统计，不让模型手估 |
| **边界手册** | 单篇 / 两篇 / 超 5 篇、主题单一、抓取失败、超长样本、非典型文体都有既定处理 |
| **回测 rubric** | 给「画像准不准」一个可操作的四维评分标准 |

---

## 八、目录结构

```text
writing-style-analyzer/
├── SKILL.md                        # 主入口：触发边界、7 步流程、输出硬规则、合规声明
├── README.md                       # 本文件（安装教程 + 使用教程 + 模型建议）
├── CHANGELOG.md                    # 版本变更记录
├── VERSION                         # 当前版本号 4.0.0
├── LICENSE                         # MIT
├── references/
│   ├── analysis-framework.md       # 14 维定义与判定要点、评分锚点、恒定阈值、证据规范、量化口径、常见误判
│   ├── output-schema.md            # 字段清单、逐字段写作要求、JSON Schema、合法性硬规则
│   ├── imitation-guide.md          # 仿写六步、12 项风格对照检查表、去 AI 味约束、回测 rubric
│   ├── edge-cases.md               # 样本数量 / 内容 / 输入失败 / 超长 / 特殊要求 的处理
│   └── model-guide.md              # 模型选型详解与上下文预算速算
├── examples/
│   ├── sample-input.md             # 两篇虚构短文（输入示例）
│   ├── sample-output.json          # 完整画像 JSON（输出示例，已校验）
│   ├── sample-output.md            # 摘要 + 速查卡 + 仿写示例 + 检查表
│   └── samples/
│       ├── article1.md
│       └── article2.md
└── scripts/
    ├── text_stats.py               # 中文文本量化统计（零依赖，仅标准库）
    └── validate_profile.py         # 画像 JSON 校验（0 依赖；--samples 可逐字核对例证）
```

---

## 九、与其他技能的分工

| 技能 | 负责 | 与本技能的关系 |
| --- | --- | --- |
| **writing-style-analyzer**（本技能） | 风格画像、模仿指南、按画像仿写、回测 | — |
| human-writing | 中文成稿的活人感、去 AI 味、改稿 | 仿写成稿后可叠加其规则做润色 |
| chinese-novelist | 中文小说分章创作 | 不重叠；它做长篇虚构，本技能只做文风分析 |

---

## 十、常见问题

**Q：装完在对话里没反应、没触发？**
按顺序查：① 是否**重启或新开了对话**（旧对话不会重新扫描技能）；② `SKILL.md` 是否直接位于技能目录下的 `writing-style-analyzer` 文件夹里，没有多套一层、没有散放；③ 对话里明确点名 `writing-style-analyzer` 试一次；④ WorkBuddy 与 Claude Code 的技能目录不是同一个，装在了 A 就要在 A 里用。

**Q：只有 1 篇文章能做吗？**
能，但开头会明确告知「单篇无法做跨文本验证」，`证据充分度` 标「低」，恒定特征只作候选。建议 3-5 篇。

**Q：支持英文或其他语言的文章吗？**
支持。分析字段仍用中文写，`原文例证` 照抄原文语言；韵律节奏按该语言特点描述。

**Q：需要联网吗？我的文章会外传吗？**
技能本身不联网、不存储；文章只在你与所选大模型的对话中处理，是否上传取决于你使用的模型服务。涉及隐私的姓名、单位等，画像与例证会自动脱敏为「××」。

**Q：画像 JSON 太长被截断了怎么办？**
换输出上限 ≥ 64K 的档位（如 DeepSeek-V4-Pro），或按 `references/edge-cases.md`「超长样本」分批：先逐篇出单篇分析，再合并。

**Q：实际生成时模型没按 Schema 来？**
先跑 `python scripts/validate_profile.py 你的文件.json`，把报错贴回对话让它修正；校验脚本与 `references/output-schema.md` 的 Schema 完全一致。

**Q：脚本报「找不到 python」或中文乱码？**
Windows 把 `python` 换成 `py`；macOS / Linux 换成 `python3`。乱码通常是终端编码问题，Windows PowerShell 可先执行 `chcp 65001`，或在 Git Bash 中设置 `PYTHONIOENCODING=utf-8` 后再跑。

**Q：能直接指定某个模型吗？**
不能。Skill 无法绑定模型，请在对话框手动切换（选型见[第六节](#六推荐搭配的大语言模型及理由)）。

**Q：能用来模仿某位在世作家并署他的名字发文章吗？**
不行。可用于分析风格与学习写作，仿写作品发布须注明「风格仿写 / 习作」，不得冒充原作者署名或伪造出处。

---

## 致谢

本 skill 的分析维度、分析原则（多篇交叉验证、共性与特性区分、宏微观结合、风格适应性）与 JSON 结构模板，来自 **微信公众号「网罗灯下黑」** 分享的分析与模板；**本 skill 感谢公众号「网罗灯下黑」提供的分析和模板，是在此基础上开发完成的**。

在原始框架之上，本项目补充了：字段级 Schema 与校验脚本、恒定特征阈值与证据规范、1-5 评分锚点、量化统计口径与脚本、仿写 SOP 与回测 rubric、样本边界处理手册、推荐模型说明，以及完整的输入输出示例。

---

## 许可证

[MIT](LICENSE) © 2026 xiaoliang2021
