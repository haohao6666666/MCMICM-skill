<p align="center">
  <img src="docs/images/banner.png" alt="MCM/ICM O-Award Skills" width="100%"/>
</p>

<h1 align="center">美赛数模 Skill · MCM/ICM O-Award Skills</h1>

<p align="center">
  <b>从 10 篇美赛 O 奖论文中提炼的英文写作、绘图与 LaTeX 排版规范，<br/>打包成可以直接交给 AI Agent 执行、附带自动检查脚本的 Skill。</b>
</p>

<p align="center">
  <a href="#-快速开始"><img alt="Claude Code Skills" src="https://img.shields.io/badge/Claude_Code-Agent_Skills-D97757?style=for-the-badge"></a>
  <a href="#-三个-skill"><img alt="MCM/ICM" src="https://img.shields.io/badge/MCM%2FICM-APMCM-3B4A7E?style=for-the-badge"></a>
  <a href="LICENSE"><img alt="License" src="https://img.shields.io/badge/License-MIT-206FAA?style=for-the-badge"></a>
  <a href="https://github.com/haohao6666666/MCMICM-skill/stargazers"><img alt="Stars" src="https://img.shields.io/github/stars/haohao6666666/MCMICM-skill?style=for-the-badge&color=E8956A"></a>
</p>

<p align="center">
  <a href="#-为什么做这个">为什么做这个</a> ·
  <a href="#-三个-skill">三个 Skill</a> ·
  <a href="#-效果展示">效果展示</a> ·
  <a href="#-快速开始">快速开始</a> ·
  <a href="#-研究方法">研究方法</a> ·
  <a href="#english">English</a>
</p>

---

## ✨ 为什么做这个

模型做得好，论文却可能拿不到对应的奖项。O 奖论文和普通论文的差距，很多时候不在算法，而在**表达**：

- 摘要第一句就让评委知道你们解决了什么问题，每一段都给出具体数字；
- 全文的图看起来像出自同一个人之手：同一套配色、同一种字号、图注里写明结论；
- 各问之间有一条清楚的逻辑链，而不是三份互不相干的作业拼在一起；
- 25 页之内，版面干净，没有超页、残留的 `??`，也没有一句中式英语。

网上的"写作技巧"大多停留在经验层面。这个仓库的做法是：**把 10 篇 O 奖论文（包括 1 篇欧拉奖）逐页拆开，统计语言、量化配色、梳理版面和各问之间的逻辑**，再结合一份校内美赛写作讲义和两个开源数模 Agent 项目，整理成三个 **Agent Skill**。每个 Skill 都包含规范文档和可运行的脚本，Claude Code 这类 Agent 可以直接按规范执行，再用脚本检查结果。

> 🎯 适用于：MCM/ICM 美赛 · APMCM 亚太赛 · 国赛/研赛英文论文 · 各类英文建模竞赛

---

## 🧩 三个 Skill

<table>
<tr>
<td width="33%" valign="top">

### ✍️ `mcm-paper-writing`
**英文写作语言**

- 全文骨架，以及组织各问逻辑的 **4 种范式**：流水线、分层递进、扩展→泛化、诊断→处方
- 摘要配方：按 O 奖摘要实测 340–590 词的范围，给出逐段模板
- 结果段采用 **"现象 → 机理 → 意义"** 三步写法，并为关键发现命名
- 按章节整理的 12 类句式库
- 中式英语和 AI 腔对照表
- 🔧 `lint_english.py`：检查 13 类问题（中文字符、空话、过度声明、没有检验支撑的 *significant*、超长句……）

</td>
<td width="33%" valign="top">

### 🎨 `mcm-figure-style`
**论文绘图**

- **4 套 O 奖色板**（euler / teal / steel / slate），由 O 奖论文的像素聚类反推得到，并经过色盲模拟和灰度打印检查
- 按 LaTeX 版心的实际宽度出图，图中文字始终是 8–9 pt
- 标注工具：增幅标签、区间命名、阈值线、置信带、局部放大、tornado 图
- 🔧 `framework_diagram.py`：用 JSON 描述就能生成 "Our Work" 框架图（10 篇 O 奖论文都有这张图）
- 渲染后逐项目视检查的清单

</td>
<td width="33%" valign="top">

### 📐 `mcm-latex-layout`
**LaTeX 排版**

- MCM（mcmthesis）和 APMCM（官方 apmcmthesis）**双入口模板**，开箱即可编译
- `o-style.sty`：两套模板共用的样式层，包括 Times 字体、与绘图共享的配色、三线表加表头底色、Assumption + Justification 环境、关键发现框、备忘录和 AI 使用报告
- 🔧 `check_paper.py`：提交前自动检查编译错误、中文字符、占位符、缺图、页数、摘要是否超过一页、PDF 元数据有没有泄露姓名

</td>
</tr>
</table>

三个 Skill **共用同一套色板名称**：Python 里用 `ms.use_style("steel")` 出图，LaTeX 里用 `\mcmpalette{steel}`，图和正文中的表格、提示框会自动使用相同的颜色。

---

## 🖼 效果展示

