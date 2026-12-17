# LatentAdditive 的两路输入与单靶预测

[首页总表](../README.md#ranking) · [原版 All](x-All.md) · [本地训练与预测实现](../training/source/s4-train.md) · [论文页面](https://proceedings.neurips.cc/paper_files/paper/2025/hash/8aee537279a66ced96319dfca3c00002-Abstract-Datasets_and_Benchmarks_Track.html)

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

这一组由 Nfkb1、Stat1、Stat3 组成。下表采用扩展训练原版 All 的设置。其他数据集或训练范围的标签数可以不同。

| 阶段 | 一次输入或操作 | 维度和可见范围 |
| --- | --- | --- |
| 训练 | 为可见训练细胞抽取同一批次的对照，使用该训练细胞的扰动标签，预测其表达 | 训练和验证中的 Stat3 单靶细胞都是 0 个。组合里可以含 Stat3 |
| 对照编码 | 拼接归一化并取对数的对照表达和批次独热向量 | 2,000 个基因 + 7 个批次位置 → 32 维 |
| 扰动编码 | 组合标签将对应的多个位置置 1。预测单独的 Stat3 时只将 Stat3 位置置 1 | 24 个扰动位置 → 32 维 |
| 合并与解码 | 两路逐维相加，再拼接 7 维批次输入解码器 | 32 维 + 32 维逐项相加仍为 32 维。解码器输入 39 维，输出 2,000 维 |
| 换算效应 | 各批次内对预测表达取均值，再减去训练对照均值。按该批次目标测试细胞数加权 | 得到一条含 2,000 个预测效应的向量 |
| 评分 | 用 355 个隐藏的 Stat3 测试细胞构造实测效应。对相同的基因逐项比较 | 一次拟合得到一组分数。首页汇总了 12 个恢复方向和相应训练种子 |

图里的加号发生在**模型内部的潜在空间**。输出后减去对照均值发生在**评分前的基因表达空间**。原版可以从含 Stat3 的组合学习标签表示，前向计算没有直接执行 `ABC − BC`。[划分计数](../data/expanded.csv) · [归一化过程](../training/source/s4-matrices.md) · [一个预测样例和同次损失](../gallery/plots/x-All.png)

## 三条改动各接在哪里

| 单独改动 | 接入位置 | 保持不变的流程 |
| --- | --- | --- |
| [MLoRE](../results/ablation.md) | 在扰动编码结果上加专家分支的输出。改版按训练细胞数调整贡献 | 对照编码、两路相加、解码 |
| [Wukong](../results/ablation.md) | 在扰动编码结果上加组合交互特征。改版用共享向量表示交互 | 对照编码、两路相加、解码 |
| [配对表达特征](../training/paired_features.py) | 在对照编码器第一层线性输出处加入 128 维的配对特征，继续通过原编码器 | 扰动编码、两路相加、解码 |

MLoRE 和 Wukong 的插入点见 [estimate 和 queries](../training/source/s9-adapters.md)。配对表达特征使用训练集构造同背景的两路表达摘要，并在编码器内部提取特征。三者各自与同范围原版比较。

[表达特征提取的独立对照和曲线](../results/features.md)
