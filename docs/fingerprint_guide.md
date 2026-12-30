# 数据、指纹、tier 与来源规范

> 状态：2026-12-30 当前有效，主库 schema **v0.4**。本文件描述现行规则，不代表已批准的未来工作。
> **计数口径：** `volume_raw` 来自 Theta 快照的 `post_count`，界面称“Theta 快照帖数”；它不是官方确认或已验证的实际训练帖数。`uniqueness_raw` 来自 Theta 快照的 `uniqueness_score`，即 ThetaCursed 用 CLIP 嵌入 + KNN 计算的**风格独特性**分数（发现冷门但风格突出的画师），不是帖数或质量分。不同来源、快照的计数不得混算或互相覆盖。

## 1. 第一性原理与三轴分工

指纹和梯队只帮助人浏览、比较并手动选择标签，不是画师地位评价或出处故事，也不为了“完整性”扩写。样本图不支持的特征不写；生成探针不能证明身份、合并标签或改名。

| 轴 | 字段 | 回答的问题 | 当前规则 |
|---|---|---|---|
| 用法轴 | `prompt_layer` | 怎样用进 prompt | `artist` / `T5` / `T6` / `T7`；界面显示“画师骨架 / 氛围软注入 / IP 硬覆写 / 媒介滤镜” |
| 用途轴 | `tier` | 选用优先级 | 仅 artist 存储，公式见 §3；风格单元不得出现 |
| 深度轴 | `style_fingerprint_zh` | 描述写没写、写多深 | F0–F3 按 §4 的文本形式派生，不另外存储 F 字段 |

`medium` / `tone` / `subject` 是维度数据，不是第四个分类轴。`category`、`family_tags` 及旧质量/可信度字段已废除，禁止回流。

## 2. 维度字段写法

- `medium` 记录画法媒介；`tone` 记录氛围，可多选；`subject` 只记录可选上下文，风格层的题材可以为 N/A。
- 缺失值保持 `null`，不得推断或为了覆盖率强行补齐。实时覆盖率见生成的 [维度覆盖率](dimension_coverage.md)。
- `medium` / `tone` 只能按已批准的逐批视觉判读补填；探针题材由提示词给定，不据此填 `subject`。
- subject 补全队列已关停；tag 分布、WD14 等自动通道未过门槛，禁止直接写入主库。

## 3. tier 用途等级

公式以 Theta 快照 `volume_raw`（即 `post_count`）为主轴，`uniqueness_raw` 为 T0 门槛：

| 档 | 公式条件 | 含义 |
|---|---|---|
| T0 首选 | `volume_raw ≥ 2500` 且 `uniqueness_raw > 3.77` | Theta 快照帖数较高且独特性达标 |
| T1 核心 | `volume_raw ≥ 1500` | Theta 快照帖数较大 |
| T2 常规 | `volume_raw ≥ 800` | Theta 快照帖数中等 |
| T3 长尾 | 其余；缺少 `volume_raw` 也落 T3 | Theta 快照帖数较小或资料缺失 |

人工 uplift 只升不降，集中在 `data/tier_manual_overrides.json`（当前 24 条，每条必须有 reason）。校验器按“公式 + override”复算存储值，并拒绝过期或不符合只升不降规则的 override。当前 artist 分布为 **T0 36 / T1 96 / T2 331 / T3 161**；style 单元无 `tier` 字段。

`quality_thresholds` 与 `*_raw` 保留在主库供核对，但质量分档角标已删除，前端不运行时派生质量档（low/mid/high）。tier 不设筛选轴，界面仅显示 T0/T1 小角标。

