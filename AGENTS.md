# Anima Style Library — AI 工作指引

## 1. 项目简介与核心目标
维护 Anima 视觉参考的精确标签、风格梯队和来源证据。原始目标是**静态 JSON + 单文件 HTML，供人浏览、比较并手动选择标签**；所有决议和方案都应回到这一目标与第一性原理，不为了“完整性”增加生产或审核流程。

## 2. 技术栈与关键依赖
- Python 3（标准库），构建与离线校验；无第三方依赖、无包管理文件。
- UTF-8 JSON、原生 JavaScript、HTML/CSS；页面模板为 `scripts/template.html`，由 `scripts/build_html.py` 注入数据生成单文件 HTML；无数据库、后端或前端框架。

## 3. 项目结构与架构说明
- `artists.json`：权威主库（schema **v0.4**），`core_units` 726 个（artist 624 + style 102；含 2026-12-27 头部批量 378 人图片条目），含 `ip_registry`（92 个 IP 的 id/display/zh/en 注册表，单元只存 `ip_id`）与 `quality_thresholds`（体量/独特性分档阈值；质量角标已删除，阈值与数值留数据不上页面）。
- 每单元含 `prompt_layer`（唯一分类主轴，B 档起无 category）：artist=`artist`（画师骨架），style 分氛围软注入（32）/ IP硬覆写（54，usage_notes=源文件「强制覆写效果」句，2026-12-28 导入）/ 媒介滤镜（16）（数据值仍为 T5/T6/T7，界面显示名去 T 编号）。T5 单元另有 `prompt_pack`（源词包原文，tag 为首段单拷、卡面可复制整包；2026-12-28）。IP 引力以 `ip_id` 单一事实表达（存在即绑定）。`tier`（T0–T3）为**用途等级**（选用优先级，2026-12-27 按 fingerprint_guide 重定义，取代旧来源批次语义）：公式 A 案（volume≥2500 且 uniqueness>3.77 →T0；≥1500 →T1；≥800 →T2；其余 T3），人工 uplift 只升不降见 `data/tier_manual_overrides.json`，校验器复算存储值；界面仅 T0/T1 角标，不设筛选轴。风格单元无 tier 字段（校验器拒绝）。分布 T0 36/T1 96/T2 331/T3 161。指纹详细散文生产已停产（2026-12-27 pivot）：头部批量中原 F0 队列已清零，余 118 人空指纹（110 位 T2 粗收尾时明示不写指纹 + 8 位 theta-gate 补入）为预期终态；维度仅按逐批批准的视觉判读粗填 medium/tone（见 fingerprint_guide §9.6 停产与收尾段），见 handoff。
- `anima_style_library.html`、`docs/dimension_coverage.md`、`manifest.json`：由主库派生，不手工维护（`--rebuild` 生成）。
- `data/deferred_candidates_archive.json`：897 条历史候选池归档（893 原候选剩余 + 4 位低体量零图画师，仅 tag+status），不进入核心浏览；归档只是「暂缓—待头部画师信息整合」，达标者可晋升并移出归档（2026-12-27 已晋升 26 人；四人零图裁决与头部批量清单原件已随 2026-12-28 整理与历史重写移出，结论见 handoff）。
- `data/` 现役仅三份（均入 manifest 哈希）：`data/deferred_candidates_archive.json`（897 条 deferred 归档，校验器核计数）、`data/tier_manual_overrides.json`（tier 人工 uplift 清单，校验器核对）、`data/head_marks.json`（头部轻标注 顶流/百搭/IP主美 清单，每条必留 reason，校验器核词表）。其余历史迁移/审计 payload 已于 2026-12-28 移出（历史已重写覆盖），结论见 handoff。
- `scripts/`：现役脚本仅 `build_html.py`、`validate_library.py`、`template.html`、`check_url_liveness.py`；一次性/已冻结脚本已移出工作树（历史已重写覆盖），禁止重跑。
- 2026-12-28 仓库整理：`history/`、`backups/`、`evidence/`、`audit-out/`、已结案 docs 与历史 data payload 已全部移出版本库（历史已于 2026-12-28 整体重写覆盖；结论回写 handoff/guide）。`evidence/` 的本地下载校验职责随之取消（校验器不再读取本地副本；现役不变量由「每画师至少一图」测试与单 URL 抽查承担）。原始上游倾泻（约 58MB：theta/animadex/mooshie dumps）随仓保留于 `raw-archive/`（维护者裁决：clone 后即可按 dumps 复跑门槛，免重新拉取与多次传输；清单见 `data/RAW_ARCHIVE_MANIFEST.json`）。

