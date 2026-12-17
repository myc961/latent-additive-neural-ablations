# LatentAdditive 的两路输入与单靶预测

> 本页保存原版结构与早期分类。[查看新增分支接入位置及开关核验](../inside/design.md)。

[首页总表](../README.md#ranking) · [组内原版](t-Base.md) · [本地实现摘录](../training/source/README.md) · [论文页面](https://proceedings.neurips.cc/paper_files/paper/2025/hash/8aee537279a66ced96319dfca3c00002-Abstract-Datasets_and_Benchmarks_Track.html)

![作者海报中的 Latent Additive。上路编码对照表达和协变量，下路编码扰动标签，潜在特征相加后解码。](../gallery/latent-additive-author-panel.png)

图源为 Yan Wu 等的 [NeurIPS 2025 作者海报](https://neurips.cc/media/neurips-2025/Slides/121669.pdf) 中栏「Baseline models」左图，标题为 Latent Additive。模型定义见 [PerturBench 论文第 5 页](https://openreview.net/attachment?id=PPPDuyiZaG&name=pdf#page=5)。 原图按局部摘引，保留原图中的文字和颜色。图中没有本项目新增的分支。

## 原论文的预测过程

| 图中位置 | 输入或操作 | 得到什么 |
| --- | --- | --- |
| 上路 | 从匹配协变量的对照细胞取得表达，用对照编码器提取特征 | 细胞的起始状态 |
| 下路 | 用扰动编码器读取要施加的扰动标签 | 扰动在共同潜在空间里的表示 |
| 加号 | 将两条向量在对应位置相加 | 扰动后的潜在表示 |
| 右侧 | 把相加的表示送入解码器 | 预测的扰动后基因表达谱 |

论文第 5 页给出三个关系，分别为 `z_ctrl = f_ctrl(x)`、`z_pert = f_pert(p)`、`x′ = f_dec(z_ctrl + z_pert)`。这三个函数都是多层感知机。论文简式省略了协变量，海报上路标出 Covariates。本项目把捕获批次提供给对照编码器及解码器。

## 本项目示例 · GSE90063 第 1 组 · Stat3 零测

这一组由 Nfkb1、Stat1、Stat3 组成。组内原版只使用这三个扰动标签。该折有 4,435 个训练细胞、929 个验证细胞和 355 个目标单靶测试细胞。

| 阶段 | 一次输入或操作 | 维度和可见范围 |
| --- | --- | --- |
| 训练 | 为可见训练细胞抽取同一批次的对照，使用该训练细胞的扰动标签，预测其表达 | 训练和验证中的 Stat3 单靶细胞都是 0 个。组合里可以含 Stat3 |
| 对照编码 | 拼接归一化并取对数的对照表达和批次独热向量 | 2,000 个基因 + 7 个批次位置 → 32 维 |
| 扰动编码 | 组合标签将对应的多个位置置 1。预测单独的 Stat3 时只将 Stat3 位置置 1 | 3 个扰动位置 → 32 维 |
| 合并与解码 | 两路逐维相加，再拼接 7 维批次输入解码器 | 32 维 + 32 维逐项相加仍为 32 维。解码器输入 39 维，输出 2,000 维 |
| 换算效应 | 各批次内对预测表达取均值，再减去训练对照均值。按该批次目标测试细胞数加权 | 得到一条含 2,000 个预测效应的向量 |
| 评分 | 用 355 个隐藏的 Stat3 测试细胞构造实测效应。对相同的基因逐项比较 | 一次拟合得到一组分数。首页汇总了 12 个恢复方向和相应训练种子 |

图里的加号发生在**模型内部的潜在空间**。输出后减去对照均值发生在**评分前的基因表达空间**。原版可以从含 Stat3 的组合学习标签表示，前向计算没有直接执行 `ABC − BC`。[划分计数](../data/triplets.csv) · [评分公式](../protocol/README.md) · [一个预测样例和同次损失](../gallery/plots/t-Base.png)

<a id="changes"></a>

## 改动接在哪里

[查看 123 行的判定依据](module-audit.md) · [按方法逐一核对](README.md) · [历史代码分支](../training/source/README.md#positions)

**① 两路输入 → ② 两个 MLP 分别提取特征 → ③ 特征逐维相加 → ④ MLP 解码 → ⑤ 扰动后的基因表达**

步骤 ⑤ 输出基因表达。评分前还要减去匹配的对照表达，得到预测效应。表里的“⑤后”指对预测效应再做处理。训练损失和验证选轮单列，便于区分推理过程和训练过程。

| 标签 | 主干加改模块？ | 对应位置 | 代表配置与做法 |
| --- | --- | --- | --- |
| 原版参照 | 原版 | ① 至 ⑤ | [Base](t-Base.md) 使用原来的两路编码、相加和解码。[标签实验参照](label-Base.md) 使用其中三个种子。 |
| ①＋③ 协变量 | **是·新增投影** | 增加输入，在相加处接入 | [Depth](label-Depth.md) 在训练和预测时加入深度投影。[Guide](label-Guide.md) 只在训练时加入引导编号投影。两者各有一个打乱对照。[实现](../training/source/s2-label_data.md) |
| 训练·参照约束 | 否 | 预测后的训练损失 | [Support](t-Support.md) 约束预测靠近可见搭档的均值。[ByBatch](t-ByBatch.md) 按捕获批次分别计算再平均。[实现](../training/source/s2-support_train.md) |
| 训练·差值、换靶或均值约束 | 否 | 预测后的训练损失 | [Fix](t-Fix.md) 约束目标和搭档的预测差。[MeanEdge](t-MeanEdge.md) 同时约束共同均值和换靶差值。[实现](../training/source/s2-edge_train.md) |
| 训练·方向或幅度、组合或一致性约束 | 否 | 预测后的训练损失 | [Sign-Evidence](t-Sign-Evidence.md) 约束效应方向。[UV-Complement](t-UV-Complement.md) 比较互补配对。[C](t-C.md) 检查组合背景一致性。 |
| 训练·梯度投影 | 否 | 反向传播 | [ProjectBoth](t-ProjectBoth.md) 对双靶和三靶的冲突梯度做投影。[实现](../training/source/s2-project_train.md) |
| 训练·微调 | 否 | 参数更新 | [Off](t-Off.md) 沿用重建目标继续更新，验证时允许保留初始权重。 |
| 验证选轮 | 否 | 选择已有权重 | [Off_Center](sel-Off_Center.md) 改变计算验证误差的方式，训练轨迹复用。 |
| ⑤后 等权融合 | 否 | 原版和门控各占一半 | [G80H-NoTeacher](t-G80H-NoTeacher.md) 沿用独立门控的训练记录，再与原版效应等权平均。 |
| ⑤后 验证定权 | 否 | 依据验证结果融合 | [G80V-NoTeacher](t-G80V-NoTeacher.md) 在可见验证数据上估计混合比例。 |
| ⑤后 辅助融合 | 否 | 保留均值并替换偏差 | [TransferAux](t-TransferAux.md) 保留主干均值，用辅助网络估计各靶点偏离均值的部分。 |
| 独立门控 | 否 | 单独预测效应 | [G80-NoTeacher](t-G80-NoTeacher.md) 从四种观测候选中逐基因分配权重，最终输出不含原版预测。 |

NoTeacher 去掉两种含辅助网络预测的候选。门控训练仍用可见单靶的实测效应计算误差，零测时隐藏的目标单靶只用于最终评分。[门控训练实现](../training/source/s3-gate.md) · [各配置的改动位置](README.md) · [输出与选轮](../results/readouts.md)

<a id="encoders"></a>

## 两路特征提取的代码位置

以下为历史代码，未纳入当前组内评分。插入分支后都保留了原来的两路编码与解码。

| 代码 | 主干加改模块？ | 改动位置 | 和主干如何连接 |
| --- | --- | --- | --- |
| [PairComplex、PairSym、PairFree、PairDiff、PairFlip](../training/paired_features.py) | 是·仅代码 | ② 对照表达 MLP 第一层 | 保留首层，先将配对投影加到首层输出，再接回表达编码器的后续层。 |
| [MLoRE](../training/source/s8-MLoRE-adapters.md) | 是·仅代码 | ② 扰动 MLP 输出，③ 相加前 | 在扰动表示上加入低秩专家的修正。 |
| [Wukong](../training/source/s8-Wukong-adapters.md) | 是·仅代码 | ② 扰动 MLP 输出，③ 相加前 | 成对交互投影加到扰动表示。若标签只有一个非零分量，成对乘积为零，原始 Wukong 适配分支的直接增量也为零。 |
| [DCDA](../training/source/s6-graph.md)、[CDS](../training/source/s7-adapters.md) | 是·仅代码 | ② 扰动 MLP 输出，③ 相加前 | 分别从图结构和注意力分支提供修正。 |

这些实现保留原来的逐维相加和 MLP 解码。[其他代码和论文出处](../training/source/README.md#positions)