**同一组数据，四套 O 奖色板**（`demo_gallery.py` 一条命令生成。示例数据为合成数据）

| `euler`：靛紫 + 桃（2025 D 题欧拉奖） | `steel`：钢蓝 + 沙金（2026 E / 2025 C） |
|:---:|:---:|
| <img src="docs/images/gallery_euler_mcm.png" width="100%"/> | <img src="docs/images/gallery_steel_mcm.png" width="100%"/> |
| **`teal`：青 + 鲑红（2026 C）** | **`slate`：石板灰蓝 + 橙（最稳重）** |
| <img src="docs/images/gallery_teal_mcm.png" width="100%"/> | <img src="docs/images/gallery_slate_mcm.png" width="100%"/> |

每张示例图都用到了 O 奖论文常见的标注手法：(a) 预测区间加局部放大，(b) 突出本文模型并标出增幅，(c) 在热力图上直接标数值，(d) tornado 灵敏度图，(e) 区间命名加阈值线，(f) 1:1 对角线加指标框。

**"Our Work" 框架图**：只需写一份 JSON，就能生成分带式技术路线图

<p align="center"><img src="docs/images/framework_euler.png" width="85%"/></p>

---

## 🚀 快速开始

### 1. 安装到 Claude Code

```bash
git clone https://github.com/haohao6666666/MCMICM-skill.git
```

```bash
mkdir -p ~/.claude/skills && cp -R MCMICM-skill/skills/* ~/.claude/skills/
```

如果只想在某个比赛项目里使用，就把文件复制到 `<项目>/.claude/skills/`。安装后不需要输入任何斜杠命令，直接用中文描述任务即可，Agent 会自动调用对应的 Skill：

```text
帮我把这段中文结果翻成 O 奖风格的英文，Task 2 的结果段
把 figures/ 里的图统一成 steel 色板，按 APMCM 版心宽度重出
用 APMCM 模板把论文排好，然后跑一遍提交前检查
这篇摘要 680 词，压到 500 以内，每段保留关键数字
```

### 2. 不用 Agent，直接使用脚本

```bash
pip install numpy matplotlib     # 绘图脚本依赖
```

```bash
python skills/mcm-figure-style/scripts/demo_gallery.py --out gallery --profile mcm
```

```bash
python skills/mcm-paper-writing/scripts/lint_english.py paper/sections/*.tex
```

```bash
python skills/mcm-latex-layout/scripts/check_paper.py paper/main.tex --profile apmcm --compile
```

在你自己的绘图代码里使用样式模块：

```python
import mcm_style as ms                      # skills/mcm-figure-style/scripts/
ms.use_style("steel", profile="apmcm")      # 色板 + 版心宽度 + 字号一次设定
fig, ax = ms.subplots(frac=0.8, aspect=0.55)
ax.plot(x, y, color=ms.C.primary)
ms.band(ax, x, lo, hi, label="90% PI")
ms.save(fig, "figures/fig_q1_fit")           # 同时输出 PDF（给 LaTeX）和 300 dpi PNG
```

### 3. 直接把 LaTeX 模板当起点

```bash
cp -R skills/mcm-latex-layout/assets/template my-paper && cd my-paper
```

```bash
latexmk -xelatex main-mcm.tex      # 美赛；亚太赛改用 main-apmcm.tex
```

模板里所有需要你填写的地方都用 `\TBD{}` 标成了醒目的红色，`check_paper.py` 会逐条列出还没填完的位置。

---

## 🔬 研究方法

**样本**：10 篇 COMAP 公布的 Outstanding Winner 论文。

| 年份 | 题目 | 论文 | 备注 |
|---|---|---|---|
| 2025 | D | 2519935 | 🏅 **欧拉奖**（O 奖冠名），多层交通网络 |
| 2025 | A / B / C / F | 2500836 · 2501687 · 2500759 · 2504223 | 图像处理+PSO / 多目标规划 / LSTM-XGBoost+DID / 多期 DID+SEM |
| 2026 | A / B / C / C / E | 2608346 · 2625185 · 2627711 · 2611034 · 2604153 | 电池热电耦合 / 月球殖民 / 隐藏投票反演 / 最大熵 / 可微光线追踪 |

**方法**：

- **语言**：对约 7.8 万词的正文做 OCR 和语料统计，包括句长分布、人称、被动语态、衔接词和证据词的频率，以及空话的出现次数。
- **配色**：对每页的着色像素做聚类，得到各篇论文的主色、强调色及其占比，再整理成色板，并用 Machado 色盲矩阵和 CIELAB ΔE 检查可区分度。
- **版面**：逐页查看缩略图，统计图表数量、位置、宽度、图注写法和章节结构。
- **逻辑**：逐篇梳理"问题 1 → 问题 2 → 问题 3"之间的依赖关系，归纳出 4 种范式。

**几个统计结果**：