## 4. 开发环境搭建 & 常用命令
在项目根目录执行，无需 npm install：

```bash
# 只读语义 + 同步检查（词表、交叉引用、prompt_layer 一致性、派生同步、manifest）
python3 scripts/validate_library.py

# 仅在已批准的主库或派生逻辑变更后执行：重建 HTML、维度覆盖文档、manifest
python3 scripts/validate_library.py --rebuild

# 单元测试（语义变异用例 + 搜索基准 + 体积预算）
python3 -m unittest discover -s tests -v

# 仅在用户明确要求时检查指定的单个 URL
python3 scripts/check_url_liveness.py --url '<artists.json 中的问题 URL>'
```

全量 URL 扫描不是现役任务，单 URL 检查也不是常规构建步骤。

## 5. 代码风格与规范
- JSON 使用 UTF-8、`ensure_ascii=False`、`indent=2` 和末尾换行。
- 保留标签的精确拼写、`@` 和转义；归一化仅用于查找，不得生成新标签或合并画师。
- 现役脚本使用项目相对路径；页面模板改 `scripts/template.html`，不要把 HTML 写回 Python 字符串。

## 6. 测试要求
`validate_library.py` 做语义校验（tier/prompt_layer/维度词表/alias 交叉引用/ip 注册表/头部轻标注/images_pending 数据一致性）与派生同步检查；检查通过不证明画师身份、图像质量或 CDN 可用性（图片有 onerror 占位降级，CDN 存活以抽样为准）。`tests/test_library.py` 含变异用例与搜索基准；CI（`.github/workflows/ci.yml`）跑编译、rebuild、派生同步门（`git diff --exit-code`）、只读校验与单测。有意数据变更应先提交当前状态并通过 `--rebuild` 同步，不手改校验器或 manifest。

## 7. Git 工作流与提交规范
本地 Git 仓库位于项目根目录，当前分支为 `main`，已配置 `origin`：`https://github.com/wudioql/Anima-Style-Library.git`。不要自动提交、推送或新增/修改远程。GitHub Pages：`.github/workflows/pages.yml` 于 push `main` 部署根目录单文件页（artifact 仅含 `anima_style_library.html` → `index.html`）；首次启用在仓库 Settings → Pages 将 Source 设为 GitHub Actions，发布至 `https://wudioql.github.io/Anima-Style-Library/`。workflow actions 已升 Node 24 运行时（checkout@v5、configure-pages@v6、upload-pages-artifact@v5、deploy-pages@v5；CI 同升 checkout@v5 / setup-python@v6）。

