# Anima Style Library — AI 工作指引

## 1. 项目目标与边界

维护 Anima 视觉参考的精确标签、风格梯队和来源证据。核心目标是**静态 JSON + 单文件 HTML，供人浏览、比较并手动选择标签**。不要为了“完整性”增加生产、扫描、自动审核或替代验证流程。

当前主库 schema **v0.4**：726 core（624 artist + 102 style），897 deferred，2466 artist images，0 pending，92 IPs。实际字段和计数以 `artists.json` / `manifest.json` 为准。

## 2. 技术栈

- Python 3 标准库：构建与离线校验，无第三方依赖、无包管理文件。
- UTF-8 JSON、原生 JavaScript、HTML/CSS。
- 模板为 `scripts/template.html`；`scripts/build_html.py` 注入数据生成根目录 `anima_style_library.html`。
- 可选浏览器测试使用 Playwright/Chromium，不纳入默认 CI 依赖。

## 3. 项目结构

- `artists.json`：权威主库。`core_units` 为当前核心数据；`deferred_archive` 指向 `data/deferred_candidates_archive.json`。
- `anima_style_library.html`、`docs/dimension_coverage.md`、`manifest.json`：由主库派生，不手工维护；`--rebuild` 同步。
- `favicon.svg`：页签图标的唯一可编辑源文件；模板把同一图形以 data URI 内嵌，生成页保持单文件自包含。PNG/ICO 等位图衍生物不入库（Pages 只部署单个 HTML，外部图标会 404）。
- `data/`：仅三份现役数据——`deferred_candidates_archive.json`（897 条）、`tier_manual_overrides.json`（24 条人工 uplift）、`head_marks.json`（头部轻标注及 reason）。三份均在主 manifest 哈希内。
- `scripts/`：`build_html.py`、`validate_library.py`、`template.html`、`check_url_liveness.py`。不要恢复已冻结的一次性脚本。
- `tests/`：`test_library.py` 为默认 Python 回归；`browser_smoke.py` 为可选 Playwright 回归；`ui-verification-20261229.json` 是最近一次 UI 验证结果。
- `docs/`：仅保留当前活文档 `handoff.md`、`fingerprint_guide.md` 和生成的 `dimension_coverage.md`。不堆叠 dated 审计、重复 Markdown/JSON 或旧批次记录；所有交接与构建输入必须位于仓库内。
- `sources/anima01_artists-styles.md`：唯一保留的上游源表；历史 T0–T7 与现行 `tier`/`prompt_layer` 不是同一分类体系。
- `raw-archive/`：上游快照和历史捕获，`data/` 与 `history/` 分开；`raw-archive/MANIFEST.json` 是唯一清单，记录 13 个文件的路径、字节数和 SHA-256。它不是当前主库，也不能证明实际训练计数。

根目录 `history/`、`backups/`、`audit-out/`、`evidence/` 不是现役输入。不要把大型截图、参考 clone、工作区缓存或沙箱路径搬回仓库。

## 4. 常用命令

在项目根目录执行：

```bash
# 只读语义、交叉引用、派生同步和 manifest 校验
python3 scripts/validate_library.py

# 仅在已批准的主库或派生逻辑变更后重建
python3 scripts/validate_library.py --rebuild

# 默认Python测试
python3 -m unittest discover -s tests -v

# 仅在用户明确指定时检查单个 URL，不执行全量扫描
python3 scripts/check_url_liveness.py --url '<artists.json 中的问题 URL>'
```

可选浏览器回归（需另行安装 Playwright/Chromium）：

```bash
ANIMA_CHROMIUM_EXECUTABLE=/path/to/chrome-headless-shell \
  python3 tests/browser_smoke.py
```

默认测试目标为生成的 `file://` HTML，报告写入 `tests/ui-verification-20261229.json`；可用 `--url` / `--output` 覆盖。浏览器测试会中断外部图片/字体请求，只验证 UI 行为，不验证 CDN 可用性。

## 5. 数据与代码规范

