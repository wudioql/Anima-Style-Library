# Handoff — 2026-12-28（仓库整理后现状）

This is the current handoff for an agent with no conversation context. It describes state, not a request to repeat earlier work.

The repository's original goal and first principles govern every current decision: **static JSON + single-file HTML for human browsing, comparison, and manual tag selection**. Do not add production, scanning, or review workflows merely for completeness.

执行依据：`Anima-Style-Library_第一性原理复审与演进方案_20261228.md` 与 `Anima复审_四点回应与修订_20261228.md`（方案 B，存于仓库外工作区根目录）。本次重构前备份原件已随 2026-12-28 整理移出（旧历史已重写覆盖）。

## Current baseline

Project root: 仓库根目录（clone 后任意本地路径；沙箱内为 `/home/user/project`）。

- Authority: `artists.json` (schema **v0.4**); HTML、维度覆盖文档与 manifest 由其派生。
- Current snapshot: 726 core units (624 artist = 238 curated + 378 head-batch + 8 theta-gate补入，102 style)，897 archived deferred（893 原候选剩余 + 4 位零图画师；26 位原候选已达头部定义晋升，见下），2466 artist sample-image URLs，`images_pending` 为 0；118 位画师条目指纹留空（110 位 T2 粗收尾 + 8 位 theta-gate 补入，详细指纹停产后的预期终态），渲染为 `（暂无描述）`；指纹分布 F0 118 / F1 233 / F2 273（画师）。
- Master SHA-256 见 `manifest.json`（约 666KB，原 v0.3 为 463,173）。
- HTML SHA-256 见 `manifest.json`（约 557KB，原 405KB）。
- Layers: artist（画师骨架）624、氛围软注入（T5）32、IP 硬覆写（T6）54、媒介滤镜（T7）16（`prompt_layer` 为唯一分类主轴，校验器强制每种 type 的合法取值；界面显示名去 T 编号，数据值不变）。
- IPs: `ip_registry` 92 条（id/display/zh/en），170 单元以 `ip_id` 引用；原五列 ip_* 已删。
- Browser: `anima_style_library.html`（模板 `scripts/template.html`）。默认全量 726 显示，按提示层分组；提示层、画法/氛围与头部轻标注（顶流/百搭/IP主美）筛选（题材筛选行已摘除，subject 数据保留、卡片徽章照常），状态同步 URL（含画法/氛围），按 `/` 聚焦搜索。一键复制 tag 默认保留 `\\(`/`\\)` 转义（本地生图权重语法），筛选栏可关开关脱转义；层筛选下另有堆叠规则提示（氛围软注入与 IP 硬覆写互斥、媒介滤镜最多 2 个）。页面支持浅/深双主题：默认跟随系统，页眉按钮可手动三态切换（跟随系统→浅色→深色）并以 `localStorage` 记住；筛选面板可收起（桌面默认展开、窄屏默认收起、带活动筛选的深链自动展开，收起时筛选钮徽章显示活动数），锚点滚动偏移按顶栏实高动态适配。页面标题为英文 `Anima Style Library`；风格三层（T5/T6/T7）为纯文本词条——数据无样本图、页面不显示图片区，仅画师层有图。搜索为分词模糊匹配：归一化（小写、`_`/`@`/括号/转义等价）后多词空格分开、每词须命中同一单元，字段含 tag/中文名/别名/IP/维度值/层级（含 T5/T6/T7 代码）/头部标记/tier/指纹/usage_notes，≥3 字词另允许在 tag·中文名·IP 紧凑串中按序缺字子序列命中（如「明日舟」→明日方舟；基准见 `tests/test_library.py`）。
- Sample images: 来源为 **thetacursed → animadex → Mooshie 2 → Mooshie 1**（四源均手动开关、p2/p1 分开可选，默认仅 thetacursed；2026-12-28 维护者决定 theta 第一、animadex 第二，mooshie 指令性探针降权），无该来源时不回退，`<img onerror>` 占位降级。
- Tier 语义（2026-12-27 重定义）：`tier` 为用途等级（选用优先级）——公式 A 案（volume≥2500 且 uniqueness>3.77 →T0；≥1500 →T1；≥800 →T2；其余 T3），24 条人工 uplift 只升不降（旧 T0 逐人核准：10 人保 T0、5 人保 T1；无体量 IP 名家 9 人），校验器按公式+overrides 复算；分布 T0 36 / T1 96 / T2 331 / T3 161。界面仅 T0/T1 角标，不设筛选轴。风格单元已删 tier 字段。旧来源批次语义快照原件已随整理移出；规范全文 `docs/fingerprint_guide.md`，`tier_semantics` 已写进主库。
- Dimensions: 保留物理键 `medium/tone/subject`，语义按 Scheme A 写入 `dimension_semantics`（tone=氛围多选，subject=可选 context，style subject N/A）。覆盖率见生成的 `docs/dimension_coverage.md`。维度迁移候选已结案（0 候选 / 0 歧义，payload 已随整理移出）。
- Audit archive: 指纹批次 4–16 报告、维度判读记录与封存 `fp_batch.py` 等审计产物已随 2026-12-28 整理移出版本库，结论均已写回主库与下方 dated 记录；正文中 `audit-out/...` 路径为历史位置，非现役任务输入。
- 已删字段（禁止回流，校验器强制）：quality_tier/volume_tier/uniqueness_score_tier/render_tier/render_notes/best_for/verified/trust_basis/trust_note/quality 对象/style 旧 medium/ip_name/ip_display/ip_key/ip_zh/ip_en/顶层 dimension_counts 与 trust_model。质量角标已删（`*_raw` 数值与阈值留数据不上页面）。指纹已去 `**` Markdown（146 条）；117 条与指纹小标签重复的 artist `usage_notes` 及 54 条重复 IP 警告句已删（迁移明细原件已随历史重写移出，结论见 dated 记录）；4 条 `name_zh` 尾随 `\` 已订正。
- Alias 清理（迁移报告全列，共 35 条）：删除 30 条 style 自指 alias、`painterly → impressionism` 跨单元 alias；`@neco → @necojishi/@necomi`、`@blade (galaxist) → @dagasi/@yohane` 跨单元 alias 解绑（6 个单元本体全部保留，身份是否同人待人工裁决，解绑可逆）。校验器禁止任何自指/跨单元 alias。
- Deferred archive: `data/deferred_candidates_archive.json`（897 条，仅 tag+status），仍在 manifest 哈希内；其重复 MD 渲染副本（`docs/deferred_candidates.md`）已在去重时删除，JSON 为唯一副本。归档语义：`暂缓—待头部画师信息整合`，达标可晋升移出（非永久排除，2026-12-27 维护者纠正）。
- Frozen history: 双 review JSON/MD 与一次性脚本（match_quality/review_dimensions/review_taxonomy/migrate_data_model/migrate_v04）等冻结档案已随 2026-12-28 整理移出工作树，校验器从不回写 review；`match_result.json` 已删。
- Raw dumps: 约 58MB 上游倾泻存于仓库内 `raw-archive/`（data/backups/history 三区，2026-12-27 移回以便接手；最大单文件 mooshie_all.json 35MB，在 GitHub 100MB 上限内，无需 LFS），校验和与原路径见 `data/RAW_ARCHIVE_MANIFEST.json`。
- Pre-migration backup: v0.4 与数据模型迁移前备份原件已随整理与历史重写移出，不再可回滚取回（结论见 dated 记录）。
- Zun/Doppel 具体裁决不变（`@zun \(artist\)`、Doppel 单元存在），但不再由校验器硬编码点名；以数据字段与通用规则约束。

## Standing scope decisions（仍然有效）

1. **维度补值政策（pivot 后）**。详细指纹生产停产（2026-12-27）；medium/tone 仅按逐批批准的视觉判读补填（F0 队列 110 人已粗收尾；自动通道未过门槛禁止充数）；不迁移 `传统媒介`/`波普插画` 等 legacy 词，54 个空指纹 IP 覆写 style 不自动补值。Scheme A 结构部分由 v0.4 落地（语义元数据、`prompt_layer`）。
2. 全量 URL 扫描已撤回；`scripts/check_url_liveness.py` 仅供明确点名的单 URL。图片健康以抽样为准（2026-12-27 抽样 12/12 存活）。
3. 不恢复模型出图、逐张人工确认或替代验证体系；不自动合并标签、提升 deferred/verified（verified 字段已删）、删除历史证据须谨慎评估（整理移出物已随历史重写不可取回，只留结论）。
4. 静态单文件 HTML + 原生 JS + Python 标准库构建不变；模板在 `scripts/template.html`，不要把页面写回 Python 字符串。
5. 修改主库前先提交当前状态（一批一提交即备份点），并用 `validate_library.py --rebuild` 同步；`--rebuild` 连跑两次应幂等（已验证）。

## Open items / 未来工作清单（2026-12-28 确认）

按「需裁决 / 可选执行 / 终态勿动」分列；接手者先读本节，再读文末 dated 记录。

**需维护者裁决（未裁决前不要动手）：**

1. **推送**：2026-12-28 收工整理已重组提交历史（全仓 8 个提交，`77b8d11` 之后的视觉迭代压为定版提交，见文末收工记录），须在维护者本机强制推送：`git push --force-with-lease origin main`（lease 校验失败时先 fetch 核对远端再用 `--force`；沙箱无 GitHub 凭据）。
2. **subject 轴去留**：171/616 已填、筛选面板已摘除；原 tag 分布 proposal + 逐人复核（guide §4.3）从未执行。二选一：正式关停补全队列维持现况，或立项 proposal。 **2026-12-28 裁决（第一性原理）：关停补全队列**——覆盖仅 171/616、分布集中于默认值类、探针题材本不可判断；已有数据保留于卡片维度与搜索，不再补填，筛选面板不恢复。
3. **F1 升级队列关停**：233 条老短指纹升级重写原排在 F0 队列之后，pivot 停产逻辑同样适用（指纹不进生成）。建议正式关停；关停后同步 guide §5 的 Tier×F 队列与 F3 表述。 **2026-12-28 裁决：关停**——指纹不进入生成，升级重写无收益面；存量短指纹保留并可搜索。
4. **派生角标**（顶流/百搭/IP主美）：公式派生不采用（百搭种子现行全 T2/T3、T0 有 ip_id 仅 1/36，公式恰分错）；2026-12-28 改为手工 `data/head_marks.json` 清单落地（见文末记录）。
5. **已填轴异常三人**：@rariatto medium=像素、@dishwasher1910/@rj medium=写实3D感 与四源探针呈现不符（属探针复现局限）；是否以真实作品图复核改值，未决前不改。 **2026-12-28 裁决：保持现值结案**——探针图是指令性复现，媒介不呈现不能证明原值错误，改值证据不达标；以真实作品图复核的成本与该维度收益不匹配。

**可选执行（需逐批批准）：**

6. **T2/T3 维度缺口批**：medium 未填 T2 16 / T3 66，tone 未填 T2 9 / T3 35（画师合计 medium 534/616、tone 572/616）。方法已固化（`audit-out/coarse110/`、`audit-out/t01dims/` 的 prep/apply 脚本与 chunk 格式同法），恢复时按 volume_raw 降序、T2 优先逐批判读，只填空轴。 **2026-12-28 注记：暂缓**——两轴覆盖已 534/572，剩余缺口多为低选用概率 T3 且探针判读媒介可靠性差，收益递减；恢复须逐批批准。**2026-12-28 更新：T2 缺口 22 人 25 轴已补填（见文末 t2dims 记录），画师合计 medium 550/616、tone 581/616；T3 缺口维持暂缓。**（theta-gate 8 人入仓后合计 medium 558/624、tone 589/624，T3 缺口 medium 66 / tone 35 不变。）
7. **图片健康抽查**：仅单 URL 抽查（政策禁止全量扫描）；`scripts/check_url_liveness.py` 可用。

**画师增删裁决（2026-12-28，已核查）**：删除——无。616 画师零图者 0、`images_pending` 0（最少 2 图/人；Mooshie 双变体全覆盖，theta 缺 4、animadex 缺 18 但均有他源图），「三源皆无」不存在，校验器与单测双锁。新加——不加。按头部定义（theta post≥800 ∩ uniqueness≥3.77 ∩ 三源交集）对现行 raw dumps 复算，core 外合格者为 0（theta 门内仅剩 8 名且全不在 animadex；deferred∩gate800=0 与档案规则一致）；降门槛到 post≥500 可得 ~540 名 T3 候选，代价是默认页膨胀近倍、浏览稀释并绕过 deferred 既有分诊，收益递减——不降门槛，上游 dumps 刷新后按原定义复跑。存量维度不整体重打标：探针图为指令性复现，媒介判断证据不优于原填值，整体重打只换噪声；仅补缺口（T2 已补，T3 暂缓）。

**界面与工程候选（2026-12-28 复审遗留，待裁决）：**
- qBadge 体量/独特性角标阈值过期（「高」档 586/603 几乎无区分度），建议删除角标只留数值或整段去掉。 **2026-12-28 已执行：删除（*_raw 数值仍保留在数据）。**
- CI 增加 rebuild 后 `git diff --exit-code` 显式门（现靠校验器内同步检查，双保险低成本）。 **2026-12-28 已执行：`ci.yml` 增加 `git diff --exit-code` 门。**
- 搜索 haystack 补维度词（画法/氛围词条值），使搜维度名可命中。 **2026-12-28 已执行并扩展为分词模糊搜索（见文末记录）。**
- 头部标记增补通道：按 `data/head_marks.json` 各条 reason 依据分钟级录入，不恢复指纹散文生产。

**终态（不是缺口，不要补）：**

8. 118 人空指纹（F0：110 位 T2 粗收尾 + 8 位 theta-gate 补入，停产终态）；T6 style 54 条空指纹且无维度（tag 本身即 prompt）；styles 维度大面积空（同理）；F3 = 0。API 起草通道封存（guide §9 仅备查），重启须重新裁决并重走启用门槛。

## Verification（本次重构实测）

- `python3 scripts/validate_library.py` 与 `--rebuild`：通过（语义 + 同步 + manifest 10 哈希）。
- `python3 -m unittest discover -s tests -v`：27 项通过（变异拒绝用例含 style 禁 tier / 公式不一致、头部标记词表/reason/重复、源序与 theta 默认、搜索基准、体积/死字段预算、指纹不重复断言）。
- 变异测试（副本）：T9 tier、回流 category 死字段/虚构维度值、错 prompt_layer、跨单元 alias、死字段、Markdown 指纹、未知 ip_id、无 images_pending —— 全部 exit 1；干净库 exit 0。
- Playwright（file:// + 外链拦截伪图）：默认 326 卡（v0.4 时点记录）、裸 `**【` 0、trust 噪音 0、pageerror 0；搜索 6 例全对；T6 层过滤 54 且 URL 同步；首卡 Mooshie 默认 2 图且 onerror 存在。2026-12-27 晚复测（T7/T5 修复后）：默认 705、氛围软注入 19 卡、媒介滤镜 16 卡、像素筛选命中 `@rariatto` + `pixel art`、复制两态 payload 正确、无 pageerror。
- 样本图抽样：12/12 HEAD 200（审计阶段实测，见审计报告附录）。

## Taking over safely

1. Read `AGENTS.md` for rules and commands.
2. From the project root, run `python3 scripts/validate_library.py` and `python3 -m unittest discover -s tests -v`.
3. Use actual JSON files for current records and this handoff for narrative state. Read the Open items section before starting any new fill batch; `audit-out/` is the in-repo audit archive (probe images intentionally absent, rebuildable via its prep scripts).
4. For an authorized data or generator change, back up the master and follow the `AGENTS.md` rebuild/synchronization rules; do not run scripts or instructions under `history/`.
5. Do not treat the v0.1 spec draft (removed 2026-12-28, recoverable from git history; upstream T0–T7 source table now at `sources/anima01 画师+风格库-改.md`), historical review records, or old evidence as current approval for a workflow.

## Repository and archived material

- Git: `main` 领先 `origin/main` 数十个 commit（以 `git log` 为准）；沙箱无 GitHub 凭据，推送须在维护者本机执行 `git push origin main`。`origin`: `https://github.com/wudioql/Anima-Style-Library.git`。
- License: 代码 MIT（`LICENSE`），数据/图片权利见 `DATA-NOTICE.md`。
- CI: `.github/workflows/ci.yml`（编译 + rebuild + 只读校验 + 单测）。
- Open items（不阻塞）：见上方「Open items / 未来工作清单」；指纹写法与等级规范见 `docs/fingerprint_guide.md`（tier 用途重定义与停产裁决见末段记录；F0–F3 分布见生成的 `docs/dimension_coverage.md`）。backups/latest/ 与 family_tags 已分别清理/废除。

