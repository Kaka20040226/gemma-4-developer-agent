# Gemma 4 Developer Agent

[![Checks](https://github.com/Kaka20040226/gemma-4-developer-agent/actions/workflows/checks.yml/badge.svg)](https://github.com/Kaka20040226/gemma-4-developer-agent/actions/workflows/checks.yml)
![Python](https://img.shields.io/badge/Python-3.11%2B-blue)

面向 [Google — The Gemma 4 Developer Agent Competition](https://www.kaggle.com/competitions/gemma-4-developer-agent) 的个人实验仓库。保存版本化的编码 agent、可复现提交包构建工具，以及在 Kaggle 上运行的同题对照评测。

**2026-12-04 榜单快照：ZY.K 私榜 0.17，排名 717 / 7,238；公榜 0.18，排名 1,954 / 7,238。** 私榜名次按 Kaggle 分页榜单顺序记录，公榜名次另经官方 CSV 核对。逐次提交成绩、版本归属及查询方法见 [榜单结果](docs/leaderboard_results.md)。

公榜最高的 `58414795` 实得公榜 0.18、私榜 0.17；恢复的原始 ZIP 四个文件与公开 Three Tweaks 源完全一致，它不是某个本地 v1–v10。原包及回执保存在本地忽略目录 `submissions/recovered_58414795/`。标题中的 0.22 不当作该提交的实得分。

v8 的两次提交 `58654221`、`58814371` **ZIP 二进制完全相同**，公榜分别为 0.15、0.12，私榜分别为 0.08、0.13。同包分数有差异，因此不会用一次榜单分数或一个小面板宣称改动必然提分。

v6 正式评测超时；v7 未通过对照门槛。v9、v10 的独立同题验证均已完成：分别与各自 v8 对照同为 2/4、3/4，没有解题数提升，也均未正式提交。详见 [v9](experiments/v9_issue_pinning_20261201.md)、[v10](experiments/v10_command_only_20261201.md) 记录。

## 可以直接做什么

- 从 v1–v6 或官方 starter 生成根目录包含 `agent.yaml` 的 ZIP。
- 校验模型配置、YAML 引用、重复文件名和归档路径。
- 运行本地回归测试，无需 GPU 或 Kaggle 登录。
- 生成私有 Kaggle Notebook，在固定任务面板上比较两个版本。

## 快速开始

需要 Python 3.11+。克隆私有仓库需要你的 GitHub 登录。

```bash
git clone https://github.com/Kaka20040226/gemma-4-developer-agent.git
cd gemma-4-developer-agent
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python src/build_submission.py --version v6
python src/validate_submission.py submissions/baseline_v6/submission.zip
```

构建器按固定顺序和时间戳打包，不修改 agent 源文件。默认拒绝覆盖已有提交包；重新构建时可指定新路径：

```bash
python src/build_submission.py --version v6 --output submissions/baseline_v6/rebuilt.zip
```

仅在明确要覆盖时使用 `--force`。支持 `starter_v1`、`v1` 至 `v6`。已有历史提交 ZIP 保持原样；新构建的 ZIP 元数据不同，但文件内容可比对。

## 版本与结果

| 版本 | 主要变化 | 已核实结果 |
|---|---|---|
| v1 | 31B 模型、提示词基线 | 用户报告公榜 0.17 |
| v2 | 精简工具，改进编辑恢复和时间分配 | 用户报告公榜 0.17 |
| v3 | 安全替换与编辑恢复 | 同题对照 v2/v3 均 1/5；未提交 |
| v4 | 公开入口验证与修正 | 公榜 0.15；私榜 0.12（`58221616`） |
| v5 | 输出上限增加至 16384 | 无已核实评测结果 |
| v6 | 工具调用预算从 28 增至 40 | 同题对照 v4/v6 均 0/4；正式评测超时 |
| v7 | 5 分钟、28 次调用、40 turns、2048 思考预算及明确收尾 | 对照 1/2，低于 v6 的 2/2；未提交 |
| v8 | 保留 v6 的 40 次调用和 4096 思考；5.5 分钟、40 turns、明确终止 | 两次同包提交：公榜 0.15 / 0.12，私榜 0.08 / 0.13 |
| v9 | v8 的模型/预算不变，在系统提示中固定题目 | 同题对照 v8/v9 均 2/4；未正式提交 |
| v10 | v8 的模型/预算不变，仅提供单字符串命令读写接口 | 另一面板 v8/v10 均 3/4；未正式提交 |

v6 保留 v4 的 `gemma-4-31b-it-qat-w4a16-ct`、8 分钟预算及采样设置。4 道有效开发题上，平均 agent 时间由 299.9 秒增至 455.5 秒。这是一次小样本实验，不能外推为完整公榜结果。详见 [v6 实验记录](experiments/v6_tool_budget_20261117.md)。其他来源的提交分数不归属于某个本地版本，除非有对应包哈希。

## 目录

```text
agent/                    官方 starter 与 v1–v6 的 YAML、采样配置和提示词
src/build_submission.py   生成并校验提交 ZIP
src/validate_submission.py
src/build_paired_notebook.py
src/paired_eval.py        Kaggle 专用评测代码，由 Notebook 构建器嵌入
tests/                    本地打包、编辑恢复和评测目录回归测试
experiments/              实验设计、冻结面板与结果分析
docs/                     评测操作说明
```

`notebooks/` 由构建器生成。`input/`、`submissions/`、`models/`、`remote_outputs/` 等输入和产物不随 Git 上传。个人 `kaggle_kernels/` 元数据也留在本地。

`src/train.py`、`src/model_dispatcher.py`、`src/config.py` 和 `configs/baseline.yaml` 是保留的历史脚手架，当前 agent 流程不使用它们；其中训练入口尚未实现。

## Kaggle 评测与提交

生成 v4/v6 对照 Notebook：

```bash
python src/build_paired_notebook.py --v6
```

评测需要比赛专用环境、模型和 GPU；本地安装依赖不提供该运行环境。按 [评测说明](docs/evaluation.md) 操作。生成 Notebook、运行测试和打包均不会自动提交比赛。

准备好 Kaggle API 登录并接受比赛规则后，可手动提交：

```bash
python -m pip install -r requirements-kaggle.txt
python -m kaggle competitions submit gemma-4-developer-agent \
  -f submissions/baseline_v6/submission.zip -m "v6 40-tool-call budget"
python -m kaggle competitions submissions gemma-4-developer-agent -v -q
```

## 来源与保存范围

来源和第三方内容说明见 [NOTICE.md](NOTICE.md)。本仓库用于个人私有备份，不包含比赛原始数据、模型权重、评测 trace、API 密钥或提交包。公开分享或添加队外协作者前，需重新核对[比赛规则](https://www.kaggle.com/competitions/gemma-4-developer-agent/rules)及第三方许可。