- JSON 使用 UTF-8、`ensure_ascii=False`、`indent=2` 和末尾换行。
- 保留标签精确拼写、`@` 和转义；归一化仅用于查找，不得生成新标签或合并画师。
- `prompt_layer` 是分类主轴；artist 为 `artist`，style 为 `T5/T6/T7`。style 不得有 `tier` 字段。
- `tier` 仅 artist 的用途等级：公式使用 Theta 快照 `volume_raw` / `post_count` 与 `uniqueness_raw`，人工 uplift 只升不降，见 `data/tier_manual_overrides.json` 和 `docs/fingerprint_guide.md`。
- **`volume_raw` 必须始终表述为 Theta 快照 `post_count`（界面“Theta 快照帖数”），不得写成官方或已验证的实际训练计数。** 不同来源的 `post_count` / `postCount` / `count` 不能混算。
- `uniqueness_raw` 必须表述为 Theta 快照 `uniqueness_score`，即 ThetaCursed 用 CLIP 嵌入 + KNN 计算的**风格独特性**分数；不得写成帖数、热度或质量分。卡片轻量标注只显示当前排序键原值，缺失为 `—`（非 0），单位与定义只在 `#sortnote` 图例声明。
- alias 只能作为显式本地搜索规范化决策；校验器禁止自指、重复和跨单元 alias，alias 不授权合并计数、替换样图或改写上游快照。
- `medium/tone/subject` 缺失值不推断。详细指纹生产、subject 补全、tag/WD14 自动写入和 API 起草通道均已停用。
- 头部轻标注由 `data/head_marks.json` 手工维护，每条必须有 reason；不恢复旧公式派生。
- 原始样图是固定提示词/场景的生成探针；文字乱码、缺失或视觉相似不作身份判定、合并、提升或改名依据。

## 6. 浏览器契约

- 默认全量显示，四层总览为单选；点击当前层可取消，未选=全部。
- 排序在当前可见层内：名称 / Theta 快照 `post_count` / 上游 Unique / 固定种子随机；缺失值始终在后。
- 排序为「Theta 快照帖数」或「上游 Unique」时，卡片末尾轻量显示当前排序键原值（`span.mval`，缺失为 `—`）；只显示当前键、不常显、不参与 tier，含义由 `#sortnote` 图例统一声明，不得在卡片上重复单位或字段名。
- 内容筛选为层、medium、tone、head 和 search；subject 不在筛选面板。
- “样本显示”和“复制设置”独立于“筛选”面板。清除筛选调用同一个原地 `resetFilters()`，不刷新页面，重置层/medium/tone/head/search，保留排序、样本显示/来源和复制设置；主按钮与空状态按钮复用它。
- URL 保留层、内容筛选、搜索、排序/方向/seed 和来源状态；兼容旧层链接，`sources=` 表示空来源。来源深链不强开移动端内容筛选面板。
- 复制 tag 默认保留 `\(`/`\)` 转义；脱转义只能通过独立“复制设置”开关。不要自作主张改变默认。
- 浅/深双主题、可收起面板、窄屏布局和纯文本风格层为现行设计，不要随文档整理改动。

## 7. 测试与派生文件

`validate_library.py` 检查词表、交叉引用、tier/prompt_layer、alias、IP、头部标记、图片 Pending 数据、死字段和指纹 Markdown，以及 HTML/coverage/manifest 同步。检查通过不证明画师身份、图像质量或 CDN 存活。

`tests/test_library.py` 含语义变异用例、搜索基准、UI contract 和 raw/gzip 体积预算。CI（`.github/workflows/ci.yml`）执行编译、rebuild、`git diff --exit-code`、只读校验和单测。

修改主库或模板后：

1. 先提交当前状态作为备份点（维护者明确要求时）。
2. 编辑 `artists.json` 或 `scripts/template.html`，不要手改生成 HTML。
3. 运行 `python3 scripts/validate_library.py --rebuild`。
4. 运行 Python 测试；UI 变更还需运行相关 Playwright 回归并更新 `tests/ui-verification-20261229.json`。
5. 检查 `git diff --check` 和最终 diff，再提交。

## 8. Git 工作流

本地仓库在项目根目录，当前分支为 `main`，`origin` 为 `https://github.com/wudioql/Anima-Style-Library.git`。

- 不自动推送、新增或修改远程；仅在用户明确要求时进行本地 commit。
- GitHub Pages 由 `.github/workflows/pages.yml` 部署根目录单文件 HTML；不手动修改 workflow 以完成文档整理。
- 提交前确认没有无关文件、缓存、密钥或绝对沙箱路径进入版本库。

## 9. 常见陷阱

- 搜索和复制都要区分原始标签与归一化形式；不要直接用原始字符串替代 `norm()`。
- 复制默认保留反斜杠转义，因为本地生图语法中括号可表示权重。
- manifest 不一致先确认是否有意修改，再按批准范围 `--rebuild`，不要手工拼接哈希。
- 不要根据历史源表、raw dump 或 dated 审计恢复已撤回流程；当前规则见 `docs/fingerprint_guide.md` 和 `docs/handoff.md`。
- 图片健康只做明确指定的单 URL 抽查，不恢复全量扫描。

## 10. 文档索引

- 人类概览：`README.md`
- 当前状态与后续边界：`docs/handoff.md`
- 数据、指纹、tier、来源与准入规范：`docs/fingerprint_guide.md`
- 最近一次可选浏览器回归结果：`tests/ui-verification-20261229.json`
- 权利声明：`DATA-NOTICE.md`；许可证：`LICENSE`