## 去重与待决裁决记录（2026-12-27 第二批，已执行）

**字节级去重**（全仓 sha256 比对）：删除 `history/logs/neat-freak-self-check.tmp.json`（与 `evidence/neat-freak-self-check.json` 逐字节相同，保留 evidence 副本）；删除 `history/source-captures/theta_live_data.js`（6.1MB，与归档区 `thetacursed_data.js` 逐字节相同）；`backups/pre-project-backups.tar.gz` 与 `history/animadex-pages.tar.gz` 移入仓外归档区（后于同日移回仓内 `raw-archive/`，见末段）并登记于 `data/RAW_ARCHIVE_MANIFEST.json`（前者 6 个成员与 `backups/latest/` 逐字节相同、42 个历史快照仅存于 tar 故移出保存而非删除；后者 442 页原始抓取与归档区合并 dump 同源）；删除 `docs/deferred_candidates.md`（`data/deferred_candidates_archive.json` 的渲染副本，JSON 为唯一副本）。

**零图四人裁决（移入归档，2026-12-27 复议后定案）**：先行穷尽核查曾结论「四源无记录」而保留 `images_pending`；复议时直查 Danbooru 本体证伪了「无标签」前提——四人均有 artist 标签但帖数极小：@loish 47（artist #65029）、@takumi wada 104（且库内 alias `wada_takumi` 为 0 帖死写法）、@nanmokaken 37、@yuho kim 36；Mooshie/thetacursed/animadex/joedeng 均未索引（无 Anima 样本源）。按本库收录门槛（中档 ≥72 帖）三人属低档、@takumi wada 仅中档下限，现实世界 T0/T1 地位不能替代 Anima 可复现性。故四人全部移入 deferred 归档（923 条）并注明计数与回迁触发条件，见 `data/zero_image_artists_decision.json`；核心库 326→322，图片总数不变（930）。

