# Kaggle 榜单结果

查询日期：2026-12-04（Asia/Shanghai）。比赛：[Google — The Gemma 4 Developer Agent Competition](https://www.kaggle.com/competitions/gemma-4-developer-agent)。

## 团队榜单快照

团队 **ZY.K**，Team ID `17267689`，账户 `kuangzhengyi`。

| 榜单 | 团队成绩 | 排名 / 榜单条目数 | 核对方式 |
|---|---:|---:|---|
| 私榜 | 0.17 | 717 / 7,238 | 官方分页 API 默认返回已开放私榜；名次按返回顺序记录 |
| 公榜 | 0.18 | 1,954 / 7,238 | 强制公榜 API 与官方 CSV 的 Rank 字段一致 |

私榜与公榜分别完整读取 7,238 条团队记录，不按分数相同的团队合并名次。榜单入口：[Kaggle Leaderboard](https://www.kaggle.com/competitions/gemma-4-developer-agent/leaderboard)。这是查询日快照；未从接口确认最终选定的 submission ID，不将团队成绩反推到某次提交。

## 账户逐次提交

分数来自账户的[提交记录](https://www.kaggle.com/competitions/gemma-4-developer-agent/submissions)，提交日期按 UTC。`—` 表示没有分数，不代表零分。

| 提交 ID | 提交日期（UTC） | 已核实来源 | 公榜 | 私榜 | 结果 |
|---|---|---|---:|---:|---|
| `58814371` | 2026-11-24 | v8 原 ZIP 重跑，与 `58654221` 二进制相同 | 0.12 | 0.13 | 完成，无错误 |
| `58654221` | 2026-11-21 | v8 运行时间修复 | 0.15 | 0.08 | 完成，无错误 |
| `58505759` | 2026-11-18 | v6，40 次工具调用预算 | — | — | 正式评测超时 |
| `58459785` | 2026-11-17 | Notebook Budget-Aware Coding Agent v2 / Version 1；未绑定本地版本 | 0.17 | 0.13 | 完成 |
| `58414795` | 2026-11-16 | 恢复原 ZIP，四个文件与公开 Three Tweaks 源一致 | 0.18 | 0.17 | 完成，无错误 |
| `58221616` | 2026-11-11 | v4 | 0.15 | 0.12 | 完成，无错误 |
| `58093628` | 2026-11-07 | 无提交描述，未核实本地版本 | 0.17 | 0.17 | 完成 |
| `58056256` | 2026-11-06 | 无提交描述，未核实本地版本 | 0.15 | 0.13 | 完成 |
| `58007268` | 2026-11-05 | 无提交描述，未核实本地版本 | 0.17 | 0.17 | 完成 |
| `57983785` | 2026-11-04 | E2B LoRA Fine-Tuning & SWE-Agent Baseline / Version 1 | 0.06 | 0.05 | 完成 |

Kaggle 对 `58505759` 返回 `COMPLETE`，但详细错误为 notebook 超出允许运行时间，且公榜、私榜均为空。因此不能只凭 `COMPLETE` 将其记为成功评测。

## 版本归属与结论

- `58414795` 的 ZIP SHA-256 为 `b6caa165af5c684dbcc8a04af09c3b3c2519e7d00833874dff9b5781cf7ed951`。成员内容对应 [Three Tweaks](https://www.kaggle.com/code/bliverrigpdoge/lb-0-22-3-tweaks-40-tool-calls-no-training)，不归为本地 v1–v10；公开标题中的 0.22 不是本账户成绩。
- 两次 v8 提交的 ZIP SHA-256 均为 `30d85dad83566d5f707cc5b10e904d575fd859cadfdbbd6ccf45e4a3715ec577`。私榜 0.08 与 0.13 的差异来自同一包的两次评测，不能归因于代码改动。
- 用户此前报告本地 v1/v2 公榜均为 0.17；早期无描述提交缺少包哈希对应关系，不把它们的私榜分数任意分配给 v1/v2。
- v9、v10 没有正式提交记录，也没有公榜或私榜分数。已完成的开发集同题对照分别为 v8/v9 均 2/4、v8/v10 均 3/4；两块面板不同，不能直接横向比较候选版本。

主分支保留 v1–v6 源码；v7–v10 的实验代码与详细报告位于[草稿 PR #1](https://github.com/Kaka20040226/gemma-4-developer-agent/pull/1)。本次榜单更新不改变 agent 源码。

## 查询与保存

```bash
python -m kaggle competitions submissions gemma-4-developer-agent --format json
python -m kaggle competitions leaderboard gemma-4-developer-agent --download -p logs/leaderboard-20261204 -q
```

本次下载文件名含 `publicleaderboard`，其中的 1,954 是公榜名次。私榜使用 SDK 的 `ApiGetLeaderboardRequest`，`override_public=False`，翻页直至 `next_page_token` 为空；另以 `override_public=True` 完整读取公榜并核对 CSV。详细提交通过 `KaggleApi.get_submission(ref)` 核对 `error_description`、`public_score` 和 `private_score`。

完整榜单、原始接口回执、提交 ZIP 和评测产物仅保存在本地忽略目录；GitHub 仅记录本账户成绩摘要。仓库保持私有。
