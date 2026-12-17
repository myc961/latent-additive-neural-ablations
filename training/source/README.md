# 各阶段的实现摘录

[复算入口](../README.md) · [评分表](../../README.md#ranking) · [方法来源](../../methods/README.md) · [文件指纹](../sources.csv)

以下按实现所在阶段列出本项目的函数和类。代码与当时的源文件逐字符核对，保留原函数名、变量名与缩进。少量辅助函数会在多个阶段被复用。原始输入路径、第三方库和本机启动环境未随摘录分发。单个片段需要原工程上下文。

[有评分的主干改法](../../methods/module-audit.md#projection) · [仅存代码的分支和对照](#positions)

## 周二 · 组内表征、少样本与标签

| 文件 | 函数与类 |
|---|---|
| [finetune.py](s2-finetune.md) | `start`、`penalty`、`loss_parts`、`gradient_check`、`fit_one` |
| [label_data.py](s2-label_data.md) | `WithInfo`、`inputs`、`channels`、`condition`、`grouped`、`settings`、`check_channel_alignment` |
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

## 其他实现存档 · 样本限制与配对约束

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

<a id="positions"></a>

## 历史代码的改动位置与出处

**① 两路输入 → ② 两个 MLP 分别提取特征 → ③ 特征逐维相加 → ④ MLP 解码 → ⑤ 扰动后的基因表达**

**下表只标注代码，未计入首页 97 行。** [有评分的配置](../../methods/module-audit.md)另列。这里的“是”指新增计算接入原网络的前向过程，不能据此认定单靶预测一定改善。

| 本地代码 | 主干加改模块？ | 改动位置 | 论文 | 出处 | 原任务 | 本地采用 |
| --- | --- | --- | --- | --- | --- | --- |
| [DCDA](s6-graph.md) | **是·扰动分支** | ② 扰动路输出，③ 前 | [Graph-guided Cross-composition Feature Disentanglement for Compositional Zero-shot Learning](https://aclanthology.org/2025.findings-acl.137/) | ACL Findings 2025 | 由属性与物体预测从未见过的视觉组合。 | 用图卷积在组合与成员之间传信息，检验共享标签结构。 |
| [CDS](s7-adapters.md) | **是·扰动分支** | ② 扰动路输出，③ 前 | [Context-based and Diversity-driven Specificity in Compositional Zero-Shot Learning](https://openaccess.thecvf.com/content/CVPR2024/papers/Li_Context-based_and_Diversity-driven_Specificity_in_Compositional_Zero-Shot_Learning_CVPR_2024_paper.pdf) | CVPR 2024 | 把图像与没有见过的属性和物体搭配联系起来。 | 两套注意力分别处理当前靶点和其余伙伴，再轮换聚合。 |
| [Wukong](s8-Wukong-adapters.md) | **是·扰动分支** | ② 扰动路输出，③ 前 | [Wukong: Towards a Scaling Law for Large-Scale Recommendation](https://proceedings.mlr.press/v235/zhang24ao.html) | ICML 2024 | 对推荐系统中的特征做高阶交互，预测用户响应。 | 建模不同靶点的成对乘积。单靶只有一个非零标签时，成对乘积全为零，无偏置分支不会直接增加单靶特征。 |
| [CODEX](s8-CODEX-adapters.md) | **是·扰动分支** | ② 扰动路输出，读取表达表示 | [CODEX: COunterfactual Deep learning for the in silico EXploration of cancer cell line perturbations](https://pubmed.ncbi.nlm.nih.gov/38940173/) | Bioinformatics 2024 | 预测癌细胞系对干预及其组合的响应。 | 同一靶点在各组合共享一个读取对照细胞状态的变换网络。 |
| [TabM](s8-TabM-adapters.md) | **是·扰动分支** | ② 扰动路输出，③ 前 | [TabM: Advancing Tabular Deep Learning with Parameter-Efficient Ensembling](https://arxiv.org/abs/2410.24210) | ICLR 2025 | 高效集成多个共享参数的表格预测器。 | 四组输入缩放和输出头共用中间网络，尝试减小稀有组合的估计波动。 |
| [QuANN](s8-QuANN-adapters.md) | **是·扰动分支** | ② 扰动路输出，③ 前 | [Improving Set Function Approximation with Quasi-Arithmetic Neural Networks](https://ssanner.github.io/papers/iclr26_quann.pdf) | ICLR 2026 | 用可学习的广义平均拟合无序集合函数。 | 学习一种可逆的集合平均，允许组合内不同成员产生非线性交互。 |
| [FCNLCN](s8-FCNLCN-adapters.md) | **是·扰动分支** | ② 扰动路输出，③ 前 | [FCN: Fusing Exponential and Linear Cross Network for Click-Through Rate Prediction](https://arxiv.org/abs/2407.13349) | KDD 2026 | 学习点击率任务中的特征交叉。 | 两层低成本特征交叉，覆盖最高三阶的标签交互。 |
| [PrePR](s8-PrePR-adapters.md) | **是·扰动分支** | ② 扰动路输出，③ 前 | [Predicting and interpreting cell-type-specific drug responses in the small-data regime using inductive priors](https://www.nature.com/articles/s42256-026-01202-2) | Nature Machine Intelligence 2026 | 在数据较少时预测特定细胞类型的药物响应。 | 让训练对照的共表达图提供批次背景。仅移植图注意力，保留原版的扰动标签输入。 |
| [MLoRE](s8-MLoRE-adapters.md) | **是·扰动分支** | ② 扰动路输出，③ 前 | [Multi-Task Dense Prediction via Mixture of Low-Rank Experts](https://arxiv.org/abs/2403.17749) | CVPR 2024 | 让多项视觉密集预测任务共享特征并保留任务特异性。 | 共享一条公共通路，每个标签组合再从四个低秩专家中选两个加权。 |
| [KAN](s8-KAN-adapters.md) | **是·扰动分支** | ② 扰动路输出，③ 前 | [KAN: Kolmogorov–Arnold Networks](https://proceedings.iclr.cc/paper_files/paper/2025/hash/afaed89642ea100935e39d39a4da602c-Abstract-Conference.html) | ICLR 2025 | 以可学习的一维函数表示网络连接。 | 先把组合标签投影为连续坐标，再用共享的可学习样条函数预测残差。 |
| [IHNN](s8-IHNN-adapters.md) | **是·扰动分支** | ② 扰动路输出，③ 前 | [Implicit Hypergraph Neural Network](https://arxiv.org/abs/2508.14101) | arXiv 2025 | 用超图表示节点之间的多元关系。 | 把每种双靶或三靶保留为一个整体，让相同靶点和不同组合双向交换信息。 |
| [QPool](s8-QPool-adapters.md) | **是·扰动分支** | ② 扰动路输出，③ 前 | [Stacking Deep Set Networks and Pooling by Quantiles](https://proceedings.mlr.press/v235/chen24bo.html) | ICML 2024 | 用分位数聚合无序集合。 | 用成员嵌入的最小值、中位数与最大值表示组合，保留共同水平与成员差异。 |
| [HeadAttn](s8-HeadAttn-adapters.md) | **是·扰动分支** | ② 扰动路输出，③ 前 | [Post-Training Embedding Enhancement for Long-Tail Recommendation](https://dmlab.kaist.ac.kr/~kijungs/papers/edgeCIKM2024.pdf) | CIKM 2024 | 利用高频项目的信息改善长尾推荐表示。 | 借助 17 个训练样本较多的多靶组合，用注意力为低频组合与隐藏单靶学习修正。 |
| [MHKRP](s8-MHKRP-adapters.md) | **是·扰动分支** | ② 扰动路输出，③ 前 | [Revisiting Feature Interactions from the Perspective of Quadratic Neural Networks for Click-through Rate Prediction](https://arxiv.org/abs/2505.17999) | KDD 2025 | 用多头乘积表示点击率预测的特征交互。 | 每个在场标签从其他成员读取多路投影，仅让多靶组合产生交互增量。 |
| [OptFusion](s8-OptFusion-adapters.md) | **是·扰动分支** | ② 两路编码后，③ 前 | [Fusion Matters: Learning Fusion in Deep Click-through Rate Prediction Models](https://arxiv.org/abs/2411.15731) | WSDM 2025 | 让网络搜索点击率预测中的特征融合方式。 | 让网络学习对照状态与扰动标签的融合权重，空扰动校正为零。 |
| [MC](s5-mixed.md) | 否·训练期偏移 | 训练·随机截距 | [Enabling Mixed Effects Neural Networks for Diverse, Clustered Data Using Monte Carlo Methods](https://www.ijcai.org/proceedings/2024/0555.pdf) | IJCAI 2024 | 在带组结构的观测中学习固定效应和组间随机效应。 | 保留神经主干，按组合估计随机截距。本地连续输出实现每轮抽两次后验样本，预测单靶时只用主干。 |
| [PairComplex](../paired_features.py) | **是·表达分支** | ② 表达 MLP 首层 | [TOPS-speed complex-valued convolutional accelerator for feature extraction and inference](https://www.nature.com/articles/s41467-024-55321-8) | Nature Communications 2025 | 利用光学硬件加速复值卷积和图像特征提取。 | 将同批次的组合和对应背景分别减去训练对照均值，得到两个输入通道。两组实数向量按复数乘法的符号与共享权重提取，送到表达编码器的第一层。没有使用光学加速器。 |

共享向量额外借鉴 [NFM · 2017](https://arxiv.org/abs/1708.05027) 的二阶向量池化。样本数权重与[部分汇聚](https://mc-stan.org/learn-stan/case-studies/pool-binary-trials.html)思想有关。后者只用于说明设计动机。

| 相关实现与对照 | 主干加改模块？ | 改动位置 | 细节 |
| --- | --- | --- | --- |
| [PairSym、PairFree、PairDiff、PairFlip](../paired_features.py) | **是·表达分支** | ② 表达 MLP 第一层 | 与 PairComplex 共用接入位置，分别改变投影、权重共享、输入通道或左右顺序。 |
| [Member、Fixed、Count](s9-adapters.md) | **是·扰动分支** | ② 扰动路输出，③ 前 | 改动低秩专家分支中组合和成员表示的使用方式。 |
| [FMBPerm、Vector、Wide、VecPerm1/2/3](s9-adapters.md) | **是·扰动分支** | ② 扰动路输出，③ 前 | 对交互分支分别检验成员对应、向量交互和宽度。 |
| [Self、Shuffle](s6-graph.md) | **是·扰动分支** | ② 扰动路输出，③ 前 | 改变组合图连接，主干标签仍保留。 |
| [GM_Shuffle](s5-mixed.md) | 否·训练期偏移 | 训练·随机截距 | 改变组合与随机截距分组的对应。 |
| [A、A_plain](s4-route_a.md) | 否·训练期偏移 | 训练·③ 后的临时偏移 | 在模拟隐藏任务中比较有无临时更新，预测时仍使用原主干。 |
| [B、B_flat](s4-route_b.md) | 否·训练调整 | 训练·重建目标 | 校正用于计算损失的表达目标，不改解码器。 |
| [C、C_null](s4-route_c.md) | 否·训练调整 | 训练·换靶约束 | 使用同一背景下的差值，或对部分差值随机反号。 |
| [P、P_plain](s4-route_p.md) | 否·训练调整 | 训练·辅助损失与梯度 | 计算分半相关监督，比较两种梯度。 |
| [All、Focus、Local](s4-train.md) | 否·数据范围 | ① 可见条件范围 | 用于核对输入、训练和验证范围的选择。 |
