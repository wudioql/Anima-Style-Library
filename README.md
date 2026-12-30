# Anima Style Library

> 静态 JSON / 单文件 HTML 视觉参考库；代码 MIT（见 `LICENSE`），数据与图片权利见 `DATA-NOTICE.md`。

## 简介

维护精确标签、风格梯队和来源证据，并提供可筛选的浏览页。项目目标是**静态 JSON + 单文件 HTML，供人浏览、比较并手动选择标签**。主库 schema v0.4，当前为 **726 个核心单元（624 画师 + 102 风格）**，另保留 **897 条 deferred 归档**。

## 浏览页

打开根目录的 `anima_style_library.html`，或访问 GitHub Pages：<https://wudioql.github.io/Anima-Style-Library/>。生成页由 `.github/workflows/pages.yml` 部署；不要直接编辑生成的 HTML，改 `scripts/template.html` 后重建。

- 默认显示全部单元，按提示层分组；四层总览为单选，再次点击当前层可取消，未选层表示全部。
- 支持层内名称、**Theta 快照帖数（`post_count`）**、上游 Unique 和固定种子随机排序；缺失值始终在后，随机顺序由 `tag + seed` 复现。
- 按帖数或 Unique 排序时，画师卡片末尾轻量显示**当前排序键**的原值（缺失为 `—`，风格层无此指标）；默认排序不显示。数字含义只在排序栏图例里声明一次，卡片不重复单位或字段名。
- 内容筛选包括层、画法、氛围、头部轻标注和搜索；题材数据保留并可搜索，但不恢复 subject 筛选或补全队列。
- 搜索支持归一化分词模糊匹配（小写、`_`/`@`/括号/转义等价，多词顺序不限，≥3 字可缺字子序列）。
- 筛选、排序、种子、搜索和样本来源同步 URL，并兼容旧层链接；`sources=` 表示不选择任何图片来源。
- “样本显示”和“复制设置”独立于内容筛选面板。清除筛选不刷新页面，重置层/画法/氛围/头部/搜索，保留排序、样本显示（含来源）和复制设置。
- 复制 tag 默认保留 `\(`/`\)` 转义；只有在独立“复制设置”区域关闭开关时才脱转义。
- 支持浅/深双主题、可收起筛选面板和窄屏布局。三个风格层（氛围软注入 / IP 硬覆写 / 媒介滤镜）均为纯文本词条。

> **计数口径：** `volume_raw` 来自 Theta 快照的 `post_count`，界面称“Theta 快照帖数”，不是官方确认或已验证的实际训练帖数。`uniqueness_raw` 来自 Theta 快照的 `uniqueness_score`，是 ThetaCursed 用 CLIP 嵌入 + KNN 计算的**风格独特性**分数（用于发现冷门但风格突出的画师），**不是帖数、不是质量分**。不同来源、快照的计数不得混算；排序卡片上的 `—` 表示无快照数据，不是 0。

## 数据与样本图

- `artists.json` 是权威主库；`data/deferred_candidates_archive.json` 是 897 条历史候选池，不进入核心浏览。
- 三个网站共四个图片通道：ThetaCursed、Animadex、Mooshie p2、Mooshie p1；Mooshie 1/2 是同站变体，默认仅 ThetaCursed。
- 样图是固定提示词/场景的生成探针，不是原始画师作品。生成文字乱码/缺失及跨标签角色或构图相似不作身份判定、合并或改名依据。
- `@youyume-kun` 的本地 alias 和 usage note 是已批准的特殊裁决，不代表已验证的模型行为或风格指纹；来源分离的计数边界见 [来源与帖数措辞](docs/fingerprint_guide.md#5-来源与帖数措辞)。

## 三源与判据

“三源”指 **ThetaCursed、Mooshie、Animadex**；BetaDoggo 只是交叉核对用的相关数据集，Danbooru/Gelbooru 的实时值只作诊断。

| 来源 | 网站 | 本库用途 |
|---|---|---|
| ThetaCursed | [animastyles.thetacursed.com](https://animastyles.thetacursed.com/) | `volume_raw` / `uniqueness_raw` 及默认样本源；仓库内快照 42,509 行 |
| Mooshie | [anima.mooshieblob.com](https://anima.mooshieblob.com/) | `postCount` 与 p1/p2 样图；仓库内快照 42,197 行 |
| Animadex | [animadex.net](https://animadex.net/) | 第二样本源及 `count` 对比；仓库内快照 15,879 行 |

官方 [Anima 模型卡](https://huggingface.co/circlestone-labs/Anima) 只明确 anime 数据知识截止到 **2025 年 9 月（月份）**，没有公开 per-tag 实际训练帖数。完整来源、快照、字段和日期边界见 [来源与帖数规范](docs/fingerprint_guide.md#5-来源与帖数措辞)。

## 目录结构

| 目录 / 文件 | 内容 |
|---|---|
| `artists.json`、`anima_style_library.html`、`manifest.json` | 权威主库、生成页和派生校验清单 |
| `favicon.svg` | 页签图标的可编辑源文件；生成页把同一图形以 data URI 内嵌，保持单文件自包含（PNG/ICO 衍生物不入库） |
| `data/` | 三份现役数据：deferred 归档、tier overrides、head marks |
| `scripts/` | 模板、构建、语义校验和单 URL 检查 |
| `tests/` | Python 回归、可选 Playwright 回归及最近一次 UI 验证 JSON |
| `docs/` | 仅保留当前交接、数据/指纹/tier 规范和生成的维度覆盖率 |
| `sources/anima01_artists-styles.md` | 唯一保留的上游源表 |
| `raw-archive/` | 上游快照与历史捕获；`MANIFEST.json` 记录 13 个文件的哈希 |

## 快速开始

在仓库根目录执行（无需 npm install）：

```bash
python3 scripts/validate_library.py
python3 -m unittest discover -s tests -v
```

只有已批准的主库或派生逻辑变更时才重建：

```bash
python3 scripts/validate_library.py --rebuild
```

默认测试不要求 Playwright。可选浏览器回归会写入 `tests/ui-verification-20261229.json`；命令、报告路径和证据边界见 [当前交接](docs/handoff.md#5-验证与复现)。

## 文档

- [AI 规则与命令](AGENTS.md)
- [当前状态与交接](docs/handoff.md)
- [数据、指纹、tier、来源与准入规范](docs/fingerprint_guide.md)
- [维度覆盖率（生成文件）](docs/dimension_coverage.md)
- [最近一次 UI 验证结果](tests/ui-verification-20261229.json)

## 开发与贡献

修改主库前先提交当前状态，并遵循 `AGENTS.md` 的同步与校验规则。不要自动合并标签、提升 deferred、执行全量 URL 扫描或恢复已停用的指纹/API 流程。本地提交仅在维护者明确要求时进行，不自动推送。

## 许可证与致谢

代码与原创文档为 MIT（`LICENSE`）；主库中的第三方标签、快照和样本图片权利归原站及原作者，详见 `DATA-NOTICE.md`。相关项目：thetacursed、Animadex、Mooshie、Joedeng，以及姊妹仓 [Style-Encyclopedia](https://github.com/wudioql/Style-Encyclopedia)。