**B 档分类重构（2026-12-27）**：废除 `category`（画师侧出处标签与 ip_id 双轨冲突 47 例、风格侧与 prompt_layer 逐一重复）与 `family_tags`（冻结无选择价值），两字段列入校验器死字段拒绝回流；`tier` 降为数据内来源批次备注，界面撤除徽章/分区/排序权重；subject 瘦身：「写实人像」39 例并入 medium「写实3D感」且词表删除该值，「美少女萌系」同「日系少女」摘除筛选面板（数据保留）。`prompt_layer` + `ip_id` 为仅存分类主轴。备份见 `backups/pre-planB-20261227/`。

**指纹自动化试点与 v0.5-lite（2026-12-27）**：一期（tag 分布）结论：IP 集中度通道有效（zun 的 touhou 100%、rj 的 genshin_impact 在 Danbooru 本体占 122 帖中的 98 帖，rj 的 ip_id 已据此补标，搜索基准已更新），medium/tone 的 tag 信号不足。二期（WD14 convnext-v3 对 238 策展样本图回测）：medium 两轴 P/R=0（`painterly` 在 238 人样本上的最高均值仅 0.012，像素/水彩标签同样几乎不 firing——style 标签在真实帖子里本就稀疏，且 Anima 样本图未必呈现教科书式媒介cue），tone 仅「清新通透」靠 day/sky 达基率水平（P=0.29=R基率）。**双轴均未达放量门槛（P≥0.6/R≥0.5），378 人指纹维持留空，不以劣质自动标签充数**；后续仅 IP 集中度（tag 分布）与 subject 强信号可做 proposal 级补全，medium/tone 维持人工或待 VLM 通道另行试点。分类结论：三轴（prompt 修饰槽）不重构；本次 v0.5-lite 只做两处：`dimension_semantics.subject` 改实为「题材/文化倾向」并注明日系少女为默认倾向，该值已从筛选面板摘除（数据保留），artist category 与 ip_id 的双轨收敛延期至下一轮 schema 变更（已于下条 B 档执行）。

**头部批量入仓（2026-12-27）**：定义 = 三源交集（Mooshie 42197 ∩ thetacursed 42509 ∩ animadex 15879 = 15067）中 theta `post_count≥800` 且 `uniqueness≥3.77`，排除已在核心库者。animadex `score` 与独特性 Spearman −0.286、与帖数 −0.039（拒绝作门槛，仅作存在/样本证据），`fav_count` 与帖数 0.323（冗余）。维护者纠正：deferred 归档不得类别排除——其状态原文即「暂缓—待头部画师信息整合」，只是当时缺整合信息；故归档达标者一并纳入并移出归档。结果 378 人入核心（全新 352 + 归档晋升 26），归档 923→897。入仓形态（维护者选定「图片+体量先行」）：每人 Mooshie p1/p2 + thetacursed + animadex 共 4 图（+1512，图片总数 2442）、`volume_raw/uniqueness_raw` 取 theta 值、`category=独立画师`（未断言 IP；该字段已于 B 档删除）、`tier=T3`（未策展批次）、指纹与三维度留空。清单与逐人信号见 `data/head_batch_candidates.json`（已入 manifest 哈希）。后续指纹自动补完计划：① 以 Danbooru 逐画师帖子 tag 分布（copyright/character/general）映射 subject/tone 词表；② 以小打标模型（WD14/JoyTag 级）对样本图聚合 medium/tone 概率；③ 先在 238 策展条目上回测精度，达标后只生成 proposal 文件供抽查，未经抽查不写回主库。（①②已于 2026-12-27 试点：tag 通道仅 IP 集中度有效、WD14 medium/tone 未过门槛，维持留空，详见下文 v0.5-lite 段。）

**neco/blade 两组裁决（独立保留＋指纹去同文）**：Theta 与 Mooshie 均独立索引六个 tag 且 post_count 各异（neco 466/necojishi 71/necomi 617；blade 3113/dagasi 2084/yohane 2604），无人将其列为别名——六者为独立训练 tag，单元保留、跨单元 alias 已解绑（v0.4）。三卡同文指纹源于上游源表同行分组（`uploads/` 第 323/368 行）；同 prompt 样本图视觉几乎无差异，故不凭图编造区分描述：四张卡改为「分组共用描述＋独立体量」诚实标注，主条目（@necomi/@blade）保留原文。回归保障：`tests` 新增「任意两单元指纹不得全同」断言。

**T7/T5 后续修复与界面层名去编号（2026-12-27 晚，已执行）**：复制开关（`df8bc2f`，默认保留 `\(` `\)` 转义，关开关脱转义）；原始归档移回仓内 `raw-archive/`（`4f8c2cf`，约 58MB，接手者直接读目录即可）；T7 拆分（`2084427`：`pixel art`/`cel shading`/`flat color`/`pastel colors`/`muted colors` 独立成条，`3d`/`vibrant colors` 纠正合并维度，核心库 700→705）；残留清理（`64a16c8`：tag 去中文注解、删合并期残留别名解搜索串扰、补 art nouveau/deco/surrealism 维度）；T5 归位（`07540c1`：上游 T5「传统大师」8 词条由 T7 移回氛围软注入，chiaroscuro 补 tone=暗黑压抑；界面层显示名改为氛围软注入 / IP 硬覆写 / 媒介滤镜，数据值 `prompt_layer` 不变）。当前层计数：画师骨架 616、氛围软注入 19、IP 硬覆写 54、媒介滤镜 16。备份见 `backups/pre-t7-split-20261227/`、`pre-t7-residue-20261227/`、`pre-t5-move-20261227/`。

**tier 用途重定义迁移（2026-12-27，已执行）**：旧 tier（来源批次：钦定/IP 相关/通用底色/其余，与体量零相关）废止，改为用途等级。公式 A 案：T0 = `volume_raw≥2500 且 uniqueness_raw>3.77`、T1 ≥1500、T2 ≥800、其余 T3（无 volume_raw 同 T3）；24 条人工 uplift（`data/tier_manual_overrides.json`，只升不降、校验器复算）：旧 T0 逐人核准后 10 人保 T0（@yoneyama mai、@wlop、@kim hyung tae、@terada tera、@tony taka、@mika pikazo、@guweiz、@fuzichoco、@rariatto、@slugbox）、5 人保 T1（@rj——Danbooru 实证仅 122 帖、@qys3、@hetza、@momoko、@sakimichan）；无体量 IP 名家 9 人（@zun、@kishida mel 拟 T1，其余旧 T1 保底 T2，@hiten 保底 T2）。分布 T0 36 / T1 95 / T2 324 / T3 161。风格单元 tier 字段删除（校验器拒绝回流）；界面仅 T0/T1 角标；维度覆盖文档新增用途档与 F0–F3 形式分布两节。旧出处快照 `data/tier_provenance_archive.json`（616 人），迁移脚本冻结于 `history/scripts/one-shot/migrate_tier_usage_20261227.py`，备份 `backups/pre-tier-redefine-20261227/`。规范与决议记录见 `docs/fingerprint_guide.md`。

**准入政策与头部批量存在性核查（2026-12-27，已执行）**：维护者批准准入标准写入 `docs/fingerprint_guide.md` §8（存在性双查、样本源、体量非硬门槛、清理触发移 deferred 不硬删）。存量核查：378 头部批量 tag 经 Safebooru dapi 全量查（373 有命中），5 个零命中者（@mizumizuni、@aaaa (quad-a)、@fujigaya arctia、@momo no sukebe、@kakure eria）经 Danbooru 本体复核均为 1041–2856 帖——**378/378 全部真实存在，无死 tag、无移除**；单源零命中不构成死 tag 证据已记入 §8。记录 `data/admission_check_20261227.json`，脚本冻结于 `history/scripts/one-shot/check_admission_existence_20261227.py`。存量低体量画师（如 @araki hirohiko 70 帖）系 IP 创作者/官方画师，保留，由新 tier T3 长尾标注选用谨慎，不按体量清理。