**排序指标轻量标注（2026-12-30）：** 排序为「Theta 快照帖数」或「上游 Unique」时，`cardHtml()` 在 `card.chead` 末尾追加 `span.mval`，只显示**当前排序键**的原值：`volume_raw` 千分位整数、`uniqueness_raw` 原精度小数。其余排序（名称/随机）不渲染该元素，提示词条层结构性无 Theta 快照指标、留空。缺失值显式渲染为 `—`（`.mval.miss`），不得用 0 或留空冒充；`title` 悬停给字段名。含义只在 `#sortnote` 图例里声明一次（来源、非官方/非质量、`—` 含义、缺失排最后），卡片不重复单位与字段名。不新增排序键、不新增角标、不参与 tier 计算，`docs/` 与主库字段口径不变。

## 4. 指纹形式规范（F 等级）

F 等级只按现有文本形式派生，不新增字段；它不是维度覆盖度：

| 等级 | 判定 | 当前 artist 数 | 当前 style 数 |
|---|---|---:|---:|
| F0 空 | 指纹为空 | 118 | 54 |
| F1 简述 | 非空且未达 F2/F3 | 233 | 48 |
| F2 标准 | 长度 ≥60，且未达 F3 | 273 | 0 |
| F3 详述 | `【` 标记 ≥3 且长度 ≥100 | 0 | 0 |

### 4.1 写法要求

- 不使用 Markdown `**` 等标记；不写其他单元的 tag，避免搜索串扰。
- 不把 IP 角色或 IP 特征写成画师指纹；IP 绑定由 `ip_id` 单一表达。
- 不编造样本图不支持的区分特征；同组共用描述必须明确说明是分组文案，不能据此主张身份相同。
- 不为凑字数或升级 F 等级而同义反复；F1 是合法终点，不是待完成的缺口。
- 卡面指纹正文不重复可见的“风格指纹”前缀，保留屏幕阅读器语义标签。

### 4.2 样本图边界

- 三个网站共四个图片通道（ThetaCursed、Animadex、Mooshie p2/p1）的样图都是固定提示词/场景的生成探针，不是原始画师作品。
- 生成文字乱码/缺失、跨标签角色或构图相似均不能作为身份判定、合并、提升或改名依据。
- 不得擅自合并标签、提升 deferred、改变计数/样图或把跨源计数相加。

## 5. 来源与帖数措辞

“三源”指 **ThetaCursed、Mooshie、Animadex**；Mooshie 1/2 是同站两个图片通道。仓库内快照只作来源留痕，不是当前主库或构建输入：

| 来源 | 仓库内快照 | 计数字段与日期边界 |
|---|---|---|
| ThetaCursed | `raw-archive/data/thetacursed_data.js`，42,509 行 | `post_count` / `uniqueness_score`；最低 `post_count=45` |
| Mooshie | `raw-archive/data/mooshie_all.json` 等，42,197 行 | `postCount`；manifest `generatedAt=2026-06-16T06:23:52.660127+00:00` |
| Animadex | `raw-archive/data/animadex_artists.json`，15,879 行 / 442 pages | `count`；本地 `fetchedAt=2026-12-27`，没有独立公开的 `uniqueness_score` |

`uniqueness_score` 是 ThetaCursed 基于 CLIP 嵌入 + KNN 的风格独特性排名（Uniqueness Rank），用于在全球热门/收藏之外发现风格辨识度高的画师；它不是帖数、不是质量分，也不证明训练证据。Animadex 没有对应的独立 `uniqueness_score`。

比较计数时必须同时写明：**来源、booru、快照、精确 tag、计数字段、inclusion/filter 规则和 alias 解析**。Mooshie 与 BetaDoggo 的 42,197 行及计数一致，只支持“索引一致/同源或派生关系相容”，不能证明 Anima 官方训练计数来自 Mooshie。来源键相匹配只作诊断，不替代身份裁决；`criin` / `criin_(659503)`、`oyari_ashito` / `ooyari_ashito` 等仍需个案裁决。

