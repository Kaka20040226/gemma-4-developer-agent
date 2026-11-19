# 在 Kaggle 运行同题对照

本地测试只检查打包、提示词中的编辑恢复示例和评测输出目录。它不调用模型，也不估计公榜分数。

## 生成 Notebook

```bash
python src/build_paired_notebook.py --v6
```

生成 `notebooks/baseline_v6_paired_eval.ipynb`，内嵌当前 v4、v6 文件与 `src/paired_eval.py`。修改 agent 后重新生成，不要手工编辑生成文件中的副本。

其他已有实验：不带参数生成 v2/v3 对照；`--v4` 生成 v3/v4；`--v5` 生成 v4/v5。各参数互斥。任务面板位于 `experiments/*_panel_*.json`；v6 复用 v5 的冻结面板。

## 运行环境

1. 在 Kaggle 打开并 Fork [官方 Getting Started Notebook](https://www.kaggle.com/code/ryanholbrook/getting-started-gemma-4-developer-agent)，保留比赛 BYOD 容器。
2. 导入生成的 Notebook，设置为 Private。
3. 挂载比赛 `gemma-4-developer-agent`、数据集 `metric/gemma-4-developer-agent-wheelhouse` 和模型 `google/gemma-4/Other/gemma-4-31b-it-qat-w4a16-ct/2`。
4. 选择比赛提供的 L4x4 运行环境，关闭 Internet，在新会话运行。启动前在 Kaggle 核对当前 GPU 可用额度。

普通本地 Python 环境无法替代比赛容器；重跑前使用新会话，避免旧输出和运行时状态影响结果。

## 阅读结果

评测器先对公开任务运行空补丁和参考补丁，只纳入“空补丁失败、参考补丁通过”的任务，再交替执行两个 agent。结果位于 `/kaggle/working/v6_paired_eval/`：

| 文件 | 用途 |
|---|---|
| `experiment_log.json` | 实验设置、状态、耗时 |
| `bundle_hashes.json` | 实际评测的 agent 内容哈希 |
| `audit.jsonl`、`valid_panel.json` | 参考补丁检查与有效任务 |
| `metrics.jsonl`、`paired_summary.json` | 解题率、胜负和时间比较 |
| `results/` | 逐题结果与诊断 trace |

下载结果到本地 `remote_outputs/` 保存，不提交到 GitHub。此 Notebook 不会生成比赛提交操作。正式提交前，用独立打包器构建 ZIP，并比对其成员内容与评测记录。

已有面板经过人工查看后，用于排查问题；新的收益判断应另选未检查过的任务。单个面板和单个随机种子不足以证明公榜提升。