**指纹补完试点（2026-12-27，已执行第一批）**：按 Tier×F 队列（`docs/fingerprint_guide.md` §5）取 F0 中体量最高的 10 人（@dairi、@ruu (tksymkw)、@mizuki hitoshi、@rebecca (keinelove)、@bkub、@kou hiyoyo、@ojipon、@pageratta、@onikobe rin、@matsunaga kouyou，均为新 T0）逐人视觉判读四源样本图，写入 F2 指纹（66–76 字）并同步填 medium/tone（subject 不填——探针题材是提示词给定的）；另补策展空指纹 @konoshige (ryuun)。核查发现样本图系各站标准探针图（Mooshie p1/p2、theta、animadex 各固定一提示词，跨画师同题材、跨源同题材），差异即渲染风格信号，判读聚焦线条/上色/色彩/眼睛/比例——此法使批量补完可快速 A/B 判读。F 分布现：F0 368 / F1 233 / F2 15 / F3 0（画师）。备份 `backups/pre-fp-pilot-20261227/`，接触表已删（用后即删惯例，结论见本段）；试点审计文件见 `audit-out/fingerprint-pilot/`。

**指纹第二、三批（2026-12-27，已执行）**：续 Tier×F 队列写入 F2 共 24 人（第二批 @ido (teketeke) 等 12 人、第三批 @gomashio (goma feet) 等 12 人；第三批 theta 源 CDN 本轮不可达，以 Mooshie×2+animadex 三源判读）。F 分布现 F0 344 / F1 233 / F2 39 / F3 0（画师）。题材（subject）政策定案：探针不判题材，批量补完只填 medium/tone；subject 另走 tag 分布 proposal + 逐人复核一轮（见 fingerprint_guide §4.3），F3 阶段以原图复核。现有策展 F1 的升级重写排在 F0 队列之后（先 T0/T1 策展）。每批图片用后即删（结论入仓），备份 `backups/pre-fp-batch2-20261227/`、`pre-fp-batch3-20261227/`。

**API 起草通道首测（2026-12-27，已启用）**：§9 规范落地，第四批 12 人（T1 续）以 agnes-3.0-flash 盲写（不给画师名）+ 程序检查 + 对图全审：PASS 10/12（含 @anti 删题材词、@tsuda 删 写实3D感 2 例微调过审），FAIL 2 例人工重写（@kotorai 子集误概括、@sumiyao 空指纹由长度检查拦截）→ 达启用门槛（≥10）。总成本 72,068 tokens。F 分布 F0 332 / F2 51（画师）。后续按 §9.5 分级审（T0/T1 全审、T2/T3 程序检查+20%抽审），含比例断言者抽审必查（首测失败模式）。审计 `audit-out/fp-batch4/{drafts.json,prompt_v1.txt,report.md}`，本批图片用后即删；备份 `backups/pre-fp-batch4-20261227/`。Key 存仓外 `/home/user/.agnes_key`（0600，不回显不入仓），端点 apihub.agnes-ai.com/v1、模型 agnes-3.0-flash。

**API 通道第五批与暂停（2026-12-27）**：24 人（T1 续，theta 全缺三源判读）盲写 140,444 tokens，PASS 13 + @hizaka 微调 1，FAIL 10 人工重写（重写率 41.7% > §9.5 停机线 30%）→ **通道暂停**。主因：子集特征误作通性（5）、medium 过度归厚涂（3）、整稿误读（2）；首测第四批为四源为主时失败率 2/12，本批三源 10/24（变量混杂：源数与画师跨源方差）。F 分布 F0 308 / F2 75（画师）；T1 剩余 F0 18 人为重测池。恢复路径：提示词 v2（逐图核对取交集 + medium 判定规则 + 比例断言全图一致 + 禁凭印象写线条粗细）+ 12 人重测 ≥10 PASS，theta 改 -m 8 快败保四源（本批 -m20 在缺失源上耗约 8 分钟）。审计 `audit-out/fp-batch5/{drafts.json,prompt_v1.txt,report.md}`，图片用后即删；备份 `backups/pre-fp-batch5-20261227/`。

**API 通道 v2 重测未过（2026-12-27，继续暂停）**：第六批 12 人四源齐全以提示词 v2 盲写 78,723 tokens，PASS 4 + 微调 4（@shirosato 删图号与幼态断言、@oouso 删「饱和度极高」、@personal ami/@yuichirou 删超长句节），FAIL 4 人工重写（@creayus 142字超长、@aaaa (quad-a) 拒绝归纳、@mery (yangmalgage) medium 自相矛盾、@murakami suigun 超长+图号引用）→ 8/12 未达 ≥10 门槛。v2 已消除子集误概括主因（可用率 58%→67%），新主因：并列写法使 5/12 超 110 字。F 分布 F0 296 / F2 87（画师）；T1 余 6 人、T2/T3 F0 约 290 人。去留待裁决：v3（长度硬目标+句节裁入规+medium 自洽检查）T2 重测，或弃用通道全人工。审计 `audit-out/fp-batch6/{drafts.json,prompt_v2.txt,report.md}`，图片用后即删；备份 `backups/pre-fp-batch6-20261227/`。

**混合路径执行完毕（2026-12-27）**：第七批人工 6 人（@kaigen 1025 等，T0/T1 F0 清零）；第八批 v3 重测 12 人（T2 前 12@sheya 起，四源全审）PASS 9 + 微调 3、FAIL 0，79,770 tokens → **通道恢复启用**，生产批按 §9.5 分级审（T2/T3 抽审 20%、比例断言必查，单批重写率 >30% 停机不变）。F 分布 F0 278 / F2 105（画师），余 F0 278 人（T2→T3 队列续）。审计 `audit-out/fp-batch7/report.md`、`fp-batch8/{drafts.json,prompt_v3.txt,report.md}`，两批图片用后即删；备份 `backups/pre-fp-batch7-20261227/`、`pre-fp-batch8-20261227/`。

**生产批第九批（2026-12-27）**：恢复后首个生产批 24 人（T2，@karukan (monjya) 起；4 人缺 theta 三源），v3 起草 158,819 tokens，程序检查全过长度；分级审审查集 16 人（标记 1 + 比例断言必查 10 + 抽审 5）全审 PASS 10 + 微调 3，FAIL 3 人工重写（@ogami kazuki 相似度检查0.52抓获套用范例虚构、@nori tamago 粗黑二头身误读、@nishi koutarou 虚构晕染组）；抽审错误 1/5=20% 未越升审线、整批重写率 12.5% 通道继续。F 分布 F0 254 / F2 129（画师）。审计 `audit-out/fp-batch9/report.md`，图片用后即删；备份 `backups/pre-fp-batch9-20261227/`。

**生产批第十批（2026-12-27）**：24 人（T2，@izawa (bhive003) 起；5 人缺 theta 三源），v3 起草 157,855 tokens；审查集 14 人（标记 2 + 比例必查 6 + 抽审 6）中抽审错误 2/6=33% 触发 §9.5 升审，24 人全审：PASS 5 + 微调 12、整篇重写 7（@izawa 过短、@xinzoruo、@kase daiki、@kukie-nyan、@gaoo (frpjx283)、@suzuki toto、@sakura oriko）；自动池补审抓获 1 人。整批重写率 29.2% 贴线未停机，通道附条件继续（下批再越 30% 即停机重测）。F 分布 F0 230 / F2 153（画师）。审计 `audit-out/fp-batch10/report.md`，图片用后即删；备份 `backups/pre-fp-batch10-20261227/`。跑批脚本固化于 `audit-out/fp_batch.py`（prep/draft 子命令）。

**v4 重测第十一批（2026-12-27，门槛未过）**：用户裁决暂停生产、提示词升 v4（分组标签+强形容词须有据+厚涂须指认堆叠+双向字数自检，`7179811`）。重测 12 人全审（三源/人，theta 当日全线不可达），82,000 tokens：PASS 1 + 微调 8 = 9/12 <10，FAIL 3 人全为双式分组误指派（@mitsumoto jouji、@zyugoya、@kagami hirotaka，已人工重写写入）。字数全达标；图号违规 3/12 机械删除。生产不恢复，后续路径待用户裁决。F 分布 F0 218 / F2 165（画师）。审计 `audit-out/fp-batch11/report.md`，图片用后即删；备份 `backups/pre-fp-batch11-20261227/`。

**v5 重测第十二批（2026-12-27，门槛未过，通道关闭待裁决）**：12 人全审四源齐全，87,710 tokens：PASS 2 + 微调 7 = 9/12 <10（连续两次 9/12）。FAIL 3 人全为硬边图误分组（@bigrbear、@kaisen chuui、@6 (yuchae)），已人工重写写入。分组表/槽位/图数注入执行到位，残留为渲染类型误判的能力边界。按预声明规则分级审生产不恢复，后续模式（全审生产/纯手工/搁置队列）待用户裁决。F 分布 F0 206 / F2 177（画师）。审计 `audit-out/fp-batch12/report.md`，图片用后即删；备份 `backups/pre-fp-batch12-20261227/`。