## 8. 关键设计原则与约束
- 修改主库前先提交当前状态（一批一提交即备份点；`backups/` 已 gitignore，不再入仓），并通过 `validate_library.py --rebuild` 同步派生文件。
- 不自动合并标签、提升 deferred、删除历史证据或提交推送。新增画师准入见 fingerprint_guide §8（存在性双查 + 样本源；禁止按 theta 体量删存量）。
- 全量 URL 扫描已撤回；不要恢复模型出图、人工逐张确认审核或替代验证体系。仅在用户明确要求时检查指定的单个 URL。
- 维度补值政策（2026-12-27 pivot 后）：详细指纹停产；medium/tone 仅按用户逐批批准的视觉判读补填（探针图只判渲染与氛围，不判 subject——题材为提示词给定）；未经批准不填值、不迁移 `传统媒介`/`波普插画` 等 legacy 词；WD14/tag 自动通道未过门槛（P≥0.6/R≥0.5），禁止以自动标签充数。Scheme A 语义已写进 `dimension_semantics`。
- 浏览器默认全量显示（按 prompt_layer 分组），搜索为归一化分词模糊匹配（小写、`_`/`@`/括号/转义等价，多词分开且每词须命中同一单元；字段含维度值与指纹，T5/T6/T7 层代码可搜，≥3 字允许紧凑串缺字子序列）；卡面无体量/独特性角标（2026-12-28 删除，阈值过期）；样本来源为 thetacursed/animadex/Mooshie 2/Mooshie 1（四源均手动开关、p2/p1 分开可选；2026-12-28 维护者决定 theta 第一、animadex 第二、默认仅 theta，mooshie 指令性探针降权），无该来源样本时显示提示不自动回退，不设 cover/gallery。风格三层（T5 氛围软注入/T6 IP硬覆写/T7 媒介滤镜）为纯文本词条：数据层无样本图、页面不显示图片区（2026-12-28 维护者裁决）。页面支持浅/深双主题（默认跟随系统，页眉按钮手动三态切换并以 localStorage 记住偏好）；筛选面板可收起（桌面默认展开、窄屏默认收起，带活动筛选的深链自动展开，收起时「筛选」按钮徽章显示活动筛选数）。
- `family_tags` 与 `category` 已于 B 档废除并删字段（校验器列为死字段拒绝回流）：前者无选择价值，后者语义由 `prompt_layer` + `ip_id` 覆盖；tier 自 2026-12-27 为用途等级（§3），是选用优先级信号，不得改作 prompt 分类轴。
- 死字段（v0.3 的 quality_tier/verified/trust_*/render_notes/best_for 及多套 ip_*、quality 对象、dimension_counts 存储值）已删除，禁止回流；`*_raw` 数值与 `quality_thresholds` 保留在数据中供核对（质量角标已删，不再运行时派生）。

## 9. AI 代理行为守则
- 当前状态以实际 JSON 与 `docs/handoff.md` 为准，不依赖旧 review 叙述。
- 不重跑已冻结的一次性脚本或已归档文档所描述的操作（工作树已无此物，结论见 handoff dated 记录）。
- 用户明确留待后续的项目不得擅自检索、回填或合并。
- 2026-12-28 起仓库只保留现役文件集（见上条整理说明）；不把已移出内容改造回新的逐张审核流程。

## 10. 常见陷阱 & 已知问题
- HTML/搜索中的反斜杠标签应先归一化（模板 `norm()`：去 `\(` `\)`、`@_()` 统一为空格），不要直接原始字符串搜索。
- 复制 tag 默认保留 `\(` `\)` 转义：本地生图语法中括号是权重符号，**必须**带反斜杠；脱转义仅在筛选栏「复制保留 \(\) 转义」开关关闭时发生。不得自作主张默认脱转义（2026-12-27 曾误改并回滚）。
- 上游 T0–T7 源表（唯一保留的原始源文件）存于 `sources/anima01 画师+风格库-改.md`，与现役 `tier`（用途等级）/`prompt_layer`（T5/T6/T7）的对应关系见 handoff；v0.1 spec 草案已移出，不作为任务或批准依据。
- manifest 不一致时先确认是否有意修改，再按批准范围执行 `--rebuild`，不要手工拼接哈希。

## 11. 其他
- 人类概览见 `README.md`；当前状态与证据路径见 `docs/handoff.md`；许可证见 `LICENSE` 与 `DATA-NOTICE.md`。指纹写法、描述等级（F0–F3）与 tier 用途定义见 `docs/fingerprint_guide.md`。
