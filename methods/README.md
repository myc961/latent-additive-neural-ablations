# 论文来源与实际改动

[首页](../README.md#ranking) · [评价口径](../protocol/README.md) · [训练实现](../training/README.md)

[查看原版架构图、两路输入和模块接入点](latent-additive.md)

## 论文和借用范围

LatentAdditive 的来源是 [PerturBench · NeurIPS 2025](https://proceedings.neurips.cc/paper_files/paper/2025/hash/8aee537279a66ced96319dfca3c00002-Abstract-Datasets_and_Benchmarks_Track.html)。下列论文提供相应思路。表中代码为本地适配名，在 GSE90063 上的成绩只对应改装后的本地实验。跨领域借鉴、特征调整、训练目标和控制实验分别标注，不把它们合计成同等数量的新论文或新架构。

| 本地代码 | 论文 | 出处 | 原任务 | 本地采用 |
| --- | --- | --- | --- | --- |
| DCDA | [Graph-guided Cross-composition Feature Disentanglement for Compositional Zero-shot Learning](https://aclanthology.org/2025.findings-acl.137/) | ACL Findings 2025 | 由属性与物体预测从未见过的视觉组合。 | 用图卷积在组合与成员之间传信息，检验共享标签结构。 |
| CDS | [Context-based and Diversity-driven Specificity in Compositional Zero-Shot Learning](https://openaccess.thecvf.com/content/CVPR2024/papers/Li_Context-based_and_Diversity-driven_Specificity_in_Compositional_Zero-Shot_Learning_CVPR_2024_paper.pdf) | CVPR 2024 | 把图像与没有见过的属性和物体搭配联系起来。 | 两套注意力分别处理当前靶点和其余伙伴，再轮换聚合。 |
| Wukong | [Wukong: Towards a Scaling Law for Large-Scale Recommendation](https://proceedings.mlr.press/v235/zhang24ao.html) | ICML 2024 | 对推荐系统中的特征做高阶交互，预测用户响应。 | 把多靶组合中的成对交互单独建模，减少主效应承担的组合偏差。 |
| CODEX | [CODEX: COunterfactual Deep learning for the in silico EXploration of cancer cell line perturbations](https://pubmed.ncbi.nlm.nih.gov/38940173/) | Bioinformatics 2024 | 预测癌细胞系对干预及其组合的响应。 | 同一靶点在各组合共享一个读取对照细胞状态的变换网络。 |
| TabM | [TabM: Advancing Tabular Deep Learning with Parameter-Efficient Ensembling](https://arxiv.org/abs/2410.24210) | ICLR 2025 | 高效集成多个共享参数的表格预测器。 | 四组输入缩放和输出头共用中间网络，尝试减小稀有组合的估计波动。 |
| QuANN | [Improving Set Function Approximation with Quasi-Arithmetic Neural Networks](https://ssanner.github.io/papers/iclr26_quann.pdf) | ICLR 2026 | 用可学习的广义平均拟合无序集合函数。 | 学习一种可逆的集合平均，允许组合内不同成员产生非线性交互。 |
| FCNLCN | [FCN: Fusing Exponential and Linear Cross Network for Click-Through Rate Prediction](https://arxiv.org/abs/2407.13349) | KDD 2026 | 学习点击率任务中的特征交叉。 | 两层低成本特征交叉，覆盖最高三阶的标签交互。 |
| PrePR | [Predicting and interpreting cell-type-specific drug responses in the small-data regime using inductive priors](https://www.nature.com/articles/s42256-026-01202-2) | Nature Machine Intelligence 2026 | 在数据较少时预测特定细胞类型的药物响应。 | 让训练对照的共表达图提供批次背景。仅移植图注意力，保留原版的扰动标签输入。 |
| MLoRE | [Multi-Task Dense Prediction via Mixture of Low-Rank Experts](https://arxiv.org/abs/2403.17749) | CVPR 2024 | 让多项视觉密集预测任务共享特征并保留任务特异性。 | 共享一条公共通路，每个标签组合再从四个低秩专家中选两个加权。 |
| KAN | [KAN: Kolmogorov–Arnold Networks](https://proceedings.iclr.cc/paper_files/paper/2025/hash/afaed89642ea100935e39d39a4da602c-Abstract-Conference.html) | ICLR 2025 | 以可学习的一维函数表示网络连接。 | 先把组合标签投影为连续坐标，再用共享的可学习样条函数预测残差。 |
| IHNN | [Implicit Hypergraph Neural Network](https://arxiv.org/abs/2508.14101) | arXiv 2025 | 用超图表示节点之间的多元关系。 | 把每种双靶或三靶保留为一个整体，让相同靶点和不同组合双向交换信息。 |
| QPool | [Stacking Deep Set Networks and Pooling by Quantiles](https://proceedings.mlr.press/v235/chen24bo.html) | ICML 2024 | 用分位数聚合无序集合。 | 用成员嵌入的最小值、中位数与最大值表示组合，保留共同水平与成员差异。 |
| HeadAttn | [Post-Training Embedding Enhancement for Long-Tail Recommendation](https://dmlab.kaist.ac.kr/~kijungs/papers/edgeCIKM2024.pdf) | CIKM 2024 | 利用高频项目的信息改善长尾推荐表示。 | 借助 17 个训练样本较多的多靶组合，用注意力为低频组合与隐藏单靶学习修正。 |
| MHKRP | [Revisiting Feature Interactions from the Perspective of Quadratic Neural Networks for Click-through Rate Prediction](https://arxiv.org/abs/2505.17999) | KDD 2025 | 用多头乘积表示点击率预测的特征交互。 | 每个在场标签从其他成员读取多路投影，仅让多靶组合产生交互增量。 |
| OptFusion | [Fusion Matters: Learning Fusion in Deep Click-through Rate Prediction Models](https://arxiv.org/abs/2411.15731) | WSDM 2025 | 让网络搜索点击率预测中的特征融合方式。 | 让网络学习对照状态与扰动标签的融合权重，空扰动校正为零。 |
| MC | [Enabling Mixed Effects Neural Networks for Diverse, Clustered Data Using Monte Carlo Methods](https://www.ijcai.org/proceedings/2024/0555.pdf) | IJCAI 2024 | 在带组结构的观测中学习固定效应和组间随机效应。 | 保留神经主干，按组合估计随机截距。本地连续输出实现每轮抽两次后验样本，预测单靶时只用主干。 |
| PairComplex | [TOPS-speed complex-valued convolutional accelerator for feature extraction and inference](https://www.nature.com/articles/s41467-024-55321-8) | Nature Communications 2025 | 利用光学硬件加速复值卷积和图像特征提取。 | 将同批次的组合和对应背景分别减去训练对照均值，得到两个输入通道。两组实数向量按复数乘法的符号与共享权重提取，送到表达编码器的第一层。没有使用光学加速器。 |

共享向量额外借鉴 [NFM · 2017](https://arxiv.org/abs/1708.05027) 的二阶向量池化。样本数权重与[部分汇聚](https://mc-stan.org/learn-stan/case-studies/pool-binary-trials.html)思想有关。后者只用于说明设计动机。

## 按配置查阅

| 配置 | 用途 | 本地具体变化 | 灵感或依据 |
| --- | --- | --- | --- |
| [G80-NoTeacher · 去除辅助预测](../methods/t-G80-NoTeacher.md) | 门控消融 | 屏蔽包含辅助网络的两项候选，用剩余四项构造输入。训练门控 80 步，单独输出门控预测。这项单独读出由一个小型门控网络给出，不含原版的预测。 | [条件神经过程 · ICML 2018](https://proceedings.mlr.press/v80/garnelo18a.html) 提供从可见样本构建练习的类比 |
| [G400-NoTeacher · 去除辅助预测](../methods/t-G400-NoTeacher.md) | 门控消融 | 屏蔽包含辅助网络的两项候选，用剩余四项构造输入。从首段验证选点恢复权重，重置优化器后再训练 400 步，单独输出门控预测。这项单独读出由一个小型门控网络给出，不含原版的预测。 | [条件神经过程 · ICML 2018](https://proceedings.mlr.press/v80/garnelo18a.html) 提供从可见样本构建练习的类比 |
| [B_flat · 同批同阶固定强度](../methods/x-B_flat.md) | 消融 | 沿用 B 的参照，把每个组合的校正比例统一为同批同阶的训练位置加权平均值。 | B 的对照 · [PerturBench · NeurIPS 2025](https://proceedings.neurips.cc/paper_files/paper/2025/hash/8aee537279a66ced96319dfca3c00002-Abstract-Datasets_and_Benchmarks_Track.html) |
| [ByBatch · 分批计算](../methods/t-ByBatch.md) | 训练改动 | 按每个捕获批次单独计算向两搭档均值靠近的损失，然后批次等权。仅一个批次时与 Support 等价。 | 本地损失设计 · [PerturBench · NeurIPS 2025](https://proceedings.neurips.cc/paper_files/paper/2025/hash/8aee537279a66ced96319dfca3c00002-Abstract-Datasets_and_Benchmarks_Track.html) |
| [Precision · 按精度融合搭档](../methods/t-Precision.md) | 训练改动 | 保留原惩罚，结合可见单靶的测量方差，对两搭档赋不同权重。 | 本地损失设计 · [PerturBench · NeurIPS 2025](https://proceedings.neurips.cc/paper_files/paper/2025/hash/8aee537279a66ced96319dfca3c00002-Abstract-Datasets_and_Benchmarks_Track.html) |
| [Individual · 逐基因调权](../methods/t-Individual.md) | 训练改动 | 每个基因单独估计向可见搭档平均效应靠近的训练惩罚强度。 | 本地逐基因训练对照 · [PerturBench · NeurIPS 2025](https://proceedings.neurips.cc/paper_files/paper/2025/hash/8aee537279a66ced96319dfca3c00002-Abstract-Datasets_and_Benchmarks_Track.html) |
| [NullFlip · 零点参照 · 反向路径](../methods/t-NullFlip.md) | 负对照 | 参照取起点时 A 的零效应。保留校正系数并反向使用差分。微调时搭档预测也可移动。 | 本地参照消融 · [Das 与 Sanghavi · ICML 2023](https://proceedings.mlr.press/v202/das23d.html) 为相关工作 |
| [Null0 · 零点参照 · 无差分](../methods/t-Null0.md) | 消融 | 参照取起点时 A 的零效应。关闭替换差分，仅保留参照惩罚。微调时搭档预测也可移动。 | 本地参照消融 · [Das 与 Sanghavi · ICML 2023](https://proceedings.mlr.press/v202/das23d.html) 为相关工作 |
| [Always · 固定强度 1](../methods/t-Always.md) | 消融 | 把 Support 的强度固定为 1。 | 本地损失设计 · [PerturBench · NeurIPS 2025](https://proceedings.neurips.cc/paper_files/paper/2025/hash/8aee537279a66ced96319dfca3c00002-Abstract-Datasets_and_Benchmarks_Track.html) |
| [NullFix · 零点参照 · 校正路径](../methods/t-NullFix.md) | 方案 | 参照取起点时 A 的零效应。引入扣除共享采样误差的系数。微调时搭档预测也可移动。 | 本地参照消融 · [Das 与 Sanghavi · ICML 2023](https://proceedings.mlr.press/v202/das23d.html) 为相关工作 |
| [Support · 按可靠性调整](../methods/t-Support.md) | 训练改动 | 依据组合均值的噪声和可见单靶差异估计惩罚力度，令 A 预测接近两搭档的训练均值。 | 本地损失设计 · [PerturBench · NeurIPS 2025](https://proceedings.neurips.cc/paper_files/paper/2025/hash/8aee537279a66ced96319dfca3c00002-Abstract-Datasets_and_Benchmarks_Track.html) |
| [Flat · 所有基因统一强度](../methods/t-Flat.md) | 消融 | 对所有基因使用十组方案的平均惩罚强度。 | 本地逐基因训练对照 · [PerturBench · NeurIPS 2025](https://proceedings.neurips.cc/paper_files/paper/2025/hash/8aee537279a66ced96319dfca3c00002-Abstract-Datasets_and_Benchmarks_Track.html) |
| [Permute · 错位基因权重](../methods/t-Permute.md) | 负对照 | 保留权重分布，打乱基因与权重的对应。 | 本地逐基因训练对照 · [PerturBench · NeurIPS 2025](https://proceedings.neurips.cc/paper_files/paper/2025/hash/8aee537279a66ced96319dfca3c00002-Abstract-Datasets_and_Benchmarks_Track.html) |
| [LeaveOne · 组内排除自身](../methods/t-LeaveOne.md) | 消融 | 按表达分组，每个基因估计权重时从所在组中去掉自身。 | 本地逐基因训练对照 · [PerturBench · NeurIPS 2025](https://proceedings.neurips.cc/paper_files/paper/2025/hash/8aee537279a66ced96319dfca3c00002-Abstract-Datasets_and_Benchmarks_Track.html) |
| [Decile · 按表达分组](../methods/t-Decile.md) | 训练改动 | 按训练表达分成十组，每组单独估计惩罚权重。 | 本地逐基因训练对照 · [PerturBench · NeurIPS 2025](https://proceedings.neurips.cc/paper_files/paper/2025/hash/8aee537279a66ced96319dfca3c00002-Abstract-Datasets_and_Benchmarks_Track.html) |
| [Random · 随机分组](../methods/t-Random.md) | 负对照 | 保留各组大小，随机分组再估计惩罚强度。 | 本地逐基因训练对照 · [PerturBench · NeurIPS 2025](https://proceedings.neurips.cc/paper_files/paper/2025/hash/8aee537279a66ced96319dfca3c00002-Abstract-Datasets_and_Benchmarks_Track.html) |
| [B · 分组校正重建目标](../methods/x-B.md) | 训练改动 | 按同批同阶其他组合的表达、采样方差及有效细胞数，对小组的重建目标作平移。只改训练目标，推理仍使用原网络。 | 本地训练目标设计 · [PerturBench · NeurIPS 2025](https://proceedings.neurips.cc/paper_files/paper/2025/hash/8aee537279a66ced96319dfca3c00002-Abstract-Datasets_and_Benchmarks_Track.html) |
| [Half · 固定强度 ½](../methods/t-Half.md) | 消融 | 把 Support 的强度固定为 0.5。 | 本地损失设计 · [PerturBench · NeurIPS 2025](https://proceedings.neurips.cc/paper_files/paper/2025/hash/8aee537279a66ced96319dfca3c00002-Abstract-Datasets_and_Benchmarks_Track.html) |
| [NullPath · 零点参照 · 原始路径](../methods/t-NullPath.md) | 消融 | 参照取起点时 A 的零效应。引入未校正的路径系数。微调时搭档预测也可移动。 | 本地参照消融 · [Das 与 Sanghavi · ICML 2023](https://proceedings.mlr.press/v202/das23d.html) 为相关工作 |
| [Flip · 反向差分](../methods/t-Flip.md) | 负对照 | 保持 Fix 的幅度，反转差分指向。 | 本地替换路径实验 · [Systema](https://www.nature.com/articles/s41587-025-02777-8) 为共同效应背景 |
| [Tie · 靠近搭档](../methods/t-Tie.md) | 训练对照 | 令预测 A 与 B、C 预测均值之间的差异趋近零。 | 本地替换路径实验 · [Systema](https://www.nature.com/articles/s41587-025-02777-8) 为共同效应背景 |
| [Swap · 路径一致性](../methods/t-Swap.md) | 训练对照 | 使用历史路径一致性系数，统一放到当前微调位置。 | 本地替换路径实验 · [Systema](https://www.nature.com/articles/s41587-025-02777-8) 为共同效应背景 |
| [Fix · 校正共享误差](../methods/t-Fix.md) | 方案 | 从两条路径的内积中扣除估计的共享误差，将缩放值限制在 0 到 1，再监督目标对比。 | 本地替换路径实验 · [Systema](https://www.nature.com/articles/s41587-025-02777-8) 为共同效应背景 |
| [Power · 变化强度](../methods/t-Power.md) | 训练对照 | 以历史信噪比系数缩小目标差分。 | 本地替换路径实验 · [Systema](https://www.nature.com/articles/s41587-025-02777-8) 为共同效应背景 |
| [Focus · 目标相关组合](../methods/x-Focus.md) | 数据对照 | 保留含目标的组合、能匹配到的去目标背景，以及当前三靶可见条件。训练池和可见验证池一起改变。 | [PerturBench · NeurIPS 2025](https://proceedings.neurips.cc/paper_files/paper/2025/hash/8aee537279a66ced96319dfca3c00002-Abstract-Datasets_and_Benchmarks_Track.html) |
| [G80H-NoTeacher · 去除辅助预测](../methods/t-G80H-NoTeacher.md) | 门控消融 | 屏蔽包含辅助网络的两项候选，用剩余四项构造输入。训练门控 80 步，将门控预测与原版等权混合。 | [条件神经过程 · ICML 2018](https://proceedings.mlr.press/v80/garnelo18a.html) 提供从可见样本构建练习的类比 |
| [MeanEdge · 共同均值＋换靶差分](../methods/t-MeanEdge.md) | 方案 | 用可见单靶的训练平均效应约束三个单靶预测的平均值。以同背景双靶差分约束预测单靶之差，并按测量噪声减弱证据。 | 本地三项训练损失 · [Systema](https://www.nature.com/articles/s41587-025-02777-8) 为背景 |
| [MeanEdgeID · 共同均值＋换靶差分＋靶点方向](../methods/t-MeanEdgeID.md) | 方案 | 用可见单靶的训练平均效应约束三个单靶预测的平均值。以同背景双靶差分约束预测单靶之差，并按测量噪声减弱证据。用可见训练单靶之间的差异方向约束预测的方向。 | 本地三项训练损失 · [Systema](https://www.nature.com/articles/s41587-025-02777-8) 为背景 |
| [A · 模拟隐藏](../methods/x-A.md) | 方案 | 在训练单靶中临时隐藏一个可见靶点，用含它的支持组合做一步潜在偏移，再用其可见单靶监督。测试时走原主干。 | [MAML · ICML 2017](https://proceedings.mlr.press/v70/finn17a.html) 的内层更新思路 |
| [G400H-NoTeacher · 去除辅助预测](../methods/t-G400H-NoTeacher.md) | 门控消融 | 屏蔽包含辅助网络的两项候选，用剩余四项构造输入。从首段验证选点恢复权重，重置优化器后再训练 400 步，将门控预测与原版等权混合。 | [条件神经过程 · ICML 2018](https://proceedings.mlr.press/v80/garnelo18a.html) 提供从可见样本构建练习的类比 |
| [Path · 未校正路径](../methods/t-Path.md) | 方案 | 按路径内积估计差分强度，不扣共享测量误差。 | 本地替换路径实验 · [Systema](https://www.nature.com/articles/s41587-025-02777-8) 为共同效应背景 |
| [FMBPerm · 交互成员错位](../methods/x-FMBPerm.md) | 负对照 | 保留原始主干和交互支路全部参数，仅把支路的多靶成员按阶数和近似样本量错位。 | [Wukong · ICML 2024](https://proceedings.mlr.press/v235/zhang24ao.html) |
| [G400-Noise · 观测噪声](../methods/t-G400-Noise.md) | 门控消融 | 只向门控器提供四种观测候选的均值不确定性。从首段验证选点恢复权重，重置优化器后再训练 400 步，单独输出门控预测。 | [条件神经过程 · ICML 2018](https://proceedings.mlr.press/v80/garnelo18a.html) 提供从可见样本构建练习的类比 |
| [CD · 组内一致性与解耦](../methods/t-CD.md) | 历史对照 | 复用先前的一致性与共同效应分离组合，列作周二实验的历史锚点。 | [PerturBench · NeurIPS 2025](https://proceedings.neurips.cc/paper_files/paper/2025/hash/8aee537279a66ced96319dfca3c00002-Abstract-Datasets_and_Benchmarks_Track.html) 的历史本地改动 |
| [VecPerm2 · 向量错位 2](../methods/x-VecPerm2.md) | 负对照 | 保持主干标签和支路参数，在靶点数相同、细胞数相近的组合之间错位，置换种子 74124。 | [Wukong · ICML 2024](https://proceedings.mlr.press/v235/zhang24ao.html) 和 [NFM · 2017](https://arxiv.org/abs/1708.05027) 的成对向量聚合 |
| [Wukong · 成对内积](../methods/x-Wukong.md) | 适配 | 把多靶组合中的成对交互单独建模，减少主效应承担的组合偏差。 | [Wukong · ICML 2024](https://proceedings.mlr.press/v235/zhang24ao.html) |
| [A_plain · 取消临时偏移](../methods/x-A_plain.md) | 消融 | 与 A 使用相同的模拟任务和监督，将内层更新产生的偏移设为零。 | [MAML · ICML 2017](https://proceedings.mlr.press/v70/finn17a.html) 的内层更新思路 |
| [MLoRE · 低秩专家](../methods/x-MLoRE.md) | 适配 | 共享一条公共通路，每个标签组合再从四个低秩专家中选两个加权。 | [MLoRE · CVPR 2024](https://arxiv.org/abs/2403.17749) |
| [Wide · 共享向量扩宽](../methods/x-Wide.md) | 消融 | 只把 Vector 隐层宽度增至 411，额外参数 20,112 个，与 Wukong 的 20,096 个接近。 | [Wukong · ICML 2024](https://proceedings.mlr.press/v235/zhang24ao.html) 和 [NFM · 2017](https://arxiv.org/abs/1708.05027) 的成对向量聚合 |
| [CDS · 双路注意力](../methods/x-CDS.md) | 适配 | 两套注意力分别处理当前靶点和其余伙伴，再轮换聚合。 | [CDS-CZSL · CVPR 2024](https://openaccess.thecvf.com/content/CVPR2024/papers/Li_Context-based_and_Diversity-driven_Specificity_in_Compositional_Zero-Shot_Learning_CVPR_2024_paper.pdf) |
| [C · 组内一致性](../methods/t-C.md) | 历史对照 | 复用周二已有的组合背景一致性对照，用来定位后续变化。 | [PerturBench · NeurIPS 2025](https://proceedings.neurips.cc/paper_files/paper/2025/hash/8aee537279a66ced96319dfca3c00002-Abstract-Datasets_and_Benchmarks_Track.html) 的历史本地改动 |
| [Self · 仅自环](../methods/x-Self.md) | 消融 | 去掉所有节点间的边，检查仅增加网络容量会怎样。 | [DCDA · ACL Findings 2025](https://aclanthology.org/2025.findings-acl.137/) |
| [VecPerm1 · 向量错位 1](../methods/x-VecPerm1.md) | 负对照 | 保持主干标签和支路参数，在靶点数相同、细胞数相近的组合之间错位，置换种子 74123。 | [Wukong · ICML 2024](https://proceedings.mlr.press/v235/zhang24ao.html) 和 [NFM · 2017](https://arxiv.org/abs/1708.05027) 的成对向量聚合 |
| [PrePR · 对照图注意力](../methods/x-PrePR.md) | 适配 | 让训练对照的共表达图提供批次背景。仅移植图注意力，保留原版的扰动标签输入。 | [PrePR-CT · Nature Machine Intelligence 2026](https://www.nature.com/articles/s42256-026-01202-2) |
| [Vector · Wukong 共享向量](../methods/x-Vector.md) | 本轮改动 | 对每个在场靶点对取 16 维逐元素乘积，求和后经相同的 16→64→32 映射。单靶交互为零。 | [Wukong · ICML 2024](https://proceedings.mlr.press/v235/zhang24ao.html) 和 [NFM · 2017](https://arxiv.org/abs/1708.05027) 的成对向量聚合 |
| [All · 原版 LatentAdditive](../methods/x-All.md) | 原版 | 保留 LatentAdditive 训练目标，纳入同一数据范围内可见的对照、单靶、双靶和三靶。GSE90063 有 24 个标签位，GSE211862 有 4 个。 | [PerturBench · NeurIPS 2025](https://proceedings.neurips.cc/paper_files/paper/2025/hash/8aee537279a66ced96319dfca3c00002-Abstract-Datasets_and_Benchmarks_Track.html) |
| [FlipEdge · 反向边](../methods/t-FlipEdge.md) | 负对照 | 将换靶差分取反。 | 本地三项训练损失的诊断 · [PerturBench · NeurIPS 2025](https://proceedings.neurips.cc/paper_files/paper/2025/hash/8aee537279a66ced96319dfca3c00002-Abstract-Datasets_and_Benchmarks_Track.html) |
| [Member · 只用成员和](../methods/x-Member.md) | 消融 | 多靶项分别查询同一组专家，再把成员修正相加。单靶不改变。 | [MLoRE · CVPR 2024](https://arxiv.org/abs/2403.17749) 与本地成员共享假设 |
| [PairDiff · 仅用差值](../methods/x-PairDiff.md) | 消融 | 保留 x − y，另一通道全零，投影容量和通道数不变。 | [Bai 等 · Nature Communications 2025](https://www.nature.com/articles/s41467-024-55321-8) 提供特征提取的启发，复值映射的实数分块见 [Trabelsi 等 · Deep Complex Networks](https://arxiv.org/abs/1705.09792)。同批配对和融合位置为本地设计 |
| [Fixed · 固定混合](../methods/x-Fixed.md) | 消融 | 用所有多靶训练位置的平均权重，固定融合组合修正与成员修正之和。 | [MLoRE · CVPR 2024](https://arxiv.org/abs/2403.17749) 与本地成员共享假设 |
| [Shuffle · 图成员错位](../methods/x-Shuffle.md) | 负对照 | 保留原始标签，打乱图支路中的组合成员。 | [DCDA · ACL Findings 2025](https://aclanthology.org/2025.findings-acl.137/) |
| [PairFree · 自由实值投影](../methods/x-PairFree.md) | 消融 | 初始变换相同，允许下半部两块独立更新。自由度和参数量均增加。 | [Bai 等 · Nature Communications 2025](https://www.nature.com/articles/s41467-024-55321-8) 提供特征提取的启发，复值映射的实数分块见 [Trabelsi 等 · Deep Complex Networks](https://arxiv.org/abs/1705.09792)。同批配对和融合位置为本地设计 |
| [ZeroEdge · 去掉实测差分](../methods/t-ZeroEdge.md) | 消融 | 所有边权为 0，保留对预测差的约束。 | 本地三项训练损失的诊断 · [PerturBench · NeurIPS 2025](https://proceedings.neurips.cc/paper_files/paper/2025/hash/8aee537279a66ced96319dfca3c00002-Abstract-Datasets_and_Benchmarks_Track.html) |
| [MC · 组合随机截距](../methods/x-MC.md) | 方案 | 保留神经主干，按组合估计随机截距。本地连续输出实现每轮抽两次后验样本，预测单靶时只用主干。 | [MC-GMENN · IJCAI 2024](https://www.ijcai.org/proceedings/2024/0555.pdf) |
| [TabM · 共享集成](../methods/x-TabM.md) | 适配 | 四组输入缩放和输出头共用中间网络，尝试减小稀有组合的估计波动。 | [TabM · ICLR 2025](https://arxiv.org/abs/2410.24210) |
| [GM_Shuffle · 错位分组](../methods/x-GM_Shuffle.md) | 负对照 | 维持分组规模，打乱训练记录与随机截距组的对应。 | [MC-GMENN · IJCAI 2024](https://www.ijcai.org/proceedings/2024/0555.pdf) 的本地对照 |
| [EdgeID · 换靶差分＋靶点方向](../methods/t-EdgeID.md) | 方案 | 以同背景双靶差分约束预测单靶之差，并按测量噪声减弱证据。用可见训练单靶之间的差异方向约束预测的方向。 | 本地三项训练损失 · [Systema](https://www.nature.com/articles/s41587-025-02777-8) 为背景 |
| [PairFlip · 随机交换两侧](../methods/x-PairFlip.md) | 负对照 | 配对汇总前用固定随机种子 61743 交换部分输入的两侧，检查方向一致性的贡献。 | [Bai 等 · Nature Communications 2025](https://www.nature.com/articles/s41467-024-55321-8) 提供特征提取的启发，复值映射的实数分块见 [Trabelsi 等 · Deep Complex Networks](https://arxiv.org/abs/1705.09792)。同批配对和融合位置为本地设计 |
| [P_plain · 普通相关监督](../methods/x-P_plain.md) | 消融 | 使用与 P 相同的分半任务和系数，按相关损失的普通导数反向传播。 | P 的对照 · [WAVE](https://pmc.ncbi.nlm.nih.gov/articles/PMC13683412/) 作为相关工作 |
| [PairSym · 对称实值投影](../methods/x-PairSym.md) | 消融 | 保持相同输入、初值与参数量，把第一路 Ux − Vy 改为 Ux + Vy。第二路保持 Vx + Uy。 | [Bai 等 · Nature Communications 2025](https://www.nature.com/articles/s41467-024-55321-8) 提供特征提取的启发，复值映射的实数分块见 [Trabelsi 等 · Deep Complex Networks](https://arxiv.org/abs/1705.09792)。同批配对和融合位置为本地设计 |
| [HeadAttn · 高频组合注意力](../methods/x-HeadAttn.md) | 适配 | 借助 17 个训练样本较多的多靶组合，用注意力为低频组合与隐藏单靶学习修正。 | [EDGE · CIKM 2024](https://dmlab.kaist.ac.kr/~kijungs/papers/edgeCIKM2024.pdf) |
| [MHKRP · 多头乘积](../methods/x-MHKRP.md) | 适配 | 每个在场标签从其他成员读取多路投影，仅让多靶组合产生交互增量。 | [MH-KRP · KDD 2025](https://arxiv.org/abs/2505.17999) |
| [FlatEdge · 固定边权](../methods/t-FlatEdge.md) | 消融 | 用三条边的平均可靠性替代不同边的强度。 | 本地三项训练损失的诊断 · [PerturBench · NeurIPS 2025](https://proceedings.neurips.cc/paper_files/paper/2025/hash/8aee537279a66ced96319dfca3c00002-Abstract-Datasets_and_Benchmarks_Track.html) |
| [Edge · 换靶差分](../methods/t-Edge.md) | 方案 | 以同背景双靶差分约束预测单靶之差，并按测量噪声减弱证据。 | 本地三项训练损失 · [Systema](https://www.nature.com/articles/s41587-025-02777-8) 为背景 |
| [DCDA · 组合图](../methods/x-DCDA.md) | 适配 | 用图卷积在组合与成员之间传信息，检验共享标签结构。 | [DCDA · ACL Findings 2025](https://aclanthology.org/2025.findings-acl.137/) |
| [UV-Reverse · 互补反向](../methods/t-UV-Reverse.md) | 负对照 | 将组合互补项的差分方向取反。 | 本地互补结构训练损失 · [PerturBench · NeurIPS 2025](https://proceedings.neurips.cc/paper_files/paper/2025/hash/8aee537279a66ced96319dfca3c00002-Abstract-Datasets_and_Benchmarks_Track.html) |
| [VecPerm3 · 向量错位 3](../methods/x-VecPerm3.md) | 负对照 | 保持主干标签和支路参数，在靶点数相同、细胞数相近的组合之间错位，置换种子 74125。 | [Wukong · ICML 2024](https://proceedings.mlr.press/v235/zhang24ao.html) 和 [NFM · 2017](https://arxiv.org/abs/1708.05027) 的成对向量聚合 |
| [P · 分半一致性梯度](../methods/x-P.md) | 方案 | 把训练组分半，在相关损失的反向更新中增加方向一致处的贡献。前向的相关目标与 P_plain 相同。 | 本地梯度规则 · [GradDrop](https://proceedings.neurips.cc/paper/2020/hash/16002f7a455a94aa4e91cc34ebdb9f2d-Abstract.html) 和 [SAND-mask](https://arxiv.org/abs/2106.02266) 为相关工作 |
| [G400-Constant · 常数门控](../methods/t-G400-Constant.md) | 门控消融 | 输入特征全置零，学习一组共享融合权重。从首段验证选点恢复权重，重置优化器后再训练 400 步，单独输出门控预测。 | [条件神经过程 · ICML 2018](https://proceedings.mlr.press/v80/garnelo18a.html) 提供从可见样本构建练习的类比 |
| [CODEX · 共享干预网络](../methods/x-CODEX.md) | 适配 | 同一靶点在各组合共享一个读取对照细胞状态的变换网络。 | [CODEX · Bioinformatics 2024](https://pubmed.ncbi.nlm.nih.gov/38940173/) |
| [FCNLCN · 线性交叉](../methods/x-FCNLCN.md) | 适配 | 两层低成本特征交叉，覆盖最高三阶的标签交互。 | [FCN · LCN · KDD 2026](https://arxiv.org/abs/2407.13349) |
| [PairComplex · 复值共享投影](../methods/x-PairComplex.md) | 本轮改动 | 将同批次的组合和对应背景分别减去训练对照均值，得到两个输入通道。两组实数向量按复数乘法的符号与共享权重提取，送到表达编码器的第一层。没有使用光学加速器。 | [Bai 等 · Nature Communications 2025](https://www.nature.com/articles/s41467-024-55321-8) 提供特征提取的启发，复值映射的实数分块见 [Trabelsi 等 · Deep Complex Networks](https://arxiv.org/abs/1705.09792)。同批配对和融合位置为本地设计 |
| [C_null · 随机反号](../methods/x-C_null.md) | 负对照 | 保留相同配对与差值大小，训练时随机反转一半目标方向。 | C 的负对照 · [Systema](https://www.nature.com/articles/s41587-025-02777-8) |
| [G80-Constant · 常数门控](../methods/t-G80-Constant.md) | 门控消融 | 输入特征全置零，学习一组共享融合权重。训练门控 80 步，单独输出门控预测。 | [条件神经过程 · ICML 2018](https://proceedings.mlr.press/v80/garnelo18a.html) 提供从可见样本构建练习的类比 |
| [Count · MLoRE 按细胞数调权](../methods/x-Count.md) | 本轮改动 | 组合分支权重为 n/(n+20)，其余交给成员和。n 按当前组合的不同训练细胞计，重复槽不增权。20 是本轮预先指定的常数。 | [MLoRE · CVPR 2024](https://arxiv.org/abs/2403.17749) 与本地成员共享假设 |
| [G80-Noise · 观测噪声](../methods/t-G80-Noise.md) | 门控消融 | 只向门控器提供四种观测候选的均值不确定性。训练门控 80 步，单独输出门控预测。 | [条件神经过程 · ICML 2018](https://proceedings.mlr.press/v80/garnelo18a.html) 提供从可见样本构建练习的类比 |
| [G400H-Noise · 观测噪声](../methods/t-G400H-Noise.md) | 门控消融 | 只向门控器提供四种观测候选的均值不确定性。从首段验证选点恢复权重，重置优化器后再训练 400 步，将门控预测与原版等权混合。 | [条件神经过程 · ICML 2018](https://proceedings.mlr.press/v80/garnelo18a.html) 提供从可见样本构建练习的类比 |
| [KAN · 样条残差](../methods/x-KAN.md) | 适配 | 先把组合标签投影为连续坐标，再用共享的可学习样条函数预测残差。 | [KAN · ICLR 2025](https://proceedings.iclr.cc/paper_files/paper/2025/hash/afaed89642ea100935e39d39a4da602c-Abstract-Conference.html) |
| [UV-NoCross · 去除内积](../methods/t-UV-NoCross.md) | 消融 | 平均正确与反向两种损失，保留对幅度的约束。 | 本地互补结构训练损失 · [PerturBench · NeurIPS 2025](https://proceedings.neurips.cc/paper_files/paper/2025/hash/8aee537279a66ced96319dfca3c00002-Abstract-Datasets_and_Benchmarks_Track.html) |
| [QuANN · 广义平均](../methods/x-QuANN.md) | 适配 | 学习一种可逆的集合平均，允许组合内不同成员产生非线性交互。 | [QuANN · ICLR 2026](https://ssanner.github.io/papers/iclr26_quann.pdf) |
| [G400H-WrongTarget · 练习标签错位](../methods/t-G400H-WrongTarget.md) | 负对照 | 对模拟练习标签做循环错配。从首段验证选点恢复权重，重置优化器后再训练 400 步，将门控预测与原版等权混合。 | [条件神经过程 · ICML 2018](https://proceedings.mlr.press/v80/garnelo18a.html) 提供从可见样本构建练习的类比 |
| [G80H-WrongTarget · 练习标签错位](../methods/t-G80H-WrongTarget.md) | 负对照 | 对模拟练习标签做循环错配。训练门控 80 步，将门控预测与原版等权混合。 | [条件神经过程 · ICML 2018](https://proceedings.mlr.press/v80/garnelo18a.html) 提供从可见样本构建练习的类比 |
| [QPool · 分位数池化](../methods/x-QPool.md) | 适配 | 用成员嵌入的最小值、中位数与最大值表示组合，保留共同水平与成员差异。 | [分位数池化 · ICML 2024](https://proceedings.mlr.press/v235/chen24bo.html) |
| [G400-ScrambledNoise · 不确定性错位](../methods/t-G400-ScrambledNoise.md) | 负对照 | 打乱噪声特征和基因的对应。从首段验证选点恢复权重，重置优化器后再训练 400 步，单独输出门控预测。 | [条件神经过程 · ICML 2018](https://proceedings.mlr.press/v80/garnelo18a.html) 提供从可见样本构建练习的类比 |
| [C · 同背景换靶](../methods/x-C.md) | 方案 | 比较同批次、共享一到两个背景靶点的组合。用实测换靶差值监督对应的预测差异。 | [Systema](https://www.nature.com/articles/s41587-025-02777-8) 与 [Dixit 等 · Cell 2016](https://pmc.ncbi.nlm.nih.gov/articles/PMC5181115/) |
| [G400H-ScrambledNoise · 不确定性错位](../methods/t-G400H-ScrambledNoise.md) | 负对照 | 打乱噪声特征和基因的对应。从首段验证选点恢复权重，重置优化器后再训练 400 步，将门控预测与原版等权混合。 | [条件神经过程 · ICML 2018](https://proceedings.mlr.press/v80/garnelo18a.html) 提供从可见样本构建练习的类比 |
| [G400H-Constant · 常数门控](../methods/t-G400H-Constant.md) | 门控消融 | 输入特征全置零，学习一组共享融合权重。从首段验证选点恢复权重，重置优化器后再训练 400 步，将门控预测与原版等权混合。 | [条件神经过程 · ICML 2018](https://proceedings.mlr.press/v80/garnelo18a.html) 提供从可见样本构建练习的类比 |
| [G80H-Constant · 常数门控](../methods/t-G80H-Constant.md) | 门控消融 | 输入特征全置零，学习一组共享融合权重。训练门控 80 步，将门控预测与原版等权混合。 | [条件神经过程 · ICML 2018](https://proceedings.mlr.press/v80/garnelo18a.html) 提供从可见样本构建练习的类比 |
| [G80H-Noise · 观测噪声](../methods/t-G80H-Noise.md) | 门控消融 | 只向门控器提供四种观测候选的均值不确定性。训练门控 80 步，将门控预测与原版等权混合。 | [条件神经过程 · ICML 2018](https://proceedings.mlr.press/v80/garnelo18a.html) 提供从可见样本构建练习的类比 |
| [MeanID · 共同均值＋靶点方向](../methods/t-MeanID.md) | 方案 | 用可见单靶的训练平均效应约束三个单靶预测的平均值。用可见训练单靶之间的差异方向约束预测的方向。 | 本地三项训练损失 · [Systema](https://www.nature.com/articles/s41587-025-02777-8) 为背景 |
| [Mean · 共同均值](../methods/t-Mean.md) | 方案 | 用可见单靶的训练平均效应约束三个单靶预测的平均值。 | 本地三项训练损失 · [Systema](https://www.nature.com/articles/s41587-025-02777-8) 为背景 |
| [G400H-Joint · 联合门控](../methods/t-G400H-Joint.md) | 门控主比较 | 同时使用候选偏离和测量不确定性。从首段验证选点恢复权重，重置优化器后再训练 400 步，将门控预测与原版等权混合。 | [条件神经过程 · ICML 2018](https://proceedings.mlr.press/v80/garnelo18a.html) 提供从可见样本构建练习的类比 |
| [Center · 三靶共同中心](../methods/t-Center.md) | 训练改动 | 把向搭档均值靠近的惩罚施加在三个查询的预测均值上。 | 本地损失设计 · [PerturBench · NeurIPS 2025](https://proceedings.neurips.cc/paper_files/paper/2025/hash/8aee537279a66ced96319dfca3c00002-Abstract-Datasets_and_Benchmarks_Track.html) |
| [UV-Cycle · 互补错位](../methods/t-UV-Cycle.md) | 负对照 | 轮换双靶配对，破坏正确的互补关系。 | 本地互补结构训练损失 · [PerturBench · NeurIPS 2025](https://proceedings.neurips.cc/paper_files/paper/2025/hash/8aee537279a66ced96319dfca3c00002-Abstract-Datasets_and_Benchmarks_Track.html) |
| [G80H-ScrambledNoise · 不确定性错位](../methods/t-G80H-ScrambledNoise.md) | 负对照 | 打乱噪声特征和基因的对应。训练门控 80 步，将门控预测与原版等权混合。 | [条件神经过程 · ICML 2018](https://proceedings.mlr.press/v80/garnelo18a.html) 提供从可见样本构建练习的类比 |
| [Sign-Dampen · 抑制弱证据](../methods/t-Sign-Dampen.md) | 方案 | 在缺少方向支持的基因上限制预测幅度。 | 本地方向约束 · [Urbut 等](https://www.nature.com/articles/s41588-018-0268-8) 为相关工作 |
| [G400-Joint · 联合门控](../methods/t-G400-Joint.md) | 单独读出 | 同时使用候选偏离和测量不确定性。从首段验证选点恢复权重，重置优化器后再训练 400 步，单独输出门控预测。 | [条件神经过程 · ICML 2018](https://proceedings.mlr.press/v80/garnelo18a.html) 提供从可见样本构建练习的类比 |
| [ToZero · 改用零效应](../methods/t-ToZero.md) | 消融 | 保留 Support 权重，训练参照从搭档均值改成零。 | 本地损失设计 · [PerturBench · NeurIPS 2025](https://proceedings.neurips.cc/paper_files/paper/2025/hash/8aee537279a66ced96319dfca3c00002-Abstract-Datasets_and_Benchmarks_Track.html) |
| [G80H-Joint · 联合门控](../methods/t-G80H-Joint.md) | 门控主比较 | 同时使用候选偏离和测量不确定性。训练门控 80 步，将门控预测与原版等权混合。 | [条件神经过程 · ICML 2018](https://proceedings.mlr.press/v80/garnelo18a.html) 提供从可见样本构建练习的类比 |
| [G80H-Disagreement · 候选偏离](../methods/t-G80H-Disagreement.md) | 门控消融 | 只使用候选相对组合辅助网络的偏离。训练门控 80 步，将门控预测与原版等权混合。 | [条件神经过程 · ICML 2018](https://proceedings.mlr.press/v80/garnelo18a.html) 提供从可见样本构建练习的类比 |
| [G400H-Disagreement · 候选偏离](../methods/t-G400H-Disagreement.md) | 门控消融 | 只使用候选相对组合辅助网络的偏离。从首段验证选点恢复权重，重置优化器后再训练 400 步，将门控预测与原版等权混合。 | [条件神经过程 · ICML 2018](https://proceedings.mlr.press/v80/garnelo18a.html) 提供从可见样本构建练习的类比 |
| [Raw · 未缩放差分](../methods/t-Raw.md) | 方案 | 用两条替换路径的平均值直接监督 A 相对两位搭档的偏离。 | 本地替换路径实验 · [Systema](https://www.nature.com/articles/s41587-025-02777-8) 为共同效应背景 |
| [Sign-Reverse · 预计方向反转](../methods/t-Sign-Reverse.md) | 负对照 | 保持强度，反转原证据给出的方向。 | 本地方向约束 · [Urbut 等](https://www.nature.com/articles/s41588-018-0268-8) 为相关工作 |
| [Sign-Flat · 等强度](../methods/t-Sign-Flat.md) | 方案 | 用全部基因的平均权重。 | 本地方向约束 · [Urbut 等](https://www.nature.com/articles/s41588-018-0268-8) 为相关工作 |
| [G400-WrongTarget · 练习标签错位](../methods/t-G400-WrongTarget.md) | 负对照 | 对模拟练习标签做循环错配。从首段验证选点恢复权重，重置优化器后再训练 400 步，单独输出门控预测。 | [条件神经过程 · ICML 2018](https://proceedings.mlr.press/v80/garnelo18a.html) 提供从可见样本构建练习的类比 |
| [G80-ScrambledNoise · 不确定性错位](../methods/t-G80-ScrambledNoise.md) | 负对照 | 打乱噪声特征和基因的对应。训练门控 80 步，单独输出门控预测。 | [条件神经过程 · ICML 2018](https://proceedings.mlr.press/v80/garnelo18a.html) 提供从可见样本构建练习的类比 |
| [G80-WrongTarget · 练习标签错位](../methods/t-G80-WrongTarget.md) | 负对照 | 对模拟练习标签做循环错配。训练门控 80 步，单独输出门控预测。 | [条件神经过程 · ICML 2018](https://proceedings.mlr.press/v80/garnelo18a.html) 提供从可见样本构建练习的类比 |
| [Sign-Permute · 权重错位](../methods/t-Sign-Permute.md) | 负对照 | 对基因权重做固定错位。 | 本地方向约束 · [Urbut 等](https://www.nature.com/articles/s41588-018-0268-8) 为相关工作 |
| [G80-Joint · 联合门控](../methods/t-G80-Joint.md) | 单独读出 | 同时使用候选偏离和测量不确定性。训练门控 80 步，单独输出门控预测。 | [条件神经过程 · ICML 2018](https://proceedings.mlr.press/v80/garnelo18a.html) 提供从可见样本构建练习的类比 |
| [G80-Disagreement · 候选偏离](../methods/t-G80-Disagreement.md) | 门控消融 | 只使用候选相对组合辅助网络的偏离。训练门控 80 步，单独输出门控预测。 | [条件神经过程 · ICML 2018](https://proceedings.mlr.press/v80/garnelo18a.html) 提供从可见样本构建练习的类比 |
| [G400-Disagreement · 候选偏离](../methods/t-G400-Disagreement.md) | 门控消融 | 只使用候选相对组合辅助网络的偏离。从首段验证选点恢复权重，重置优化器后再训练 400 步，单独输出门控预测。 | [条件神经过程 · ICML 2018](https://proceedings.mlr.press/v80/garnelo18a.html) 提供从可见样本构建练习的类比 |
| [Opposite · 反向强度](../methods/t-Opposite.md) | 消融 | 把 Support 的强度从 η 改为 1−η。 | 本地损失设计 · [PerturBench · NeurIPS 2025](https://proceedings.neurips.cc/paper_files/paper/2025/hash/8aee537279a66ced96319dfca3c00002-Abstract-Datasets_and_Benchmarks_Track.html) |
| [UV-JointUV · 联合约束](../methods/t-UV-JointUV.md) | 方案 | 合并互补配对和阶数曲率两项。 | 本地互补结构训练损失 · [PerturBench · NeurIPS 2025](https://proceedings.neurips.cc/paper_files/paper/2025/hash/8aee537279a66ced96319dfca3c00002-Abstract-Datasets_and_Benchmarks_Track.html) |
| [RawEdge · 保留全幅差分](../methods/t-RawEdge.md) | 消融 | 所有边权均为 1。 | 本地三项训练损失的诊断 · [PerturBench · NeurIPS 2025](https://proceedings.neurips.cc/paper_files/paper/2025/hash/8aee537279a66ced96319dfca3c00002-Abstract-Datasets_and_Benchmarks_Track.html) |
| [Weight · 整项调权](../methods/t-Weight.md) | 消融 | 保留原差分，用校正前的强度系数调节约束损失。 | 本地替换路径实验 · [Systema](https://www.nature.com/articles/s41587-025-02777-8) 为共同效应背景 |
| [Sign-Together · 方向与幅度](../methods/t-Sign-Together.md) | 方案 | 同时施加方向和弱证据限制。 | 本地方向约束 · [Urbut 等](https://www.nature.com/articles/s41588-018-0268-8) 为相关工作 |
| [StartPath · 起点参照 · 原始路径](../methods/t-StartPath.md) | 消融 | 参照取原版对 A 的起始预测。引入未校正的路径系数。微调时搭档预测也可移动。 | 本地参照消融 · [Das 与 Sanghavi · ICML 2023](https://proceedings.mlr.press/v202/das23d.html) 为相关工作 |
| [UV-Complement · 互补配对](../methods/t-UV-Complement.md) | 方案 | 约束单靶与互补双靶预测之和对三种配对一致。 | 本地互补结构训练损失 · [PerturBench · NeurIPS 2025](https://proceedings.neurips.cc/paper_files/paper/2025/hash/8aee537279a66ced96319dfca3c00002-Abstract-Datasets_and_Benchmarks_Track.html) |
| [StartFlip · 起点参照 · 反向路径](../methods/t-StartFlip.md) | 负对照 | 参照取原版对 A 的起始预测。保留校正系数并反向使用差分。微调时搭档预测也可移动。 | 本地参照消融 · [Das 与 Sanghavi · ICML 2023](https://proceedings.mlr.press/v202/das23d.html) 为相关工作 |
| [UV-Curvature · 阶数曲率](../methods/t-UV-Curvature.md) | 方案 | 约束单靶、双靶与三靶预测均值之间的二阶差。 | 本地互补结构训练损失 · [PerturBench · NeurIPS 2025](https://proceedings.neurips.cc/paper_files/paper/2025/hash/8aee537279a66ced96319dfca3c00002-Abstract-Datasets_and_Benchmarks_Track.html) |
| [StartFix · 起点参照 · 校正路径](../methods/t-StartFix.md) | 方案 | 参照取原版对 A 的起始预测。引入扣除共享采样误差的系数。微调时搭档预测也可移动。 | 本地参照消融 · [Das 与 Sanghavi · ICML 2023](https://proceedings.mlr.press/v202/das23d.html) 为相关工作 |
| [Start0 · 起点参照 · 无差分](../methods/t-Start0.md) | 消融 | 参照取原版对 A 的起始预测。关闭替换差分，仅保留参照惩罚。微调时搭档预测也可移动。 | 本地参照消融 · [Das 与 Sanghavi · ICML 2023](https://proceedings.mlr.press/v202/das23d.html) 为相关工作 |
| [Guard · 整项校正调权](../methods/t-Guard.md) | 方案 | 沿用原差分，用校正后的强度系数调节整个约束。 | 本地替换路径实验 · [Systema](https://www.nature.com/articles/s41587-025-02777-8) 为共同效应背景 |
| [ProjectBoth · 梯度投影 · 双靶与三靶](../methods/t-ProjectBoth.md) | 方案 | 当双靶和三靶的重建梯度与可见单靶方向冲突时，对冲突部分做投影，保留原验证规则。 | [PCGrad · NeurIPS 2020](https://arxiv.org/abs/2001.06782) 的单向适配 |
| [ProjectPair · 梯度投影 · 仅双靶](../methods/t-ProjectPair.md) | 方案 | 当双靶的重建梯度与可见单靶方向冲突时，对冲突部分做投影，保留原验证规则。 | [PCGrad · NeurIPS 2020](https://arxiv.org/abs/2001.06782) 的单向适配 |
| [ProjectTriple · 梯度投影 · 仅三靶](../methods/t-ProjectTriple.md) | 方案 | 当三靶的重建梯度与可见单靶方向冲突时，对冲突部分做投影，保留原验证规则。 | [PCGrad · NeurIPS 2020](https://arxiv.org/abs/2001.06782) 的单向适配 |
| [Off · 普通微调](../methods/t-Off.md) | 训练对照 | 使用原版选定权重，按现有重建目标做 40 步更新。验证可选第 0 步。 | [PerturBench · NeurIPS 2025](https://proceedings.neurips.cc/paper_files/paper/2025/hash/8aee537279a66ced96319dfca3c00002-Abstract-Datasets_and_Benchmarks_Track.html) |
| [ID · 靶点方向](../methods/t-ID.md) | 方案 | 用可见训练单靶之间的差异方向约束预测的方向。 | 本地三项训练损失 · [Systema](https://www.nature.com/articles/s41587-025-02777-8) 为背景 |
| [ReverseID · 反向可见标签](../methods/t-ReverseID.md) | 负对照 | 反转可见单靶的配对方向。 | 本地三项训练损失的诊断 · [PerturBench · NeurIPS 2025](https://proceedings.neurips.cc/paper_files/paper/2025/hash/8aee537279a66ced96319dfca3c00002-Abstract-Datasets_and_Benchmarks_Track.html) |
| [Sign-Uniform · 背景等权](../methods/t-Sign-Uniform.md) | 方案 | 用三种差值的平均直接监督。 | 本地方向约束 · [Urbut 等](https://www.nature.com/articles/s41588-018-0268-8) 为相关工作 |
| [Local · 仅当前三靶](../methods/x-Local.md) | 数据对照 | 保留扩展的输入维度，仅用当前三靶内可见的条件拟合与选轮。 | [PerturBench · NeurIPS 2025](https://proceedings.neurips.cc/paper_files/paper/2025/hash/8aee537279a66ced96319dfca3c00002-Abstract-Datasets_and_Benchmarks_Track.html) |
| [Sign-Evidence · 方向支持](../methods/t-Sign-Evidence.md) | 方案 | 鼓励模型接近有多条背景支持的效应方向。 | 本地方向约束 · [Urbut 等](https://www.nature.com/articles/s41588-018-0268-8) 为相关工作 |
| [Base · 组内原版](../methods/t-Base.md) | 原版 | 每次仅在当前三靶可见条件内训练。以同批训练对照为表达起点，三位扰动编码加到细胞潜在表示后再解码。 | [PerturBench · NeurIPS 2025](https://proceedings.neurips.cc/paper_files/paper/2025/hash/8aee537279a66ced96319dfca3c00002-Abstract-Datasets_and_Benchmarks_Track.html) |
| [GuideShuffle · 引导编号错位](../methods/label-GuideShuffle.md) | 负对照 | 在同批同条件内重新排列引导编号。 | 协变量负对照 · [PerturBench · NeurIPS 2025](https://proceedings.neurips.cc/paper_files/paper/2025/hash/8aee537279a66ced96319dfca3c00002-Abstract-Datasets_and_Benchmarks_Track.html) |
| [TransferAux · 只学组合的辅助网络](../methods/t-TransferAux.md) | 方案 | 额外拟合一个只见对照与组合的网络。保留主干三个预测的均值，替换为辅助网络给出的中心化差异。基因面板仍沿用原折。 | 本地辅助任务 · [PerturBench · NeurIPS 2025](https://proceedings.neurips.cc/paper_files/paper/2025/hash/8aee537279a66ced96319dfca3c00002-Abstract-Datasets_and_Benchmarks_Track.html) |
| [Base · 原版 · 标签实验](../methods/label-Base.md) | 原版 | 复用三个种子的组内原版，不增加引导编号或对照深度输入。 | [PerturBench · NeurIPS 2025](https://proceedings.neurips.cc/paper_files/paper/2025/hash/8aee537279a66ced96319dfca3c00002-Abstract-Datasets_and_Benchmarks_Track.html) |
| [Guide · 引导编号](../methods/label-Guide.md) | 方案 | 用组内中心化的引导编号作辅助输入，验证和测试将该输入置零。只在 GSE90063 有相应记录。 | 本地协变量设计 · [Dixit 等 · Cell 2016](https://pmc.ncbi.nlm.nih.gov/articles/PMC5181115/) |
| [DepthShuffle · 对照测序深度错位](../methods/label-DepthShuffle.md) | 负对照 | 在同批对照间重新排列深度协变量。 | 协变量负对照 · [PerturBench · NeurIPS 2025](https://proceedings.neurips.cc/paper_files/paper/2025/hash/8aee537279a66ced96319dfca3c00002-Abstract-Datasets_and_Benchmarks_Track.html) |
| [IHNN · 组合超图](../methods/x-IHNN.md) | 适配 | 把每种双靶或三靶保留为一个整体，让相同靶点和不同组合双向交换信息。 | [IHNN · arXiv 2025](https://arxiv.org/abs/2508.14101) |
| [Depth · 对照测序深度](../methods/label-Depth.md) | 方案 | 用训练对照的总计数做对数变换和批次内标准化，再与匹配对照一同输入模型。 | 本地协变量设计 · [Dixit 等 · Cell 2016](https://pmc.ncbi.nlm.nih.gov/articles/PMC5181115/) |
| [Null0_All · 验证规则](../methods/sel-Null0_All.md) | 验证诊断 | 按所有可见非对照条件的均方误差选轮。复用 Null0 的同一微调轨迹。 | 本地选轮诊断 · [PerturBench · NeurIPS 2025](https://proceedings.neurips.cc/paper_files/paper/2025/hash/8aee537279a66ced96319dfca3c00002-Abstract-Datasets_and_Benchmarks_Track.html) |
| [Null0_Single · 验证规则](../methods/sel-Null0_Single.md) | 验证诊断 | 只按可见单靶的批次内均方误差选轮。复用 Null0 的同一微调轨迹。 | 本地选轮诊断 · [PerturBench · NeurIPS 2025](https://proceedings.neurips.cc/paper_files/paper/2025/hash/8aee537279a66ced96319dfca3c00002-Abstract-Datasets_and_Benchmarks_Track.html) |
| [Null0_Count · 验证规则](../methods/sel-Null0_Count.md) | 验证诊断 | 按可见验证单靶的细胞数加权合并批次误差。复用 Null0 的同一微调轨迹。 | 本地选轮诊断 · [PerturBench · NeurIPS 2025](https://proceedings.neurips.cc/paper_files/paper/2025/hash/8aee537279a66ced96319dfca3c00002-Abstract-Datasets_and_Benchmarks_Track.html) |
| [Null0_Pool · 验证规则](../methods/sel-Null0_Pool.md) | 验证诊断 | 先对可见单靶的误差在批次间平均，再计算均方。复用 Null0 的同一微调轨迹。 | 本地选轮诊断 · [PerturBench · NeurIPS 2025](https://proceedings.neurips.cc/paper_files/paper/2025/hash/8aee537279a66ced96319dfca3c00002-Abstract-Datasets_and_Benchmarks_Track.html) |
| [Null0_Center · 验证规则](../methods/sel-Null0_Center.md) | 验证诊断 | 先去掉跨靶点共同误差，再计算均方。复用 Null0 的同一微调轨迹。 | 本地选轮诊断 · [PerturBench · NeurIPS 2025](https://proceedings.neurips.cc/paper_files/paper/2025/hash/8aee537279a66ced96319dfca3c00002-Abstract-Datasets_and_Benchmarks_Track.html) |
| [G400V-ScrambledNoise · 不确定性错位](../methods/t-G400V-ScrambledNoise.md) | 输出复查 | 打乱噪声特征和基因的对应。从首段验证选点恢复权重，重置优化器后再训练 400 步，由可见验证数据给出与原版的混合系数。 | [条件神经过程 · ICML 2018](https://proceedings.mlr.press/v80/garnelo18a.html) 提供从可见样本构建练习的类比 |
| [G400V-Joint · 联合门控](../methods/t-G400V-Joint.md) | 输出复查 | 同时使用候选偏离和测量不确定性。从首段验证选点恢复权重，重置优化器后再训练 400 步，由可见验证数据给出与原版的混合系数。 | [条件神经过程 · ICML 2018](https://proceedings.mlr.press/v80/garnelo18a.html) 提供从可见样本构建练习的类比 |
| [G400V-Noise · 观测噪声](../methods/t-G400V-Noise.md) | 输出复查 | 只向门控器提供四种观测候选的均值不确定性。从首段验证选点恢复权重，重置优化器后再训练 400 步，由可见验证数据给出与原版的混合系数。 | [条件神经过程 · ICML 2018](https://proceedings.mlr.press/v80/garnelo18a.html) 提供从可见样本构建练习的类比 |
| [G400V-NoTeacher · 去除辅助预测](../methods/t-G400V-NoTeacher.md) | 输出复查 | 屏蔽包含辅助网络的两项候选，用剩余四项构造输入。从首段验证选点恢复权重，重置优化器后再训练 400 步，由可见验证数据给出与原版的混合系数。 | [条件神经过程 · ICML 2018](https://proceedings.mlr.press/v80/garnelo18a.html) 提供从可见样本构建练习的类比 |
| [G400V-Disagreement · 候选偏离](../methods/t-G400V-Disagreement.md) | 输出复查 | 只使用候选相对组合辅助网络的偏离。从首段验证选点恢复权重，重置优化器后再训练 400 步，由可见验证数据给出与原版的混合系数。 | [条件神经过程 · ICML 2018](https://proceedings.mlr.press/v80/garnelo18a.html) 提供从可见样本构建练习的类比 |
| [G80V-NoTeacher · 去除辅助预测](../methods/t-G80V-NoTeacher.md) | 输出复查 | 屏蔽包含辅助网络的两项候选，用剩余四项构造输入。训练门控 80 步，由可见验证数据给出与原版的混合系数。 | [条件神经过程 · ICML 2018](https://proceedings.mlr.press/v80/garnelo18a.html) 提供从可见样本构建练习的类比 |
| [G80V-ScrambledNoise · 不确定性错位](../methods/t-G80V-ScrambledNoise.md) | 输出复查 | 打乱噪声特征和基因的对应。训练门控 80 步，由可见验证数据给出与原版的混合系数。 | [条件神经过程 · ICML 2018](https://proceedings.mlr.press/v80/garnelo18a.html) 提供从可见样本构建练习的类比 |
| [G80V-Joint · 联合门控](../methods/t-G80V-Joint.md) | 输出复查 | 同时使用候选偏离和测量不确定性。训练门控 80 步，由可见验证数据给出与原版的混合系数。 | [条件神经过程 · ICML 2018](https://proceedings.mlr.press/v80/garnelo18a.html) 提供从可见样本构建练习的类比 |
| [G80V-Disagreement · 候选偏离](../methods/t-G80V-Disagreement.md) | 输出复查 | 只使用候选相对组合辅助网络的偏离。训练门控 80 步，由可见验证数据给出与原版的混合系数。 | [条件神经过程 · ICML 2018](https://proceedings.mlr.press/v80/garnelo18a.html) 提供从可见样本构建练习的类比 |
| [G400V-Constant · 常数门控](../methods/t-G400V-Constant.md) | 输出复查 | 输入特征全置零，学习一组共享融合权重。从首段验证选点恢复权重，重置优化器后再训练 400 步，由可见验证数据给出与原版的混合系数。 | [条件神经过程 · ICML 2018](https://proceedings.mlr.press/v80/garnelo18a.html) 提供从可见样本构建练习的类比 |
| [G80V-Constant · 常数门控](../methods/t-G80V-Constant.md) | 输出复查 | 输入特征全置零，学习一组共享融合权重。训练门控 80 步，由可见验证数据给出与原版的混合系数。 | [条件神经过程 · ICML 2018](https://proceedings.mlr.press/v80/garnelo18a.html) 提供从可见样本构建练习的类比 |
| [G80V-Noise · 观测噪声](../methods/t-G80V-Noise.md) | 输出复查 | 只向门控器提供四种观测候选的均值不确定性。训练门控 80 步，由可见验证数据给出与原版的混合系数。 | [条件神经过程 · ICML 2018](https://proceedings.mlr.press/v80/garnelo18a.html) 提供从可见样本构建练习的类比 |
| [G400V-WrongTarget · 练习标签错位](../methods/t-G400V-WrongTarget.md) | 输出复查 | 对模拟练习标签做循环错配。从首段验证选点恢复权重，重置优化器后再训练 400 步，由可见验证数据给出与原版的混合系数。 | [条件神经过程 · ICML 2018](https://proceedings.mlr.press/v80/garnelo18a.html) 提供从可见样本构建练习的类比 |
| [G80V-WrongTarget · 练习标签错位](../methods/t-G80V-WrongTarget.md) | 输出复查 | 对模拟练习标签做循环错配。训练门控 80 步，由可见验证数据给出与原版的混合系数。 | [条件神经过程 · ICML 2018](https://proceedings.mlr.press/v80/garnelo18a.html) 提供从可见样本构建练习的类比 |
| [Sign-Off · 普通微调](../methods/t-Sign-Off.md) | 训练对照 | 不添加方向监督。 | 本地方向约束 · [Urbut 等](https://www.nature.com/articles/s41588-018-0268-8) 为相关工作 |
| [UV-Off · 普通微调](../methods/t-UV-Off.md) | 训练对照 | 不引入额外约束。 | 本地互补结构训练损失 · [PerturBench · NeurIPS 2025](https://proceedings.neurips.cc/paper_files/paper/2025/hash/8aee537279a66ced96319dfca3c00002-Abstract-Datasets_and_Benchmarks_Track.html) |
| [Off_All · 验证规则](../methods/sel-Off_All.md) | 验证诊断 | 按所有可见非对照条件的均方误差选轮。复用 Off 的同一微调轨迹。 | 本地选轮诊断 · [PerturBench · NeurIPS 2025](https://proceedings.neurips.cc/paper_files/paper/2025/hash/8aee537279a66ced96319dfca3c00002-Abstract-Datasets_and_Benchmarks_Track.html) |
| [Off_Pool · 验证规则](../methods/sel-Off_Pool.md) | 验证诊断 | 先对可见单靶的误差在批次间平均，再计算均方。复用 Off 的同一微调轨迹。 | 本地选轮诊断 · [PerturBench · NeurIPS 2025](https://proceedings.neurips.cc/paper_files/paper/2025/hash/8aee537279a66ced96319dfca3c00002-Abstract-Datasets_and_Benchmarks_Track.html) |
| [Off_Single · 验证规则](../methods/sel-Off_Single.md) | 验证诊断 | 只按可见单靶的批次内均方误差选轮。复用 Off 的同一微调轨迹。 | 本地选轮诊断 · [PerturBench · NeurIPS 2025](https://proceedings.neurips.cc/paper_files/paper/2025/hash/8aee537279a66ced96319dfca3c00002-Abstract-Datasets_and_Benchmarks_Track.html) |
| [Off_Count · 验证规则](../methods/sel-Off_Count.md) | 验证诊断 | 按可见验证单靶的细胞数加权合并批次误差。复用 Off 的同一微调轨迹。 | 本地选轮诊断 · [PerturBench · NeurIPS 2025](https://proceedings.neurips.cc/paper_files/paper/2025/hash/8aee537279a66ced96319dfca3c00002-Abstract-Datasets_and_Benchmarks_Track.html) |
| [Off_Center · 验证规则](../methods/sel-Off_Center.md) | 验证诊断 | 先去掉跨靶点共同误差，再计算均方。复用 Off 的同一微调轨迹。 | 本地选轮诊断 · [PerturBench · NeurIPS 2025](https://proceedings.neurips.cc/paper_files/paper/2025/hash/8aee537279a66ced96319dfca3c00002-Abstract-Datasets_and_Benchmarks_Track.html) |