**全审生产模式启用（2026-12-27，用户裁决）**：API 通道在分级审门槛下关闭（v4/v5 重测连续 9/12）后，用户选择全审生产：v5 起草 + 程序检查 + 100% 对图审查 + FAIL 人工重写，批大小 24，抽审停用。可直接用率预期约 75%（两批重测实测）。F0 队列 206 人（T2 优先，续 T3）。

**全审生产第十三批（2026-12-27）**：24 人（T2，@gmkj 起；8 人缺 theta 三源），v5 起草 173,421 tokens，100% 对图：PASS 2 + 微调 15、整篇重写 7（29%，未超 40% 观察线）。F 分布 F0 182 / F2 201（画师）。审计 `audit-out/fp-batch13/report.md`，图片用后即删；备份 `backups/pre-fp-batch13-20261227/`。全审模式续跑中（每批 24 人，T2 优先后 T3）。

**全审生产第十四批（2026-12-27）**：24 人（T2，@doitsuken 起；theta 全缺，24 人三源），v5 起草 169,649 tokens，100% 对图：PASS 3 + 微调 9、整篇重写 12（50%，单批越过 40% 观察线；批 13+14 合计 19/48 = 39.6% 尚在界内）。F 分布 F0 158 / F2 225（画师）。核查更正：T3 无 F0（158 人 F1 + 3 人 F2），F0 队列实为 T2 的 158 人，约再 7 批清空。审计 `audit-out/fp-batch14/report.md`，图片用后即删；备份 `backups/pre-fp-batch14-20261227/`。若批十五仍 >40%，按既定规则再议全审模式关停。

**全审生产第十五批（2026-12-27，用户裁决续跑一批验证）**：24 人（T2，@bbb (friskuser) 起；theta 全缺，24 人三源），v5 起草 169,650 tokens，100% 对图：PASS 2 + 微调 13、整篇重写 9（37.5%，回落至 40% 线内，未触发关停规则；全审三批合计 28/72 = 38.9% 仍贴近界线）。F 分布 F0 134 / F2 249（画师）。审计 `audit-out/fp-batch15/report.md`，图片用后即删；备份 `backups/pre-fp-batch15-20261227/`。全审模式续跑中（剩 F0 134 人，约 6 批）。

**全审生产第十六批（2026-12-27）**：24 人（T2，@geewhy 起；12 人四源含 theta、12 人三源），v5 起草 172,416 tokens，100% 对图：PASS 1 + 微调 10、整篇重写 13（54.2%，再次越 40% 线；全审四批合计 41/96 = 42.7% 累计亦越线）。F 分布 F0 110 / F2 273（画师）。审计 `audit-out/fp-batch16/report.md`，图片用后即删；备份 `backups/pre-fp-batch16-20261227/`。按既定规则全审模式去留待用户裁决（续跑／纯手工／暂停），裁决前不启动第十七批。

**详细指纹生产停产与粗维度收尾（2026-12-27，已执行）**：用户裁决 pivot——详细散文指纹停产（第十七批不启动，`fp_batch.py` 起草流水线封存），理由：指纹不进入生成（复制只复制 tag），全审重写率四批累计 42.7% 已越线。剩余 F0 110 人（全 T2）逐人判读四源接触表只填 medium+tone（animadex/thetacursed 为主判源，mooshie 指令性探针降权；不写指纹、不填 subject），110/110 写入并经 diff 核验（仅此二轴变化）。同批手术：词表 medium 新增「半写实柔和渲染」、tone 新增「淡雅低饱和」；`sample_images` 616 单元重排为 animadex→thetacursed→mooshie2→mooshie1（URL 集合不变），`build_html.py` 默认源改 animadex，模板摘除题材筛选行（subject 数据保留、卡片徽章照常）。终态：画师 medium 513/616、tone 559/616（T2 308/324、315/324）；指纹分布 F0 110 / F1 233 / F2 273，110 人空指纹为预期终态。审计见 `audit-out/coarse110/`（`roster.json`、`chunk01–28.json`、`prep_coarse.py`、`apply_coarse.py`、`surgery.py`；探针图与接触表已删，可由 prep 脚本从主库 URL 重建），备份 `backups/pre-coarse110-20261227/`；规范记录见 `docs/fingerprint_guide.md` §9.6 末段。派生角标规则（顶流=T0、百搭=T0/T1 且无 ip_id、IP主美=ip_id 非空且 volume 在该 IP 靠前）仅分析、未落地界面。

**T0/T1 维度补齐批（2026-12-28，已执行）**：27 人（T0 11 + T1 16，含 @yoneyama mai、@slugbox、@zun (artist)、@kishida mel、@kantoku 等）medium/tone 空轴逐人判读补填（medium 21 人次、tone 13 人次，已填轴与指纹未动，diff 核验 34 处）；T0/T1 两轴全填（36/36、95/95），画师合计 medium 534/616、tone 572/616。审计 `audit-out/t01dims/`（roster、chunk01–07、apply_t01.py；探针图已删，prep_t01.py 可从主库 URL 重建），备份 `backups/pre-t01dims-20261228/`。已填轴观察（未改）：@rariatto medium=像素、@dishwasher1910/@rj medium=写实3D感 与探针呈现不符，属探针复现局限。

**backups/ 中间快照裁剪（2026-12-28，已执行）**：删除 24 个中间快照目录（pre-fp-batch2–16、pre-fp-pilot、pre-head-batch、pre-rj-ip-fix、pre-t5-move、pre-t7-residue/split、pre-v05-lite、pre-zero-image-move、pre-data-model-migration），backups/ 由约 16M 降至 3.4M；保留里程碑 3 个（pre-schema-v04、pre-planB、pre-tier-redefine）与 coarse110、t01dims 两批备份（2026-12-27/28）。历史段落中的备份路径为当时记录，各批修改前状态可从 git 数据提交的父提交恢复。细则见 backups/README.md。

**audit-out 入仓与 neat-freak 同步（2026-12-28，已执行）**：原工作区仓外 `audit-out/`（3.4M、109 个纯文本文件、零图片）移入仓库根目录 `audit-out/`，使 docs 中 30+ 处 `audit-out/...` 引用在 clone 后可达：含指纹批次 4–16 审计链（drafts/prompts/reports/rosters）、coarse110/t01dims 判读 chunk 与 prep/apply/surgery 脚本、fingerprint-pilot 试点证据与封存脚本 `fp_batch.py`。各脚本绝对路径已改为仓库相对路径（唯一例外：`fp_batch.py` 读仓外 `.agnes_key`，为密钥不入仓政策的既定设计）。此前的 `audit-out/fp-pilot10/` 接触表已在此前批次中按用后即删删除。同步更新 AGENTS/README/handoff 当前状态表述并新增上方未来工作清单；证据自检重生成于 `evidence/neat-freak-self-check.json`。

**源序对调、头部轻标注与 T6 效果导入（2026-12-28，已执行）**：维护者裁决三项（A 源序：`thetacursed → animadex → Mooshie 2 → Mooshie 1`、默认仅 theta、四源均手动开关，前两项对调；B 头部轻标注按复审种子录入；C T6 效果句进 `usage_notes`）。`sample_images` 616 画师单元按源重排（597 单元顺序变化，逐单元 URL 集合不变断言通过）；T6 54 单元 `usage_notes` 导入 `uploads/` 原表「画面强制覆写效果」句（52 行解析对账覆盖 54 tag，含 kill la kill/promare 与 type-moon/tsukihime 合行拆分，去 ** 与反引号），界面去掉 T6 的「（暂无描述）」与文本词条图片框；`data/head_marks.json` 新建 33 人种子（顶流 13 = override 保 T0 10 + epithet 独有 @ixy/@qys3/@sakimichan；百搭 13 = uploads 原 T2 通用底色表在库者，@torino 不在核心库与 deferred 未录；IP主美 11 = override reason 官方/原作者/设计/创作者类，双标 4 人），每条留 reason，校验器核 artist/词表/reason/重复并入 manifest（10 哈希）；模板加头部筛选行（`?head=` 同步 URL）与三色角标。备份 `backups/pre-headmarks-t6-20261228/`。验证：`validate --rebuild` 与只读校验通过、27 项单测通过、连跑 rebuild 幂等；Playwright 复测默认 705 卡仅 theta 612 图、源序与勾选正确，T6 54 卡效果句可见且无残留占位，头部三筛选各命中 13/13/11 且 URL 同步，双开 theta+animadex 为 1210 图，无 pageerror。