| 指标 | O 奖实测 | 对写作的启示 |
|---|---|---|
| 摘要字数 | 340–590 词，中位约 430 | 目标 380–520 词，必须在一页之内 |
| 句长中位数 | 23 词 | 多数句子控制在 15–30 词 |
| `we` / `this paper` | 75 次/万词 · 2 次/万词 | 用 *we*，不写 *this paper will* |
| `obviously`、`plays an important role` | **0 次** | 这些空话 O 奖论文里一次都没有 |
| `significant` | 几乎总是和 p 值或 CI 一起出现 | 没有做检验就不要写 *significant* |
| 配色 | 冷色主色占 60–75%，**一个**暖色强调占 10–25% | 一冷一暖，让读者的视线落在暖色上 |

完整分析见各 Skill 的 `references/` 目录：
[语言与逻辑](skills/mcm-paper-writing/references/o-award-language-analysis.md) ·
[配色与构图](skills/mcm-figure-style/references/o-award-figure-analysis.md) ·
[版面](skills/mcm-latex-layout/references/layout-analysis.md)

> 仓库**不包含** O 奖论文原文（版权归 COMAP 和作者所有），只包含统计结果、分析笔记和极短的引用。论文可在 COMAP 官网获取。

---

## 📁 目录结构

```text
MCMICM-skill/
├── skills/
│   ├── mcm-paper-writing/      # 写作：SKILL.md + 摘要配方 / 句式库 / 规范 / O 奖语言分析 + lint 脚本
│   ├── mcm-figure-style/       # 绘图：SKILL.md + 样式模块 / 示例图库 / 框架图生成器 + 色板与图表配方
│   └── mcm-latex-layout/       # 排版：SKILL.md + MCM/APMCM 双模板 + o-style.sty + 提交前检查脚本
└── docs/images/                # README 展示图
```

每个 Skill 都遵循 [Agent Skills](https://docs.claude.com/en/docs/claude-code/skills) 的约定：`SKILL.md` 控制在约 100 行，详细内容放在 `references/` 中按需读取，确定性的工作交给 `scripts/`。所以它们不只适用于 Claude Code，其他能读 Markdown、能运行 Python 的 Agent 也能用；人直接阅读也没有问题。

---

## ⚠️ 使用须知

- **遵守竞赛规则**：MCM/ICM 要求在论文末尾附上 AI 使用报告（模板已提供 `aireport` 环境）。请查阅当年各赛事对 AI 工具的规定，如实声明使用情况。
- 这些 Skill 帮你把内容**表达**好，但模型和结论本身要靠你们自己做扎实。O 奖的核心永远是内容、证据和全文一致性。
- 文中的示例句和示例图使用的是虚构场景和合成数据，不要直接复制进论文。

---

## 🙏 致谢

- [jihe520/MathModelAgent](https://github.com/jihe520/MathModelAgent)：段落式写作、图内不写标题、美赛专项写作规范等思路
- [zhnnky329/MathModeling-skills](https://github.com/zhnnky329/MathModeling-skills)（MIT）：配色语义、措辞强度与证据匹配、渲染后目视检查等思路
- 杭电数模组《美赛论文写作规范》培训讲义：第一人称、时态、语态、数学表达等句子级规则
- [mcmthesis](https://ctan.org/pkg/mcmthesis)（LPPL 1.3c，Liam Huang 维护）与 APMCM 官方 LaTeX 模板（LaTeXStudio.net）：模板中原样保留，未做修改
- 所有 O 奖论文的作者：没有你们的作品，就没有这份规范

第三方文件的许可说明见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。

---

## ⭐ 支持这个项目

如果这个仓库帮你少熬了一个通宵，或者让你的论文离 O 奖更近了一步，**欢迎点一个 Star ⭐**，也欢迎分享给队友。

发现问题、想补充新年份的 O 奖分析，或者想新增色板，都欢迎提 Issue 或 PR。

[![Star History Chart](https://api.star-history.com/svg?repos=haohao6666666/MCMICM-skill&type=Date)](https://star-history.com/#haohao6666666/MCMICM-skill&Date)

---

<a id="english"></a>
## English

**MCM/ICM O-Award Skills** are three agent skills for English mathematical-modeling papers (MCM/ICM, APMCM and similar contests). The rules come from page-by-page analysis of **10 Outstanding Winner papers**, one of which won the **Euler Award**. The analysis covered corpus statistics of about 78k words, pixel-cluster colour extraction and layout auditing:

- **`mcm-paper-writing`** covers paper structure, four patterns for linking tasks, a summary-sheet recipe, an Observation → Mechanism → Insight structure for results paragraphs, a phrase bank, Chinglish and AI-tone fixes, and a 13-rule English linter.
- **`mcm-figure-style`** provides four colour-blind-checked palettes reverse-engineered from O-award figures, a matplotlib style module sized to the LaTeX text width, annotation helpers, and a JSON-to-framework-diagram generator.
- **`mcm-latex-layout`** provides ready-to-compile MCM and APMCM templates, a shared `o-style.sty` layer, and a pre-submission checker for build errors, page limits, placeholders, non-English characters and PDF metadata.

To install, copy `skills/*` into `~/.claude/skills/`. Then describe your task in plain language and the agent picks the right skill. The scripts also run standalone with Python 3, numpy and matplotlib.

Licensed under MIT. Third-party template files keep their original licenses.