- 官方 [Anima 模型卡](https://huggingface.co/circlestone-labs/Anima) 只支持 **2025 年 9 月（月份）**的 anime 数据知识截止，没有精确日或 per-tag 实际训练计数。
- BetaDoggo 的 `2025-09-01` 只是该第三方 CSV 的 cutoff，不是官方模型卡日期；其 CSV 不是构建或交接依赖。
- Danbooru / Gelbooru 的实时值只作诊断，不得回写历史快照。

- alias 只能作为显式本地搜索规范化决策；校验器禁止自指、重复和跨单元 alias，不授权合并计数、替换样图或改写上游快照。

**已批准的 `@youyume-kun` 例外：**主标签保持 `@youyume-kun`，本地 alias 为 `@youmu-kun`，usage note 是未验证经验提示，不进入风格指纹。Danbooru 的活 alias 为 `youmu-kun → youyume-kun`（2025-04-25），仅作身份诊断。主库/Theta 快照为 `post_count=1631`、`uniqueness_raw=26.25`；Mooshie/BetaDoggo 独立记录 `youyume-kun=286`、`youmu-kun=1335`；Animadex 的 `youmu-kun=946` 不是精确 canonical 行；Danbooru live `post_count=2840` 仅作诊断。不得相加、替换历史快照或混合样图。变更前主库快照 SHA-256 为 `18f7c594a5d9ad778854b805fcddaff258a44ef05eed4fb9947b480e31177436`，仅作历史校验留痕；当前主库哈希以 `manifest.json` 为准。

## 6. 主库、归档与派生文件

- `artists.json` 是权威主库；`data/deferred_candidates_archive.json` 是 897 条 deferred 归档，`data/tier_manual_overrides.json` 和 `data/head_marks.json` 是现役人工清单。
- `anima_style_library.html`、`docs/dimension_coverage.md`、`manifest.json` 由主库派生，不手工维护。修改后运行 `python3 scripts/validate_library.py --rebuild` 和 `python3 -m unittest discover -s tests -v`。
- `raw-archive/` 保留上游快照和历史捕获，`raw-archive/MANIFEST.json` 记录 13 个文件的路径、字节数和 SHA-256。清理不能仅依据过期 handoff 删除上游 dumps 或历史证据。
- 原始上游源表保留为 `sources/anima01_artists-styles.md`；历史源表中的 T0–T7 与现行 `tier`/`prompt_layer` 不是同一分类体系。

## 7. 准入、清理与当前制作边界

1. **存在性双查**：单个或策展新增需在 Danbooru 本体或 Safebooru 可查到且帖数大于 0；单源零命中不构成死 tag 证据。历史批量入仓不自动重跑全量核查。
2. **样本**：至少一个来源（Mooshie 1/2、ThetaCursed、Animadex）应有可复现样本，准入政策沿用“至少一个来源有 ≥2 张样本”。零图不能直接进入 core；校验器要求 artist 有图或显式 `images_pending=true`。
3. **Theta 快照帖数不是硬删除门槛**：历史头部批量沿用 Theta 快照 `post_count ≥ 800` 且 `uniqueness_score ≥ 3.77` 及来源存在性要求，但这不是实际训练计数，也不禁止按来源证据策展较低快照帖数的画师。禁止仅按 Theta 快照帖数删除存量。
4. **身份**：与现有单元同人但 tag 不同必须个案裁决，不得自动合并。
5. **清理触发**：双查零命中、样本源全部失效或身份证伪时，移入 deferred 并留裁决证据，不硬删、不自动回迁。

详细散文指纹生产已停产，F0 是当前预期终态；F1→F2 升级队列、API 起草、subject 补全和 tag/WD14 自动写入均保持停用，F0/F1 不是自动工作队列。头部轻标注由 `data/head_marks.json` 手工维护，每条保留 reason。旧批次脚本、提示词和 Key 管理说明不属于现役流程。

T3 维度缺口补填、单 URL 图片健康抽查、上游快照刷新后的门槛复算只能另行逐批批准，且不得直接变成准入列表；任何未来重启停用通道都需新的维护者裁决、证据门槛和独立实现。