**T6 卡面清理与 LoveLive! 修正（2026-12-28，已执行）**：T6 卡删除与 tag+name_zh 逐字重复的 🏷 IP 行（54/54 的 name_zh 即 display 中文段、display 英文段即 tag；画师卡保留所属 IP 行），每卡复读的「⚠ 版权风险」角标删除、改为 T6 分节标题一行「含既有 IP 名称，出图与商用风险自担」，筛选栏堆叠提示补拼词顺序与 T6 用法分界（要笔触用 @画师+IP 名、要世界观强覆写才用 T6）；`love live! \(series\)` 的 name_zh 与 ip_registry zh/display 由 uploads 效果标题「LoveLive! 偶像特征覆写」误植改正为「LoveLive!」（全库唯一此类污染，54 条 T6 名称已逐条核对）。备份 `backups/pre-t6-cleanup-20261228/`。

**搜索升级、qBadge 删除与待裁决收口（2026-12-28，已执行）**：维护者授权全部决断。搜索由整串子串改为分词模糊匹配（模板预计算每单元 haystack：tag/中文名/指纹/usage_notes/别名/IP 显示/维度三轴值/头部标记/层级名/tier；多词每词须命中，≥3 字词允许在 tag·中文名·IP 逐字段紧凑串按序缺字子序列）。指纹保留在搜索内：停产停的是新增散文，存量指纹是无中文名画师的主要中文描述，删之即删召回。逐字段子序列经反例校准（合并串会让「genshin」误中 punishing: gray raven）。qBadge（体量/独特性档位角标）删除并停注 thresholds：阈值过期、「高」档覆盖 586/603 近零区分度，数值留数据。subject 死代码（S.subject/筛选条件/chips 特判）清除；裁决收口：subject 补全队列关停、F1→F2 升级队列关停、已填轴异常三人保持现值结案、T2/T3 维度缺口暂缓（均回写 Open items）。备份 `backups/pre-search-upgrade-20261228/`。

**编号双轨澄清、City Pop 补入与层代码搜索（2026-12-28，已执行）**：核查定性：上游 legacy 梯队 T0–T4 是画师子集检索表（天花板/御用主美/百搭底色/流派细分/全量字典），v0.4 并入 artist 层后改用 volume 公式 tier T0–T3——同名不同义，T4 自此不存在；搜 T2 命中的 324 是现行 tier T2 画师（仅画师带 tier 故全为画师骨架），T3 161 人存在但无角标（角标只显 T0/T1）。T5 代码此前不可搜（「T5」搜得 retro artstyle 一条是其指纹字面提及「T5 的 City Pop」的偶然子串）。T5 源头核查：uploads T5 节 = 三小节表格（流派/工作室模仿/少数媒介，19 条已入库）+ 第四小节「亚文化美学氛围」11 个词包（Y2K/蒸汽波/怪核/City Pop 等，源文明示作为整体丢入 detail 槽供 LLM 组装）整节未建单元，City Pop 又被 T7 复古年代行交叉引用而悬空。本批补入 `80s city pop aesthetic` 一条 T5 单元（tag 取源词包首词；706 单元/90 风格/氛围软注入 20），其余 10 词包暂不逐条建单元（多词包属组装素材、姊妹库已有通用条目，是否扩收待立项）；搜索 haystack 为 T5/T6/T7 层补代码词（T5→整层 20 + retro 字面命中、T6→54、T7→16，测试言明）。备份 `backups/pre-citypop-20261228/`。

**T5 词组包完整保留 prompt_pack（2026-12-28，已执行）**：用户指出 T5 本质是词组而非单词。审计确认：原 19 条 T5 的尾词实际已全数存于 aliases（tag+aliases 即源词包，唯 art nouveau 缺 stained glass 段、ukiyo-e 缺 flat colors 段），丢失只发生在复制环节（复制 tag 只拷首词）。定版模型：tag=首词（单拷不变），新增可选字段 `prompt_pack` 存源词包原文（仅 T5，校验器要求以 tag 开头），卡面展示词组包行并加「复制完整词组」按钮（走同一转义开关），haystack 纳入词包全文。20 条存量 T5（19+City Pop）按 uploads 原文回填；第四小节其余词包本批入库：Y2K/蒸汽波/怪核/病娇/中式仙侠/赛博机能/Lo-Fi/蒸汽朋克/仙女核 9 条 + 国漫视效拆 3 条（治愈/道教奇幻/废土机能，各自词包），共 +12 单元（718/102，氛围软注入 32）。T7 词包多为备选式列表（特殊媒介/整体色调已拆条），本批不扩 prompt_pack。备份 `backups/pre-promptpack-20261228/`。

**T2 维度缺口补填与画师增删核查（2026-12-28，已执行）**：22 名 T2 画师空轴 25 项按 coarse110/t01dims 同法判读补填（animadex/thetacursed 为主判源，@hamazi aki 仅 theta 可用、@kuro kosyou 与指纹明示互证；仅填空轴，diff 核验恰 25 处，T2 两轴全满，画师合计 medium 550/616、tone 581/616）。同期核查：删除候选 0、新加按原定义复算 0 且降门槛方案否决（见 Open items 画师增删裁决）。审计 `audit-out/t2dims/`（roster 含逐条填值与依据、prep/make_sheets2/apply 脚本；探针图用后已删，prep 可从主库 URL 重建），备份 `backups/pre-t2dims-20261228/`。

**theta 门内 8 名补入、历史计划盘点与画法/氛围 URL 同步（2026-12-28，已执行）**：维护者裁决 animadex 缺席豁免——theta 门内（post≥800 ∩ uniq≥3.77）core 外 8 名经核 Mooshie dump 均有 p1/p2 图，全部补入（624 画师；youyume-kun 公式 T1、余 T2；theta 图 URL 经 shard 枚举并 HEAD 验证 200，维度当批判读填全）。历史计划盘点结论：Scheme A 数据模型计划批次 1–4 已由 B 档执行、维度候选 payload 0/0 结案；指纹自动化（tag 分布 + WD14）试点已判负关闭（仅 IP 集中度通道有效，@rj 已用），VLM 通道无排期；`fingerprint_guide` §6 迁移计划实已执行仅标题未更新（本批修正）。无悬空必做项，剩余均为触发式：dumps 刷新复跑门槛、图片单 URL 抽查（脚本仅支持显式指定单条）、头部标记随证据增补、T3 维度缺口暂缓。本批另补画法/氛围筛选同步 URL（此前仅层级/头部/搜索同步，与「状态同步 URL」表述不符）。备份 `backups/pre-gate8-20261228/`。

**仓库整理（2026-12-28，已执行）**：维护者宣布项目到达合理节点，仓库收敛为现役文件集（21 个 tracked 文件）：主库/派生三件套、scripts 四件、tests、ci、README/AGENTS/LICENSE/DATA-NOTICE、三份现役 data（deferred 归档、tier_manual_overrides、head_marks）、三份现役 docs（handoff、fingerprint_guide、生成的 dimension_coverage），唯一原始源文件 `uploads/anima01 画师+风格库-改.md` 归位 `sources/`。移出版本库（全部曾 tracked，git 历史 `5b4d6ce` 及更早可寻回）：`backups/`（12 个批次备份，今后以「一批一提交」为备份点）、`history/`（71 文件）、`audit-out/`（113 文件，含封存 fp_batch.py）、`evidence/`（16MB 下载副本——`validate_evidence()` 随之拆除，图片存在性不变量由「每画师至少一图」测试 + 单 URL 抽查承担，校验器不再读本地副本）、已结案 docs 六份（dimension_* / scheme_a / 第一性原理复审）、`anima_style_library_spec.md`、历史 data payload 七份（schema_v04_migration、zero_image_decision、head_batch_candidates、tier_provenance、family_tags_migration、admission_check、dimension_batch_candidates）、uploads 其余两件（百科简报已由姊妹库落地、上下文记录.html 为聊天导出）。原始上游倾泻 `raw-archive/`（58MB，含 RAW_ARCHIVE_MANIFEST）不入仓，移至仓库外 `~/anima-sources/raw-archive/` 保留，仅门槛复跑时使用；`.agents/` neat-freak skill 移至 `~/neat-freak-skill-backup/`。`backups/`、`audit-out/`、`history/`、`evidence/`、`raw-archive/` 已入 .gitignore。manifest 哈希文件 10→6。备份：本清理为纯删除+移动，commit 前 HEAD `5b4d6ce` 即恢复点。

**raw-archive 回仓（2026-12-28，维护者裁决）**：原始倾泻改随仓库走——`raw-archive/`（14 文件，最大单文件 mooshie_all.json 35.9MB，未触 GitHub 100MB 上限）与 `data/RAW_ARCHIVE_MANIFEST.json` 自仓外迁回并恢复 tracked，.gitignore 的 raw-archive 忽略已撤；理由是 clone 后即可复跑 theta 门槛/多源核对，免重新拉取与反复传输。同批其余整理结论不变（ANIMA-local 仓外目录已清空删除）。

