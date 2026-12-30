# 交接文档 — 2026-12-30

> 克隆仓库后只使用仓库内文件，无需其他本地材料。当前事实以 `artists.json` 和 `manifest.json` 为准；历史过程记录不作为现役任务输入。

项目目标始终是**静态 JSON + 单文件 HTML，供人浏览、比较并手动选择标签**。不要为“完整性”增加生产、扫描或自动审核流程。

## 1. 当前状态

| 项目 | 当前值 |
|---|---|
| 主库 | `artists.json`，schema **v0.4** |
| 核心 | **726** 单元：624 artist + 102 style |
| Artist 构成 | 238 curated + 378 head-batch + 8 theta-gate additions |
| Deferred | **897** 条，位于 `data/deferred_candidates_archive.json` |
| 画师样图 | **2,466** 个 URL，`images_pending` 为 **0** |
| IP 注册表 | **92** 个，单元通过 `ip_id` 引用 |
| 提示层 | artist 624 / T5 32 / T6 54 / T7 16 |
| Artist tier | T0 36 / T1 96 / T2 331 / T3 161 |
| Artist 指纹 | F0 118 / F1 233 / F2 273 / F3 0 |

维度缺失值不推断，实时覆盖率见 [生成的覆盖率](dimension_coverage.md)。主库与派生文件哈希见 [`../manifest.json`](../manifest.json)。

## 2. 仓库结构

- 根目录：`artists.json` 是权威主库；`anima_style_library.html`、`docs/dimension_coverage.md`、`manifest.json` 由主库派生。`favicon.svg` 是页签图标的唯一可编辑源文件，生成页以 data URI 内嵌同一图形；PNG/ICO 衍生物不入库。
- `data/`：三份现役数据——deferred 归档、tier overrides、head marks。
- `scripts/`：模板、构建、语义校验和单 URL 检查。
- `tests/`：Python 回归、可选 Playwright 回归及 `ui-verification-20261229.json`。
- `docs/`：当前交接、数据/指纹/tier 规范和生成的维度覆盖率。
- `sources/anima01_artists-styles.md`：上游源表；历史 T0–T7 与现行分类不是同一体系。
- `raw-archive/`：仓库内的上游快照与历史捕获；`MANIFEST.json` 列出 13 个文件的路径、字节数和 SHA-256。它不是当前主库；清理不能仅依据过期 handoff 删除 dumps 或历史证据。

## 3. 界面契约

- 默认显示全部 726 个单元；四层总览为单选，再次点击当前层可取消，未选层表示全部。
- 在当前可见层内排序：名称、**Theta 快照 `post_count`**、上游 Unique、固定种子随机。缺失指标始终在后。
- 按体积/独特性排序时，卡片末尾轻量显示当前排序键原值（`volume_raw` 千分位、`uniqueness_raw` 原精度），缺失显式为 `—`，提示词条层留空；默认排序与卡片其余状态不变。口径与 `—` 含义只在 `#sortnote` 图例声明一次。
- 内容筛选为层、medium、tone、head 和搜索；subject 数据保留并可搜索，但不恢复 subject 筛选或补全队列。
- “样本显示”和“复制设置”独立于内容筛选面板。清除筛选不刷新页面，重置层/medium/tone/head/search，保留排序、样本显示（含来源）和复制设置；主按钮和空状态按钮共用 `resetFilters()`。
- 层、内容筛选、搜索、排序/方向/seed 和来源同步 URL；兼容旧单层/多层/逗号分隔链接，`sources=` 表示空来源。来源深链不强开移动端内容筛选面板。
- 复制 tag 默认保留 `\(`/`\)` 转义，只有独立“复制设置”开关可以关闭。三个风格层为纯文本词条。
- 支持浅/深双主题和可收起筛选面板；窄屏默认收起内容筛选，来源深链仍显示样本显示。

## 4. 来源与计数口径

“三源”指 **ThetaCursed、Mooshie、Animadex**；Mooshie 1/2 是同站两个图片通道。

- Theta 的 `volume_raw` 来自快照 `post_count`，界面称“Theta 快照帖数”；`uniqueness_raw` 来自快照 `uniqueness_score`，是 CLIP 嵌入 + KNN 的风格独特性分数（不是帖数或质量分）。Mooshie 使用 `postCount`，Animadex 使用 `count`。
- 不得混算不同来源/快照的计数，也不得把索引计数描述为已验证的实际训练帖数。
- 官方 Anima 模型卡只支持 **2025 年 9 月（月份）**的 anime 数据知识截止，不公开精确日或 per-tag 实际训练计数。
- 样图是固定提示词/场景的生成探针；文字乱码、缺失或视觉相似不能作为身份判定、合并、提升或改名依据。
- `@youyume-kun` 的本地 alias 和 usage note 是已批准的特殊裁决，不属于风格指纹，也不授权合并计数或样图。

## 5. 验证与复现

在仓库根目录执行：

```bash
python3 scripts/validate_library.py
python3 -m unittest discover -s tests -v
```

只有已批准的主库或模板变更时才重建：

```bash
python3 scripts/validate_library.py --rebuild
```

当前结果：语义/派生/manifest 校验通过，Python **39/39** 通过。可选浏览器回归为 **69/69**（含排序指标轻量标注断言），桌面、390px mobile 和 `file://` 均无 JavaScript page error；报告见 [`../tests/ui-verification-20261229.json`](../tests/ui-verification-20261229.json)。浏览器测试会中断外部图片/字体请求，不验证 CDN 可用性。

可选浏览器命令：

```bash
ANIMA_CHROMIUM_EXECUTABLE=/path/to/chrome-headless-shell \
  python3 tests/browser_smoke.py
```

默认报告写入 `tests/ui-verification-20261229.json`。仓库内 raw archive 清单的 13 个文件已按字节数和 SHA-256 校验。

## 6. 后续边界

- 不自动合并标签、提升 deferred、改写上游快照或执行全量 URL 扫描。
- 详细指纹生产、API 起草、subject 补全和 tag/WD14 自动写入均保持停用；F0/F1 不是自动工作队列。
- T3 维度缺口只在另行批准的批次中处理；图片健康只做明确指定的单 URL 抽查。
- 架构保持静态 JSON + 原生 JavaScript + Python 标准库构建；只编辑 `scripts/template.html`，不手改生成 HTML。
- 本地 commit 仅在维护者明确要求时进行，不自动推送或修改远程。

## 7. 安全接手

1. 克隆后直接阅读 `README.md`、`AGENTS.md` 和本文件，再运行上面的只读校验与 Python 测试。
2. 改数据语义前阅读 `docs/fingerprint_guide.md`；历史源表、raw 快照和 Git 历史不代表新流程的批准。
3. 经授权的改动只编辑主库或 `scripts/template.html`，运行 `--rebuild`，再执行 Python 和相关浏览器回归。
4. 不需要仓库外的临时目录、原审计目录、CSV 或备份；如需历史来源核查，只使用 `raw-archive/` 内材料并另行记录口径。
