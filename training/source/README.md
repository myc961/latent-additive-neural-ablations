# 各阶段的实现摘录

[复算入口](../README.md) · [评分表](../../README.md#ranking) · [方法来源](../../methods/README.md) · [文件指纹](../sources.csv)

以下按实现所在阶段列出本项目的函数和类。代码与当时的源文件逐字符核对，保留原函数名、变量名与缩进。少量辅助函数会在多个阶段被复用。原始输入路径、第三方库和本机启动环境未随摘录分发。单个片段需要原工程上下文。

## 周二 · 组内表征、少样本与标签

| 文件 | 函数与类 |
|---|---|
| [finetune.py](s2-finetune.md) | `start`、`penalty`、`loss_parts`、`gradient_check`、`fit_one` |
| [label_data.py](s2-label_data.md) | `WithInfo`、`channels`、`condition`、`grouped`、`settings`、`check_channel_alignment` |
| [label_train.py](s2-label_train.md) | `fit` |
| [block_train.py](s2-block_train.md) | `term`、`Anchor`、`run_w` |
| [edge_train.py](s2-edge_train.md) | `Terms`、`compare_rc`、`fit` |
| [project_train.py](s2-project_train.md) | `Anchor`、`run_w` |
| [support_train.py](s2-support_train.md) | `term`、`Anchor`、`run_w` |
| [proxy_transfer.py](s2-proxy_transfer.md) | `center`、`bc`、`dose`、`opt`、`adapt`、`aux` |
| [proxy_teacher.py](s2-proxy_teacher.md) | `subgroup`、`singles` |
| [reference_train.py](s2-reference_train.md) | `fit`、`validate` |
| [align_factor_fit.py](s2-align_factor_fit.md) | `compute` |
| [align_matched_fit.py](s2-align_matched_fit.md) | `compute` |
| [size_train.py](s2-size_train.md) | `adjust` |

## 周二 · 模拟隐藏、方向约束与门控

| 文件 | 函数与类 |
|---|---|
| [prepare.py](s3-prepare.md) | `moments` |
| [gate.py](s3-gate.md) | `edge`、`make_edges`、`design`、`Mixer`、`combine`、`targets`、`fit`、`coeff` |
| [direct.py](s3-direct.md) | `projectors`、`Terms`、`control` |
| [signed.py](s3-signed.md) | `weighted_stats`、`Terms`、`control` |
| [extend.py](s3-extend.md) | `extend` |

## 周三 · 扩展训练、样本限制与配对约束

| 文件 | 函数与类 |
|---|---|
| [prepare.py](s4-prepare.md) | `identity`、`draw`、`other` |
| [matrices.py](s4-matrices.md) | `logscale`、`select`、`features` |
| [train.py](s4-train.md) | `construct`、`call`、`indices`、`sample`、`data`、`validate`、`queries`、`fit` |
| [route_a.py](s4-route_a.md) | `make_tasks`、`Episode` |
| [route_b.py](s4-route_b.md) | `formation` |
| [route_c.py](s4-route_c.md) | `prepare`、`ctrlarray`、`SwapLoss` |
| [route_p.py](s4-route_p.md) | `keysplit`、`centered`、`unit`、`revised`、`pearson`、`View` |
| [route_train.py](s4-route_train.md) | `fit` |
| [pearson_train.py](s4-pearson_train.md) | `fit` |

## 周三 · 组合随机效应的神经网络分支

| 文件 | 函数与类 |
|---|---|
| [mixed.py](s5-mixed.md) | `variance_start`、`group_map`、`post`、`Mixed`、`numeric_check` |
| [fit_gm.py](s5-fit_gm.md) | `fit` |

## 周三 · DCDA 与两种对照

| 文件 | 函数与类 |
|---|---|
| [graph.py](s6-graph.md) | `adjacency`、`GraphAdapter`、`attach`、`estimate`、`validate`、`queries` |
| [fit.py](s6-fit.md) | `fit` |

## 周三 · CDS 适配

| 文件 | 函数与类 |
|---|---|
| [adapters.py](s7-adapters.md) | `tokens`、`RoleAttention`、`RoleAdapter`、`attach`、`estimate`、`validate`、`queries` |

## 周三起 · 独立支路筛选

| 文件 | 函数与类 |
|---|---|
| [Wukong/adapters.py](s8-Wukong-adapters.md) | `RoleAdapter`、`attach`、`estimate` |
| [CODEX/adapters.py](s8-CODEX-adapters.md) | `RoleAdapter`、`attach`、`estimate` |
| [TabM/adapters.py](s8-TabM-adapters.md) | `RoleAdapter`、`attach`、`estimate` |
| [QuANN/adapters.py](s8-QuANN-adapters.md) | `RoleAdapter`、`attach`、`estimate` |
| [FCNLCN/adapters.py](s8-FCNLCN-adapters.md) | `RoleAdapter`、`attach`、`estimate` |
| [PrePR/adapters.py](s8-PrePR-adapters.md) | `RoleAdapter`、`attach`、`estimate` |
| [MLoRE/adapters.py](s8-MLoRE-adapters.md) | `RoleAdapter`、`attach`、`estimate` |
| [KAN/adapters.py](s8-KAN-adapters.md) | `RoleAdapter`、`attach`、`estimate` |
| [IHNN/adapters.py](s8-IHNN-adapters.md) | `RoleAdapter`、`attach`、`estimate` |
| [QPool/adapters.py](s8-QPool-adapters.md) | `RoleAdapter`、`attach`、`estimate` |
| [HeadAttn/adapters.py](s8-HeadAttn-adapters.md) | `RoleAdapter`、`attach`、`estimate` |
| [MHKRP/adapters.py](s8-MHKRP-adapters.md) | `RoleAdapter`、`attach`、`estimate` |
| [FMBPerm/adapters.py](s8-FMBPerm-adapters.md) | `RoleAdapter`、`attach`、`estimate` |
| [OptFusion/adapters.py](s8-OptFusion-adapters.md) | `RoleAdapter`、`attach`、`estimate` |

## 周四 · 专家与交互的独立消融

| 文件 | 函数与类 |
|---|---|
| [adapters.py](s9-adapters.md) | `counts`、`weights`、`remap`、`RoleAdapter`、`LegacyFMB`、`VectorFMB`、`attach`、`signature`、`estimate`、`validate`、`queries` |
| [fit.py](s9-fit.md) | `fit`、`seal` |
| [recheck.py](s9-recheck.md) | `mlp`、`sim`、`spread`、`branch_numpy`、`training_orders`、`inspect` |
| [score.py](s9-score.md) | `readout` |
| [analyze.py](s9-analyze.md) | `metric_rows`、`stacked`、`stability` |