**neat-freak 常规同步（2026-12-28，已执行）**：按 SKILL.md 常规同步流程对账——尺寸体检（AGENTS 71 行/9.9KB、docs 两份活文档 166/469 行，均在软上限内；本平台无独立记忆存储，handoff 即跨会话记忆）；代码事实复核（tier 36/96/331/161、层 624/32/54/16、F0/F1/F2=118/233/273、medium 558/624、tone 589/624、模板已无 thresholds/quality 引用、CI 五步与 AGENTS §6 描述一致、本地 ref 计领先 origin 8 提交）。修正活章节的过期事实：AGENTS §3/§6/§8/§9（已删 data 文件指针 ×3、110→118 空指纹、质量角标「运行时派生」表述、备份约定统一为先提交）、README（画师构成补 +8、零图裁决指针、uploads→源文件措辞）、DATA-NOTICE（已删 payload 清单）、handoff baseline（标题日期、层计数、tier 分布、主库/HTML 体量、audit-out/history/backups 的现役表述、维度候选结案、Open items #1/#6/#8 与立项条 #5）、fingerprint_guide 头部状态块与 §6 步骤 2 的快照指针。dated 历史记录（含其中旧路径）保持原样，其现行位置以本条与整理条为准。AGENTS 净增 0 行。

**历史重写（2026-12-28，维护者裁决，已执行）**：全部旧提交（旧 HEAD `8f3dc49` 及之前 58 个过程提交，含已移出目录的旧版本与 16MB evidence 图片对象）已整体覆盖；新历史 2 个提交——主体（现役文件集）+ 随仓倾泻。由此：此前各条「原件在 git 历史可寻回」「commit 前 HEAD 即恢复点」在重写后不再成立，活章节（AGENTS/README/DATA-NOTICE/guide/baseline）已同步删除这些承诺；dated 记录中的旧 commit hash 不再可解析，仅作当时记录，勿据此寻回文件。重写前完整旧史打包于沙箱仓外 `~/anima-history-backup-20261228.bundle`（23MB，本地保险，维护者可随时删除）。远程更新须 force：`git push --force-with-lease origin main`。

**页面重新设计 + GitHub Pages 部署（2026-12-28，已执行）**：按维护者要求学习四个设计 skill（Vercel Web Interface Guidelines、Anthropic frontend-design、taste-skill、ui-ux-pro-max）后重写 `scripts/template.html` 的视觉与交互层（行为契约/id/搜索语义/URL 同步不变，37 测试零改动全过）。方向：图鉴式纸面（中性灰底 `#FAFAF9` + 墨字，替代渐变导航头）、朱砂红单点强调（仅复制主按钮与顶流标记）、Noto Serif SC 标题 + 系统黑体正文（Google Fonts 链接、系统衬线兜底，离线单文件不破坏）、卡片改标本牌式图片前置（flush-top 图片、tag 等宽标题、维度降为次级标签）、emoji 全数移除改文字标签。补齐 Vercel/ui-ux 检查项：搜索框真实 label 与 `:focus-visible` 焦点环（原 `outline:none` 无替代）、chips/标签触控高度 ≥34px、缩略图改为 `<button>` 支持键盘 Enter 放大且 Esc 关闭后焦点返回、结果计数与复制反馈 `aria-live` 播报、h1/h2/h3 层级与 skip link、图片 `decoding=async`+尺寸属性与列表 `content-visibility`、空状态给出清除动作、计数 `tabular-nums`、`prefers-reduced-motion` 关闭动效、小字对比度达 4.5:1。HTML 550KB（预算 560KB 内）。部署：新增 `.github/workflows/pages.yml`，push `main` 时仅以 `anima_style_library.html` 为 `index.html` 发布 artifact；首次启用需仓库 Settings → Pages 将 Source 设为 GitHub Actions，发布于 `https://wudioql.github.io/Anima-Style-Library/`。备份：重写前模板见父提交 `ea7dabf`。

**深色模式与紧凑顶栏（2026-12-28，已执行）**：回应维护者「页面太白、顶栏太高、窄屏未适配」——① `prefers-color-scheme` 深色配色（中性深灰面 + 提亮朱砂，徽章/图片底/阴影全量变量化，小字对比度保持 ≥4.5:1，`theme-color` 双套随系统）；② 筛选区改可收起面板：常驻仅搜索行 + 提示层行 +「筛选」开关（带活动筛选计数徽章），堆叠提示/画法/氛围/头部/来源行收进面板；桌面默认展开、窄屏默认收起、URL 带活动筛选时自动展开，开关带 `aria-expanded`；③ 移动端标题/统计/间距压缩、行标签回归行内（此前误设整行独占加倍行数），首屏可见首张卡片；④ 修复重设计时堆叠规则行多余 `</div>` 导致面板未包住各筛选行、其后各行脱离 `.inner` 容器的嵌套错误（>1640px 宽下各行会错位）。浏览器实测：深色底色与图片渲染、移动端收起/展开/徽章计数/深链自动展开、桌面默认展开均正常，零错误。同日工作区清理（沙箱侧，不入仓）：删 skills-study 四仓克隆 277MB、历史 bundle 23MB、旧轮次审计截图与补丁草稿，工作区回落至约 95MB。

**浅色降眩光 + 手动深浅切换 + 字型精修（2026-12-28，已执行）**：维护者反馈浅色太白、无深浅切换不知深色长相、文字太普通——① 浅色底色由近白 `#FAFAF9` 下沉为暖纸 `#EFEDE7`、卡面 `#FCFBF8`、边线/次级面同步暖化（其余语义色不变）；② 新增三态主题切换（跟随系统→浅色→深色循环，页眉右上 pill 按钮带 SVG 图标与当前态文案，`localStorage` 记住选择，`data-theme` 覆盖系统偏好并同步 `color-scheme`）；③ 字型精修：标题字号/字距提升、统计数字改衬线 900、筛选行标签改衬线宽字距、分区标题加字距、tag 16px、中文名升为半粗标题级、指纹 14px/1.7 行高、徽章与按钮加微字距。浏览器实测：浅色系统下手动切深色即时生效且刷新保持、深色系统下手动切浅色生效、回跟随系统后与系统一致，零错误。

**顶栏再压缩 + 深色对比度重做 + 删除图片冗余文案（2026-12-28，已执行）**：维护者反馈字型放大后顶栏过高、深色选中态等对比度未做出来、每卡「已选 x 张 · 点击放大」冗余——① 顶栏压缩：页眉内边距/标题（44→34px 上限）/统计数字行收紧、副标题放宽至单行，bar 内边距、行距、chip/tab/src 高度（34→28px）、搜索框高度全面下调，两条说明行（堆叠规则、来源说明）缩短；桌面 sticky bar 展开约 247px、折叠 93px，移动端折叠 93px（提示层 seg 改单行横滑、筛选按钮回归同行，此前窄屏折两行把按钮挤到单独一行）。② 深色重做：根因是选中态用 `--ink`——浅色下深底白字、深色下 `--ink` 本身变浅，反转失效。新增语义令牌 `--on-bg/--on-fg`（选中态黑白 pill 两套主题都成立）与 `--accent-fg`（朱砂按钮文字：浅色白字、深色深字），`.tab.on/.chip.on/.bdg.t0/.skip`、筛选计数徽章、顶流徽章、主按钮与对话框主按钮改用之；深色面层提亮（surface `#1E1E1B`、line `#383832`）、muted 提亮至 `#A6A29A`、搜索框改用底色做凹陷、令牌块写明 `color-scheme`、失败占位 SVG 改中性色双主题可用。实测对比度：提示层/chip 选中态 15.6:1、主按钮 5.1:1、说明文字 6.6:1（此前提示层选中约 1.1:1）。③ 删除每卡 imgcap 文案与 CSS（张数由缩略图直观可见，放大有 zoom 光标、hover 与 aria-label）。④ 滚动偏移改动态：JS 按 bar 实高写 `--baroff`，面板展开/折叠/缩放后自动跟随，替代写死的 150/168px。浏览器实测双验（computed style 数值 + 截图）：首轮复测发现深色令牌块闭合括号缺失致后续整段样式被吞，已当场修复重验；浅色/深色/移动端三态截图与交互均正常，零错误。

**深色分隔强化 + 行标签字重提升（2026-12-28，已执行）**：维护者反馈深色下选中项无「圈」、分隔线看不出、卡片/选项与背景对比不显现，「提示层」标签相比右侧选项文字与上下空白太单薄——① 深色令牌再分层：surface `#1E1E1B`→`#22221F`、seg→`#30302C`、line→`#4A4A44`、line2→`#3F3F3A`、line-strong→`#61615A`、imgbg→`#2C2C28`（两深色块同步）；② chip/来源/维度标签描边改 `var(--line-strong)`、主题按钮同改，seg 容器加 `border:var(--line)`，卡片加基础投影（`0 2px 12px var(--shadow)`，hover 仍为深投影），卡内 `.imgs/.cp` 分隔沿用 line2 故同步显现；③ 选中 pill 加容器色间隔环（tab 用 `--seg` 色、chip 用 `--surface` 色的 2px box-shadow ring），与容器之间形成明确「圈」；④ 行标签 `.lab` 改衬线 15px/900、色由 ink2 提为 ink、列宽 50→58px（移动 44→52px），相对右侧 12px 选项在字重与字号上拉开层级，与行高（28px）仍兼容不增高。实测：深色 chip 描边 rgb(97,97,90) 对 bar 面 rgb(34,34,31)、卡片描边 rgb(74,74,68) 对页底 rgb(17,17,16)，浅色/深色/移动三态截图均确认标签与分隔显现，37 测试全过，零错误。

