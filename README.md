# Gemma 4 Developer Agent

[![Checks](https://github.com/Kaka20040226/gemma-4-developer-agent/actions/workflows/checks.yml/badge.svg)](https://github.com/Kaka20040226/gemma-4-developer-agent/actions/workflows/checks.yml)
![Python](https://img.shields.io/badge/Python-3.11%2B-blue)

面向 [Google — The Gemma 4 Developer Agent Competition](https://www.kaggle.com/competitions/gemma-4-developer-agent) 的个人实验仓库。保存版本化的编码 agent、可复现提交包构建工具，以及在 Kaggle 上运行的同题对照评测。

**v8 已提交正式评测，编号 `58654221`，结果待返回。** v6 的 `58505759` 已确认运行超时；列表中的 `COMPLETE` 只表示处理结束。v7 的 [对照记录](experiments/v7_timeout_20261120.md)显示解题数从 2/2 降至 1/2，因此未提交。v8 与 v6 同为 2/2，本轮平均耗时减少约 12.4%；完整比赛运行时限和分数仍未验证。详见 [v8 记录](experiments/v8_runtime_20261121.md)。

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
| v4 | 公开入口验证与修正 | 公榜 0.15；本地结果见实验报告 |
| v5 | 输出上限增加至 16384 | 无已核实评测结果 |
| v6 | 工具调用预算从 28 增至 40 | 同题对照 v4/v6 均 0/4；正式评测超时 |
| v7 | 5 分钟、28 次调用、40 turns、2048 思考预算及明确收尾 | 对照 1/2，低于 v6 的 2/2；未提交 |
| v8 | 保留 v6 的 40 次调用和 4096 思考；5.5 分钟、40 turns、明确终止 | 回归 2/2、平均耗时减少约 12.4%；正式提交 `58654221` 待评测 |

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
