# Anima Style Library

> 静态 JSON / HTML 视觉参考库；代码 MIT（见 `LICENSE`），数据与图片权利见 `DATA-NOTICE.md`。

## 简介
维护精确标签、风格梯队和来源证据，并提供可筛选的浏览页。仓库原始目标是**静态 JSON + 单文件 HTML，供人浏览、比较并手动选择标签**。主库 schema v0.4（726 单元：624 画师 + 102 风格；画师含 238 策展条目 + 378 头部批量图片条目 + 8 名 theta-gate 补入）。

## 功能特性
- 单文件 HTML 浏览，默认全量显示，按提示层（画师骨架 / 氛围软注入 / IP硬覆写 / 媒介滤镜）分组；支持提示层与画法/氛围筛选（题材轴已摘除筛选面板，数据保留并显示于卡片且可搜索（补全队列已关停）），筛选状态同步到 URL（可分享/深链），按 `/` 快速聚焦搜索；支持浅/深双主题（默认跟随系统，可手动切换并记住偏好），窄屏下筛选面板默认收起、可手动展开；画师卡面 T0/T1 角标为用途等级（体量公式 + 人工校正，见 `docs/fingerprint_guide.md`）。
- 模糊搜索：归一化（下划线/空格、`@`、括号与转义等价）后分词匹配，字段含 tag/中文名/维度词/IP/头部标记与风格指纹，多词顺序不限、≥3 字可缺字（如 `yoneyama_mai`、`@zun (artist)`、维度名、「明日舟」均可命中）。
- 四个图片来源可分别勾选：thetacursed → animadex → Mooshie 2 → Mooshie 1，默认仅 thetacursed（mooshie 探针带指令性内容，降权但可选）；无该来源样本时显示提示不自动回退；图片加载失败自动占位。2026-12-28 起新增头部轻标注筛选（顶流/百搭/IP主美，`data/head_marks.json`，每条留 reason），与 tier 正交；T6 单元以 `usage_notes` 呈现源文件原「强制覆写效果」句。三类风格层（氛围软注入/IP硬覆写/媒介滤镜）均为纯文本词条、无样本图，页面不显示图片区。
- 语义校验：`validate_library.py` 检查词表、交叉引用、提示层一致性与派生同步；`tests/` 含变异用例与搜索基准，CI 自动运行。
- 精确标签、指纹与来源证据；一键复制 tag（默认保留 `\(` `\)` 转义以适配本地生图语法，可在筛选栏关闭开关脱转义），复制失败时可手动选取降级。
- 897 条历史候选池完整归档（893 原候选剩余 + 4 位低体量零图画师；四人裁决结论见 `docs/handoff.md`），不进入核心浏览。原 919 候选中的 26 人已于 2026-12-27 按头部定义达标晋升核心库（归档状态原文即「暂缓—待头部画师信息整合」，非永久排除）。

## 演示
打开项目根目录的 `anima_style_library.html`，或访问 GitHub Pages：`https://wudioql.github.io/Anima-Style-Library/`（由 `.github/workflows/pages.yml` 部署根目录单文件页；首次需在仓库 Settings → Pages 将 Source 设为 GitHub Actions）。

## 快速开始
在仓库父目录执行：

```bash
cd Anima-Style-Library
python3 scripts/validate_library.py
python3 -m unittest discover -s tests -v
```

重建命令及安全边界见 `AGENTS.md` 第 4 节。

## 使用文档
- [AI 规则与命令](AGENTS.md)
- [当前状态与交接](docs/handoff.md)
- 897 条候选池归档：`data/deferred_candidates_archive.json`（纯数据清单，原 MD 渲染副本已去重删除）
- [维度覆盖率（生成文件）](docs/dimension_coverage.md)
- [指纹写法与等级规范](docs/fingerprint_guide.md)

## 配置
不需要环境变量；现役脚本使用项目相对路径。

## 开发 / 贡献指南
修改主库前先提交当前状态（一批一提交即备份点），并遵循 `AGENTS.md` 的同步与校验规则。当前范围、已撤回流程和历史材料的边界见 `docs/handoff.md`。

## 许可证
代码与原创文档为 MIT（`LICENSE`）；主库中的第三方标签与样本图片（Mooshie/thetacursed/animadex）权利归原站及原作者，详见 `DATA-NOTICE.md`。

## 致谢 / 相关项目
thetacursed、Animadex、Mooshie、Joedeng；姊妹仓 [Style-Encyclopedia](https://github.com/wudioql/Style-Encyclopedia)（通用画风短语库，与本库的精确标签定位互补）。

## 其他
2026-12-28 仓库整理后只保留现役文件：主库与派生文件、脚本、测试、三份现役 `data/`、三份现役 `docs/` 与唯一原始源文件 `sources/anima01 画师+风格库-改.md`。过程/追溯目录（`history/`、`backups/`、`evidence/`、`audit-out/`）已移出版本库（历史已于 2026-12-28 重写覆盖），结论见 `docs/handoff.md`；原始上游倾泻（约 58MB）随仓保留于 `raw-archive/`（clone 后即可按 dumps 复跑门槛，免重新拉取），清单见 `data/RAW_ARCHIVE_MANIFEST.json`。