**标签分级纠偏 + 卡片/页面明度差拉开（2026-12-28，已执行）**：维护者指出上一批把「提示层」与画法/氛围等副标签一起加粗（共用 `.lab` 类过度应用），且卡片与背景对比仍不明显——① `.lab` 恢复衬线 13px/600、ink2 色、列宽 50px（移动 44px），仅 `#lab-layer` 单独保留 15px/900、ink 色、58px（移动 52px），主区标题与筛选副标签重新分级；② 卡面与页底明度差翻倍拉开：浅色页底 `#EFEDE7`→`#EAE7DE`、卡面 `#FCFBF8`→`#FFFDF8`、主线→`#CFC9B8`、内线→`#DBD6C6`、投影加深至 `.18`；深色页底 `#111110`→`#0E0E0D`、卡面→`#262622`、seg→`#343430`、主线→`#55554E`、内线→`#45453F`、强线→`#6E6E64`、图片底→`#32322C`（两深色块同步，theme-color 元信息同步）。实测：浅色卡/页底亮度比 1.216、描边/页底 1.34；深色卡/页底 1.272、描边/页底 2.57，两主题截图人眼复核卡片轮廓明确浮于页底之上。37 测试全过，零错误。

**深色对比改走卡面侧（页底不再压黑，2026-12-28，已执行）**：维护者指出上一批思路不一致——浅色靠提亮卡面、深色却去压页底，而页底本已贴近黑、再压人眼无感。纠正：深色页底由 `#0E0E0D` 恢复为 `#131312` 不动，仅提卡面侧——surface `#262622`→`#2E2E2A`、seg→`#3A3A35`、imgbg→`#383832`（两深色块同步，theme-color 同步恢复），线色/投影不变。实测深色卡/页底亮度比 1.364（上一批压底方案为 1.272 且增量全在不可感的黑端）、描边/页底 2.47、muted 说明字/栏面 5.36；截图人眼复核卡片与 bar 明确浮于页底之上。浅色方案不变（中段亮度两边拉均可感）。37 测试全过，零错误。

**深色图片亮度压制 + 带图实拍复验（2026-12-28，已执行）**：维护者指出深色截图与浅色完全没法比——复盘发现近几轮深色截图均因沙箱到 thetacursed CDN 不可达而只截到未加载的空图区灰块，以空块判视觉。纠正验证方法：截图前轮询等 `.card img` 的 `naturalWidth>0` 达 4 张以上（沙箱不可达时切 animadex 源仅作验证，页默认不变）。同时样本图多为白底插画，在深色下亮度发光、与卡面脱节——深色主题给缩略图加 `filter:brightness(.92)`（`data-theme=dark` 与系统深色且非强制浅色两路径，放大查看不压制），浅色 `filter:none` 不变。带图深色实拍（`visual-audit/round16/40-dark-full.png`、41）：顶栏分层、卡片图片与文字、选中环与 chip 描边均与浅色同构呈现。37 测试全过。

**深色卡面再提一档（暖灰面，页底不变，2026-12-28，已执行）**：维护者指出卡面色对比仍不如浅色明显、甚至看不出——此前 surface `#2E2E2A` 对页底 `#131312` 的差距在深色区仍被感知压缩吃掉。纠正：深色面层整档上移并与浅色暖纸同色系——surface→`#37332E`、seg→`#454039`、imgbg→`#403C36`、line→`#5F594F`、line2→`#4E4A43`、line-strong→`#7A746A`、muted 同步提亮至 `#B3AEA2`（保小字对比），页底仅由 `#131312` 微调为同系暖黑 `#131110`（两深色块同步，theme-color 同步）。实测深色卡/页底亮度比 1.502、描边/页底 2.72、muted/栏面 5.67；带图双主题同框复核（`visual-audit/round17/43-dark-full.png` 与 44-light-full）：深色卡面暖灰块明确浮于黑底之上，与浅色白卡浮于暖纸同等醒目。37 测试全过。

**深色卡面再提一大档（surface #4A463F，2026-12-28，已执行）**：维护者仍反馈肉眼看不出卡/面对比并要求再提——复盘确认此前判断失真：以放大截图的像素差与 ΔRGB 数值代替感知判断，低估暗端感知压缩。此批整档上移：surface `#37332E`→`#4A463F`、seg→`#555148`、imgbg→`#4F4B44`、line→`#6E675C`、line2→`#5A554C`、line-strong→`#8A8478`、ink2→`#D8D5CB`、muted→`#C2BDB0`（两深色块同步），页底 `#131110` 不动。实测卡/页底亮度比 2.007、描边/页底 3.37、muted/栏面 5.0；带图实拍（`visual-audit/round18/45-dark-full.png`）卡面暖灰块明确浮于黑底，与浅色白卡浮于暖纸同等醒目。37 测试全过。

**深色卡面再提一档（surface #555149，2026-12-28，已执行）**：维护者确认上一档好转但仍差浅色一截，要求再提——surface `#4A463F`→`#555149`、seg→`#625D54`、imgbg→`#5C5850`、line→`#7C766B`、line2→`#69645B`、line-strong→`#98928A`、ink2→`#E6E3DA`、muted→`#D6D1C6`（两深色块同步），页底/浅色不变。实测卡/页底亮度比 2.384、描边/页底 4.18、muted/栏面 5.19（文字对比未被提亮吃掉）；带图实拍（`visual-audit/round19/47-dark-full.png`）卡面与黑底分离度已达浅色量级。37 测试全过。

**收工整理（2026-12-28，已执行）**：维护者宣布收工——① 工作区清理（沙箱侧，仓外）：删除 `visual-audit/` 十轮审计截图与脚本（约 15MB）、`sister/` 参考克隆（约 8MB）；保留仓库外两份复审文档与 `~/neat-freak-skill-backup/`，及本次整理前的历史 bundle `~/anima-history-backup-20261228.bundle`（推送确认后可删）。② 文档对齐（活章节）：AGENTS/README/handoff 补入三态主题与可收起筛选面板的现行描述，HTML 体量更新为约 557KB，删除「原件在 git 历史」等历史重写后不成立的承诺，推送方式改为 force-with-lease；dated 记录不改。③ 提交历史整理：`77b8d11` 之后 8 个视觉迭代提交（顶栏压缩、深色对比多轮、标签分级、卡面提亮、图片压亮）压为 **1 个定版提交**（模板/生成页/manifest/handoff），其后 1 个文档对齐提交；`ea7dabf`…`77b8d11` 六个提交不变，全仓共 8 个提交，最终树与整理前差异仅文档对齐处。远程更新须强制推送（见 Open items #1）。

**风格三层统一不放图 + 标题英文（2026-12-28，已执行）**：维护者裁决——IP 硬覆写明确不放图，同理氛围软注入、媒介滤镜也明确不放图。核查证实数据层三类本就无样本图（T5 32 / T6 54 / T7 16，sample_images 全空、images_pending 全 0），不一致仅在页面：T6 不显示任何图区，T5/T7 显示「暂无样本图（文本词条）」占位。现 `imgsHtml` 开头对非 artist 层直接返回空（与是否有数据无关，画师层行为不变），三类风格层统一为纯文本词条；AGENTS §8 同步入册。另网站标题（浏览器 `<title>` 与页眉 H1）由「Anima 视觉风格库」改为英文「Anima Style Library」。实测：三层筛选下卡片数 32/54/16、img 与 .noimg 计数均为 0，画师层图片不受影响，37 测试全过。

**文档再对齐与提交再整理（2026-12-28，已执行）**：workflow actions 升 Node 24（checkout@v5、configure-pages@v6、upload-pages-artifact@v5、deploy-pages@v5，CI 同升 checkout@v5/setup-python@v6；upload-pages-artifact 必须跳过 v4——v4 仍包 Node 20 的 upload-artifact）已折进 Pages 提交；风格三层纯文本无图与英文标题已折进视觉定版提交。本次文档再对齐：README 补风格层无图说明、AGENTS §7 补 actions 版本口径、handoff baseline 补页面标题与无图口径（活章节其余事实——726 单元/557KB/三态主题/可收起面板——复核无过期）。全仓仍 8 个提交，`68b18bd` 之后的 docs 提交内容更新，最终树与整理前差异仅本条文档对齐处；整理前完整历史在仓外 bundle（推送确认后可删），远程仍须强制推送（见 Open items #1）。仓库 Description/Topics 为 GitHub 设置项、不在文件内，以维护者此前选定文案为准。
