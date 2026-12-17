# 哪些配置改了 LatentAdditive 的主干？

> 本页保存旧版实验记录。[查看当前主干实验](../README.md#ranking)。

[首页评分](../README.md#ranking) · [全部配置](README.md) · [模型流程](latent-additive.md#changes) · [分数与曲线](../gallery/README.md) · [历史代码](../training/source/README.md#positions)

**首页 97 行中，只有 Depth 和 Guide 把真实标签接进了主干。** 两者共用一种新增的线性投影设计。预测时只有 Depth 仍使用真实附加标签。另有两行使用打乱的输入做对照。现有评分中没有改写两个编码器或解码器内部层的配置。

<a id="projection"></a>

## 新增的线性投影

原版把表达特征 `z` 与扰动特征 `u` 逐维相加，再交给解码器。新增分支把额外输入 `which` 乘以可训练矩阵 `W`，在第 ③ 步将 `z + u` 改为 `z + u + which @ W`。两个编码器和解码器仍参与训练和预测。

**GSE90063 零测**。下表只比较相同的 12 个还原方向和种子 42、314、2718。差值由未取整分数计算，曲线链接指向同一例 Stat3、种子 42。

| 配置 | 训练时额外输入 | 验证与预测时 | ATE-Pearson ↑ | 相对同组原版 | 训练记录 |
| --- | --- | --- | ---: | ---: | --- |
| [GuideShuffle（负对照）](label-GuideShuffle.md) | 打乱的引导编号 | 置零 | 0.671044 | +0.000885 | [曲线](../gallery/plots/label-GuideShuffle.png) |
| [Base](label-Base.md) | 无 | 无 | 0.670159 | 参照 | [曲线](../gallery/plots/label-Base.png) |
| [Guide](label-Guide.md) | 真实引导编号 | 置零 | 0.669957 | -0.000202 | [曲线](../gallery/plots/label-Guide.png) |
| [DepthShuffle（负对照）](label-DepthShuffle.md) | 打乱的对照深度 | 保留打乱输入 | 0.669457 | -0.000703 | [曲线](../gallery/plots/label-DepthShuffle.png) |
| [Depth](label-Depth.md) | 真实对照深度 | 保留真实输入 | 0.668221 | -0.001938 | [曲线](../gallery/plots/label-Depth.png) |

**两个真实输入的平均分都低于同组原版。** GuideShuffle 的正差值来自负对照，不能用来证明引导编号有帮助。六种子原版 0.674956 用于另一组比较。

核对 [WithInfo、inputs 和 grouped](../training/source/s2-label_data.md) 及 [保存权重的代码](../training/source/s2-label_train.md) 后，对照了本地 432 份选中权重、输入指纹和训练记录。深度投影矩阵为 1 × 32，引导编号投影矩阵为 7、9 或 10 行，每行 32 列。所有投影矩阵均有非零权重。

- 深度及其对照共 288 份，覆盖两个数据集的零测和全测。代入各折保存的输入，每份都有非零投影。
- 引导编号及其对照共 144 份，覆盖 GSE90063 的零测和全测。验证与预测将输入置零，投影项恒为零。训练过程中仍可影响主干权重。

<a id="gate"></a>

## 门控网络与原版预测的关系

[门控代码](../training/source/s3-gate.md)把多种效应估计当作候选，逐基因分配权重。门控有自己的参数，未插入原网络的编码、相加或解码步骤。

| 例子 | 最后怎样得到分数对应的预测 | 能否算主干加模块 |
| --- | --- | --- |
| [G80-NoTeacher](t-G80-NoTeacher.md)、[G400-NoTeacher](t-G400-NoTeacher.md) | 单独用四种观测候选，不需要原版或辅助网络的预测。仍用可见单靶监督训练。 | 否，独立模型 |
| [G80-Joint](t-G80-Joint.md) 等其余单独门控 | 另有两项候选来自[单独训练的辅助网络](../training/source/s2-proxy_teacher.md)，其结构沿用原版。门控独立给出最终结果。 | 否，辅助预测参与候选 |
| [G80H-NoTeacher](t-G80H-NoTeacher.md)、[G80V-NoTeacher](t-G80V-NoTeacher.md) | H 取原版和门控预测的平均。V 用验证集决定比例，某一方的权重可为零。 | 否，在输出后融合 |
| [TransferAux](t-TransferAux.md) | 保留原版预测均值，用辅助网络给出靶点偏差。 | 否，在输出后融合 |

仅从四种候选所需的观测统计量和保存的门控参数重算 GSE90063 零测，没有读取原版或辅助网络的预测。两项各 72 次，重算均分为 **G80-NoTeacher 0.717740**、**G400-NoTeacher 0.716985**，逐次 Pearson 与记录的最大绝对差小于 0.000000004。这个检查验证了两者可以独立预测，不能把分差归因于改造原版网络。

<a id="scope"></a>

## 统计范围与判定规则

沿每一行的训练和预测代码，核对新增运算是否接在 LatentAdditive 输入与解码器输出之间。改变损失、继续训练原权重和选取不同轮次都可能改变分数，但这些做法保留了原有网络结构。

| 类型 | 首页 | 含[其他读出与选轮](../results/readouts.md) | 代码或例子 |
| --- | ---: | ---: | --- |
| 主干内新增投影，真实输入 | 2 | 2 | [Depth](label-Depth.md)、[Guide](label-Guide.md) |
| 同一投影的打乱对照 | 2 | 2 | [DepthShuffle](label-DepthShuffle.md)、[GuideShuffle](label-GuideShuffle.md) |
| 调整训练，结构不变 | 62 | 64 | [损失约束](../training/source/s2-support_train.md)、[梯度投影](../training/source/s2-project_train.md)、[微调](t-Off.md) |
| 门控单独预测 | 14 | 14 | [无辅助候选](t-G80-NoTeacher.md)、[有辅助候选](t-G80-Joint.md) |
| 输出后融合 | 15 | 29 | [等权融合](t-G80H-NoTeacher.md)、[验证定权](t-G80V-NoTeacher.md)、[替换偏差](t-TransferAux.md) |
| 仅改变验证选轮 | 0 | 10 | [Off_Center](sel-Off_Center.md) |
| 原版参照 | 2 | 2 | [六种子](t-Base.md)、[三种子](label-Base.md) |
| **合计** | **97** | **123** | [逐行判定及理由](../data/locations.csv) |

统计单位为展示行。同一次训练可以有多个读出，打乱对照也不单算成新的模型设计。

## 另存的主干改法

[PairComplex](../training/paired_features.py) 把配对特征投影加到表达编码器的第一层输出。[MLoRE](../training/source/s8-MLoRE-adapters.md)、[Wukong](../training/source/s8-Wukong-adapters.md)、[DCDA](../training/source/s6-graph.md) 等把分支接在扰动编码器之后、逐维相加之前。这些改法有代码，未计入本页评分行数。[逐项查看代码与出处](../training/source/README.md#positions)

## 复核条件

[分数与日志核对](../training/README.md)可使用仓库内的记录。以下两项额外核验需要原始实验目录，仓库没有附带全部权重与输入。只读取保存的结果，不启动训练。

- [投影权重检查](../scripts/check_projections.py) 需要 NumPy、PyTorch 和含 `label_data.py`、`labels/` 的本地实验目录。
- [门控独立重算](../scripts/check_no_teacher.py) 需要 NumPy、含 `inputs/`、`records/`、`extended/` 的本地门控目录和逐折实测效应目录。
