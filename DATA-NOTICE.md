# 数据与图片权利声明

本仓的**代码与原创文档**适用根目录 `LICENSE`（MIT）。数据部分权利如下：

- `artists.json` 中自撰的风格指纹、使用笔记、梯队与分类判断为本仓原创整理，
  随代码以 MIT 授权使用（见 LICENSE 的范围说明）。
- 标签写法（`tag`、`aliases`）源自公开标签体系（Danbooru/Gelbooru 习惯与
  Anima 模型训练标签），为事实性字符串引用。
- `sample_images` 为外部 URL（`cdn.mooshieblob.com`、`assets.thetacursed.com`、
  `blobs.animadex.net`），图片本身归原站及原作者所有，本仓不分发图片文件，
  仅作引用链接；页面加载失败时显示占位。
- `data/deferred_candidates_archive.json` 为本仓审计记录，随代码授权
  （其余历史迁移 payload 已移出版本库，见 docs/handoff.md）。
- 原始上游倾泻（mooshie/animadex/thetacursed 全量 dump 及历史捕获）存于本仓 `raw-archive/` 目录，
  唯一清单与校验和见 `raw-archive/MANIFEST.json`；其权利归属不变，且不构成当前主库或实际训练计数的证据。

如权利方要求移除某条目，请通过 GitHub Issue 说明条目 tag，本仓将从主库
与派生文件中删除并重建。
