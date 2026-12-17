# 旧榜前 20 项怎么接进 LatentAdditive

[主干微调排名](../README.md#ranking) · [从第一轮一起训练](follow.md#score) · [主干证据](paths.md) · [原版与改动图](design.md) · [历史榜单](https://github.com/myc961/latent-additive-neural-ablations/blob/9e96495e6906b113d3de3482a1909469ef82bc25/README.md#ranking)

**改动位置统一在第 ② 步之后、第 ③ 步之前。** 原表达编码器和扰动编码器先提取特征。新增分支只改动单靶的 32 维扰动特征。随后按原版相加，由原版解码器预测 2,000 个基因的表达。原有两个编码器和解码器都参与联合训练。

旧榜第 1、2 项原来可以独立预测，这次只借用四条候选路径。第 3–20 项原来把参照或差值放在损失中，这次将相应信息送到原模型内部。原榜顺序只用于追溯来源。点旧名查看原记录，点新名查看实际代码、改动和曲线。

**最后一列** 用合并六种子逐方向配对，列出从第一轮接入相对同组原版的 ATE-Pearson 变化。原版为 0.676393。第 1、2 项在微调中分别可选到 80 和 400 步，从第一轮训练时只有一种 PathGate。这里列 20 个来源，只计 19 种接法。

| 旧序 | 旧方法 | 原来做什么 | 主干改造 | 新分支怎么作用 | 新增参数 | 联合 Δr |
| --- | --- | --- | --- | --- | ---: | ---: |
| 1 | [G80-NoTeacher](https://github.com/myc961/latent-additive-neural-ablations/blob/9e96495e6906b113d3de3482a1909469ef82bc25/methods/t-G80-NoTeacher.md) | 独立预测 | [PathGate80](methods/PathGate80.md) | [路径门控](design.md#gate)。在 4 条路径编码后，用共享的 96→16→1 小网络分配路径权重，投影到扰动向量。 | 2,592 | +0.012765 |
| 2 | [G400-NoTeacher](https://github.com/myc961/latent-additive-neural-ablations/blob/9e96495e6906b113d3de3482a1909469ef82bc25/methods/t-G400-NoTeacher.md) | 独立预测 | [PathGate400](methods/PathGate400.md) | [路径门控](design.md#gate)。复用 PathGate80 的前 80 步，允许验证集从后续步骤选点，最多 400 步。 | 2,592 | 与第 1 项共用 |
| 3 | [ByBatch](https://github.com/myc961/latent-additive-neural-ablations/blob/9e96495e6906b113d3de3482a1909469ef82bc25/methods/t-ByBatch.md) | 参照损失 | [ByBatch](methods/ByBatch.md) | [搭档参照](design.md#reference)。各捕获批次分别取可见搭档单靶相对同批对照的平均变化。把对应批次的向量送回共享表达编码器。 | 1,024 | +0.012345 |
| 4 | [Precision](https://github.com/myc961/latent-additive-neural-ablations/blob/9e96495e6906b113d3de3482a1909469ef82bc25/methods/t-Precision.md) | 参照损失 | [Precision](methods/Precision.md) | [搭档参照](design.md#reference)。隐藏目标有两个可见搭档，按训练均值的噪声和信号估计调整两者比例。可见单靶练习只剩一个可用搭档。 | 1,024 | +0.012953 |
| 5 | [Individual](https://github.com/myc961/latent-additive-neural-ablations/blob/9e96495e6906b113d3de3482a1909469ef82bc25/methods/t-Individual.md) | 参照损失 | [Individual](methods/Individual.md) | [基因权重](design.md#blocks)。每个基因单独计算信号和噪声，得到 2,000 个强度后逐位修正参照。 | 1,024 | +0.013775 |
| 6 | [NullFlip](https://github.com/myc961/latent-additive-neural-ablations/blob/9e96495e6906b113d3de3482a1909469ef82bc25/methods/t-NullFlip.md) | 差值损失 | [NullFlip](methods/NullFlip.md) | [差值参照](design.md#relative)。把 NullFix 的差值向量反号，保留校正后的权重及潜空间搭档项。 | 1,024 | +0.010575 |
| 7 | [Null0](https://github.com/myc961/latent-additive-neural-ablations/blob/9e96495e6906b113d3de3482a1909469ef82bc25/methods/t-Null0.md) | 差值损失 | [Null0](methods/Null0.md) | [差值参照](design.md#relative)。参照和搭档系数都取零，只使用当前靶点潜特征的负向残差。仍有可训练的 32×32 投影。 | 1,024 | +0.012241 |
| 8 | [Always](https://github.com/myc961/latent-additive-neural-ablations/blob/9e96495e6906b113d3de3482a1909469ef82bc25/methods/t-Always.md) | 参照损失 | [Always](methods/Always.md) | [搭档参照](design.md#reference)。对可见搭档的平均效应使用固定强度 1，经共享编码器转换后减去当前扰动的潜在特征。 | 1,024 | +0.012980 |
| 9 | [NullFix](https://github.com/myc961/latent-additive-neural-ablations/blob/9e96495e6906b113d3de3482a1909469ef82bc25/methods/t-NullFix.md) | 差值损失 | [NullFix](methods/NullFix.md) | [差值参照](design.md#relative)。用两个路径的共同噪声修正路径一致性权重，将加权差值和其他标签的潜在特征带入分支。 | 1,024 | +0.010372 |
| 10 | [Support](https://github.com/myc961/latent-additive-neural-ablations/blob/9e96495e6906b113d3de3482a1909469ef82bc25/methods/t-Support.md) | 参照损失 | [Support](methods/Support.md) | [搭档参照](design.md#reference)。利用训练均值的噪声和两个可见单靶差异估计一个全局强度，批次等权构造搭档参照。 | 1,024 | +0.012953 |
| 11 | [Flat](https://github.com/myc961/latent-additive-neural-ablations/blob/9e96495e6906b113d3de3482a1909469ef82bc25/methods/t-Flat.md) | 参照损失 | [Flat](methods/Flat.md) | [基因权重](design.md#blocks)。先按表达水平分组估权，再把这些强度取平均，所有基因共用一个值。 | 1,024 | +0.015330 |
| 12 | [Permute](https://github.com/myc961/latent-additive-neural-ablations/blob/9e96495e6906b113d3de3482a1909469ef82bc25/methods/t-Permute.md) | 参照损失 | [Permute](methods/Permute.md) | [基因权重](design.md#blocks)。保留 Decile 的权重分布，用由还原方向固定的置换打乱权重和基因的对应关系。 | 1,024 | +0.014405 |
| 13 | [LeaveOne](https://github.com/myc961/latent-additive-neural-ablations/blob/9e96495e6906b113d3de3482a1909469ef82bc25/methods/t-LeaveOne.md) | 参照损失 | [LeaveOne](methods/LeaveOne.md) | [基因权重](design.md#blocks)。仍按对照表达量分组，给每个基因估权时从本组信号、噪声的总和中扣除该基因。 | 1,024 | +0.013314 |
| 14 | [Decile](https://github.com/myc961/latent-additive-neural-ablations/blob/9e96495e6906b113d3de3482a1909469ef82bc25/methods/t-Decile.md) | 参照损失 | [Decile](methods/Decile.md) | [基因权重](design.md#blocks)。根据训练对照均值排序，把 2,000 个基因分成 10 组，每组 200 个基因，共享信号和噪声估计。 | 1,024 | +0.012310 |
| 15 | [Random](https://github.com/myc961/latent-additive-neural-ablations/blob/9e96495e6906b113d3de3482a1909469ef82bc25/methods/t-Random.md) | 参照损失 | [Random](methods/Random.md) | [基因权重](design.md#blocks)。置换基因后分成相同大小的 10 组，重新计算每一组的强度。 | 1,024 | +0.013089 |
| 16 | [Half](https://github.com/myc961/latent-additive-neural-ablations/blob/9e96495e6906b113d3de3482a1909469ef82bc25/methods/t-Half.md) | 参照损失 | [Half](methods/Half.md) | [搭档参照](design.md#reference)。用半强度的可见搭档均值构造参照，当前靶点的潜在项也乘 0.5。 | 1,024 | +0.012152 |
| 17 | [NullPath](https://github.com/myc961/latent-additive-neural-ablations/blob/9e96495e6906b113d3de3482a1909469ef82bc25/methods/t-NullPath.md) | 差值损失 | [NullPath](methods/NullPath.md) | [差值参照](design.md#relative)。用两条差分路径的内积和平方范数估计一致性权重，不扣除共享的噪声。 | 1,024 | +0.001905 |
| 18 | [Flip](https://github.com/myc961/latent-additive-neural-ablations/blob/9e96495e6906b113d3de3482a1909469ef82bc25/methods/t-Flip.md) | 差值损失 | [Flip](methods/Flip.md) | [差值参照](design.md#relative)。保留完整的潜在搭档项，把校正差分反向送入共享表达编码器。 | 1,024 | −0.010314 |
| 19 | [Tie](https://github.com/myc961/latent-additive-neural-ablations/blob/9e96495e6906b113d3de3482a1909469ef82bc25/methods/t-Tie.md) | 差值损失 | [Tie](methods/Tie.md) | [差值参照](design.md#relative)。差分向量为零，只对另外两个标签的平均潜在特征与当前标签的潜在特征做差。 | 1,024 | −0.012965 |
| 20 | [Swap](https://github.com/myc961/latent-additive-neural-ablations/blob/9e96495e6906b113d3de3482a1909469ef82bc25/methods/t-Swap.md) | 差值损失 | [Swap](methods/Swap.md) | [差值参照](design.md#relative)。比较 AB 与 AC 的差和 B 与 C 的差，按两者的一致程度估计强度，差值编码后加上潜在搭档项。 | 1,024 | −0.011583 |

[映射表 CSV](data/mapping.csv) · [联合训练分数](follow.md#score) · [开启和关闭分支的记录](paths.md) · [微调和联合训练的不同对照](protocol.md)

## 原来已接入主干的项目

原榜另有两种输入改动与各自的打乱对照，共四项。它们把额外输入映射到潜空间，在第 ③ 步加入。保留原来的三种子记录，未重复训练。[查看原分数与同组原版](../README.md#retained-inputs)

| 旧序 | 配置 | 用途 | 额外输入 | 预测阶段 |
| --- | --- | --- | --- | --- |
| 92 | [GuideShuffle](../methods/label-GuideShuffle.md) | 打乱对照 | 引导编号 | 训练时提供，预测时关闭该输入 |
| 95 | [Guide](../methods/label-Guide.md) | 输入改动 | 引导编号 | 训练时提供，预测时关闭该输入 |
| 96 | [DepthShuffle](../methods/label-DepthShuffle.md) | 打乱对照 | 对照测序深度 | 参与预测 |
| 97 | [Depth](../methods/label-Depth.md) | 输入改动 | 对照测序深度 | 参与预测 |

其余旧方法仍可从历史版本追溯。原有独立预测和输出融合的分数仅供查阅，不作为主干模块成绩。
