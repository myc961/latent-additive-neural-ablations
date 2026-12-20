# LatentAdditive · GSE90063 单靶零测

<a id="byloss"></a>

## 同批次约束 · GSE90063 零测

[完整三指标](byloss/README.md) · [逐靶结果与曲线](byloss/plots/README.md) · [37 页损失曲线](byloss/curves.pdf) · [Excel](byloss/scores.xlsx) · [方法与复算](byloss/protocol.md) · [此前 29 个配置](byloss/earlier/README.md) · [历史 ATE-Pearson 排名](#ranking)

**小样本方向三项均值最好的组合是 A1＋约束。** 按三靶条件训练细胞少于 50 个筛选，第 2、3、4 组各有 35、30、29 个，合计 9 个还原方向。全部 12 个方向也计入第 1 组的 157 个三靶训练细胞。每个方向等权汇总 6 个种子。

① 对照与扰动输入 → ② 双路编码 → ③ 潜空间相加 → ④ 原 MLP 解码 → ⑤ 表达预测。⑥ 为训练损失。蓝色标记本轮加约束的配置。点击方法名查看接入位置及配对结果。

按小样本 **Cosine logFC ↑** 排序。差值以同一范围内未微调的原版为参照。最后一列把约束与同一起点、同预算的普通微调单独比较。

| 方法或对照 | 改动位置 | 小样本 9 方向 | 较原版 | 全部 12 方向 | 较原版 | 小样本取舍与依据 |
|---|---|---:|---:|---:|---:|---|
| 🟦 [A1＋约束](byloss/methods/A1.md) | ②→③、⑥ | 0.730252 | +0.012498 | 0.729074 | +0.015573 | 较普通微调 +0.005839，8/9 方向提高 |
| 🟦 [A1-2＋约束](byloss/methods/A1-2.md) | ②→③、⑥ | 0.729930 | +0.012176 | 0.729198 | +0.015697 | 较普通微调 +0.005743，8/9 方向提高 |
| 🟦 [原版＋约束](byloss/methods/Base.md) | ⑥ | 0.729180 | +0.011427 | 0.727772 | +0.014271 | 较普通微调 +0.011175，8/9 方向提高 |
| [A1 普通微调](byloss/methods/A1.md) | ②→③、普通微调 | 0.724413 | +0.006660 | 0.718120 | +0.004619 | 同预算对照 |
| [A1-2 普通微调](byloss/methods/A1-2.md) | ②→③、普通微调 | 0.724187 | +0.006434 | 0.718757 | +0.005257 | 同预算对照 |
| [A1 起点](byloss/methods/A1.md) | ②→③ | 0.723863 | +0.006110 | 0.717660 | +0.004159 | 编码改造起点 |
| [A1-2 起点](byloss/methods/A1-2.md) | ②→③ | 0.723575 | +0.005822 | 0.718268 | +0.004767 | 编码改造起点 |
| [原版 普通微调](byloss/methods/Base.md) | 普通微调 | 0.718005 | +0.000252 | 0.713745 | +0.000244 | 同预算对照 |
| [原版 LatentAdditive](byloss/methods/Base.md) | 原版 | 0.717754 | 参照 | 0.713501 | 参照 | 未微调参照 |

**约束贡献了大部分增益。** 在小样本方向，原版加约束比原版普通微调提高 0.011175。固定同一约束，A1 编码改造额外提高 0.001071。三个起点加约束后，第 2 组 [Nfkb1](byloss/plots/p2-Nfkb1.md) 的余弦都下降。第 1 组平均增益更大，现有结果支持小样本组受益，尚不能证明它对小样本更有效。

[![各方向和捕获批次的约束收益与编码器增量](byloss/plots/directions.png)](byloss/plots/README.md)

本轮只沿用 [ByBatch 的损失项](byloss/protocol.md)，没有叠加旧版的批次参照层。下面保留历史 **ATE-Pearson** 表，指标和部分种子不同。[同种子复算与历史组合](byloss/history.md)

---

[合并评分与取舍](#ranking) · [Wukong](https://github.com/myc961/latent-additive-neural-ablations/blob/45e69c1efba5d780c9c97c76a26473b342e7b6a6/methods/x-Wukong.md) · [MLoRE](https://github.com/myc961/latent-additive-neural-ablations/blob/45e69c1efba5d780c9c97c76a26473b342e7b6a6/methods/x-MLoRE.md) · [前 20 项改造](inside/mapping.md) · [联合训练](inside/follow.md#score) · [完整指标](inside/metrics.md) · [预测与损失曲线](inside/plots.md) · [原版流程图](#backbone) · [复算](inside/reproduce.md)

<a id="labels"></a>
<a id="retained-inputs"></a>
<a id="ranking"></a>

## GSE90063 零测 · 合并评分与取舍

**① 对照与扰动输入 → ② 两个 MLP 提取特征 → ③ 逐维相加 → ④ 原 MLP 解码 → ⑤ 扰动后基因表达**。⑥ 表示训练时额外计算的损失。

按 **ATE-Pearson** 从高到低排列。🟦 组内　🟩 扩展　🟨 标签。每行对 4 组三靶的 12 个方向等权平均。差值和上涨方向均对应该行的同组原版，按未取整值计算。微调行的差值包含继续训练和所用约束的影响，最后一列列出相同训练条件下加模块的增量。点击方法名查看对应实验。

| 方法或对照 | 改动位置 | 范围 × 种子 | ATE-Pearson ↑ | 同组原版 | 差值 | 上涨方向 | 取舍与理由 |
| --- | --- | --- | ---: | ---: | ---: | ---: | --- |
| 🟦 [ByBatch · 模块＋约束](inside/methods/ByBatch.md#tuning) | ②→③，⑥ 损失 | 组内微调 ×6 | 0.715765 | 0.674956 | +0.040809 | 12/12 | **微调** · 较同损失对照 +0.000786 |
| 🟦 [Always · 模块＋约束](inside/methods/Always.md#tuning) | ②→③，⑥ 损失 | 组内微调 ×6 | 0.715158 | 0.674956 | +0.040202 | 12/12 | **微调** · 较同损失对照 +0.001101 |
| 🟦 [Flat · 模块＋约束](inside/methods/Flat.md#tuning) | ②→③，⑥ 损失 | 组内微调 ×6 | 0.714817 | 0.674956 | +0.039861 | 12/12 | **微调** · 较同损失对照 +0.000932 |
| 🟦 [Support · 模块＋约束](inside/methods/Support.md#tuning) | ②→③，⑥ 损失 | 组内微调 ×6 | 0.714808 | 0.674956 | +0.039852 | 12/12 | **微调** · 较同损失对照 +0.000873 |
| 🟦 [Permute · 模块＋约束](inside/methods/Permute.md#tuning) | ②→③，⑥ 损失 | 组内微调 ×6 | 0.714804 | 0.674956 | +0.039848 | 12/12 | **微调** · 较同损失对照 +0.000944 |
| 🟦 [NullFlip · 模块＋约束](inside/methods/NullFlip.md#tuning) | ②→③，⑥ 损失 | 组内微调 ×6 | 0.714768 | 0.674956 | +0.039812 | 12/12 | **微调** · 较同损失对照 +0.000305 |
| 🟦 [Random · 模块＋约束](inside/methods/Random.md#tuning) | ②→③，⑥ 损失 | 组内微调 ×6 | 0.714722 | 0.674956 | +0.039766 | 12/12 | **微调** · 较同损失对照 +0.000909 |
| 🟦 [Precision · 模块＋约束](inside/methods/Precision.md#tuning) | ②→③，⑥ 损失 | 组内微调 ×6 | 0.714711 | 0.674956 | +0.039755 | 12/12 | **微调** · 较同损失对照 +0.000081 |
| 🟦 [LeaveOne · 模块＋约束](inside/methods/LeaveOne.md#tuning) | ②→③，⑥ 损失 | 组内微调 ×6 | 0.714687 | 0.674956 | +0.039732 | 12/12 | **微调** · 较同损失对照 +0.000829 |
| 🟦 [Decile · 模块＋约束](inside/methods/Decile.md#tuning) | ②→③，⑥ 损失 | 组内微调 ×6 | 0.714684 | 0.674956 | +0.039728 | 12/12 | **微调** · 较同损失对照 +0.000833 |
| 🟦 [Null0 · 模块＋约束](inside/methods/Null0.md#tuning) | ②→③，⑥ 损失 | 组内微调 ×6 | 0.714514 | 0.674956 | +0.039558 | 12/12 | **微调** · 较同损失对照 +0.000299 |
| 🟦 [Individual · 模块＋约束](inside/methods/Individual.md#tuning) | ②→③，⑥ 损失 | 组内微调 ×6 | 0.714490 | 0.674956 | +0.039535 | 12/12 | **微调** · 较同损失对照 −0.000057 |
| 🟦 [NullFix · 模块＋约束](inside/methods/NullFix.md#tuning) | ②→③，⑥ 损失 | 组内微调 ×6 | 0.714361 | 0.674956 | +0.039406 | 12/12 | **微调** · 较同损失对照 +0.000347 |
| 🟦 [Half · 模块＋约束](inside/methods/Half.md#tuning) | ②→③，⑥ 损失 | 组内微调 ×6 | 0.711346 | 0.674956 | +0.036390 | 12/12 | **微调** · 较同损失对照 +0.000050 |
| 🟦 [NullPath · 模块＋约束](inside/methods/NullPath.md#tuning) | ②→③，⑥ 损失 | 组内微调 ×6 | 0.710730 | 0.674956 | +0.035774 | 12/12 | **微调** · 较同损失对照 +0.000435 |
| 🟦 [Flip · 模块＋约束](inside/methods/Flip.md#tuning) | ②→③，⑥ 损失 | 组内微调 ×6 | 0.710714 | 0.674956 | +0.035758 | 12/12 | **微调** · 较同损失对照 +0.000586 |
| 🟦 [Tie · 模块＋约束](inside/methods/Tie.md#tuning) | ②→③，⑥ 损失 | 组内微调 ×6 | 0.710281 | 0.674956 | +0.035325 | 12/12 | **微调** · 较同损失对照 +0.000589 |
| 🟦 [Swap · 模块＋约束](inside/methods/Swap.md#tuning) | ②→③，⑥ 损失 | 组内微调 ×6 | 0.710271 | 0.674956 | +0.035315 | 12/12 | **微调** · 较同损失对照 +0.000589 |
| 🟩 [FMBPerm · 交互成员错位](https://github.com/myc961/latent-additive-neural-ablations/blob/45e69c1efba5d780c9c97c76a26473b342e7b6a6/methods/x-FMBPerm.md) | ② 扰动编码后，③ 前 | 扩展 ×3 | 0.705709 | 0.701750 | +0.003958 | 7/12 | **负对照** · 对 Wukong +0.000635，检验对应关系 |
| 🟩 [VecPerm2 · 向量错位 2](https://github.com/myc961/latent-additive-neural-ablations/blob/45e69c1efba5d780c9c97c76a26473b342e7b6a6/methods/x-VecPerm2.md) | ② 扰动编码后，③ 前 | 扩展 ×3 | 0.705363 | 0.701750 | +0.003612 | 8/12 | **负对照** · 对 Vector +0.003234，检验对应关系 |
| 🟩 [Wukong · 成对内积](https://github.com/myc961/latent-additive-neural-ablations/blob/45e69c1efba5d780c9c97c76a26473b342e7b6a6/methods/x-Wukong.md) | ② 扰动编码后，③ 前 | 扩展 ×3 | 0.705074 | 0.701750 | +0.003323 | 8/12 | **保留观察** · 对 FMBPerm -0.000635，配对贡献未证实 |
| 🟩 [MLoRE · 低秩专家](https://github.com/myc961/latent-additive-neural-ablations/blob/45e69c1efba5d780c9c97c76a26473b342e7b6a6/methods/x-MLoRE.md) | ② 扰动编码后，③ 前 | 扩展 ×3 | 0.704004 | 0.701750 | +0.002254 | 7/12 | **保留观察** · 较原版 2/3 个种子提升 |
| 🟩 [Wide · 共享向量扩宽](https://github.com/myc961/latent-additive-neural-ablations/blob/45e69c1efba5d780c9c97c76a26473b342e7b6a6/methods/x-Wide.md) | ② 扰动编码后，③ 前 | 扩展 ×3 | 0.703778 | 0.701750 | +0.002028 | 6/12 | **消融对照** · 对 Vector +0.001650 |
| 🟩 [CDS · 双路注意力](https://github.com/myc961/latent-additive-neural-ablations/blob/45e69c1efba5d780c9c97c76a26473b342e7b6a6/methods/x-CDS.md) | ② 扰动编码后，③ 前 | 扩展 ×3 | 0.703418 | 0.701750 | +0.001668 | 4/12 | **保留观察** · 较原版 2/3 个种子提升，R² 下降 |
| 🟩 [Self · 仅自环](https://github.com/myc961/latent-additive-neural-ablations/blob/45e69c1efba5d780c9c97c76a26473b342e7b6a6/methods/x-Self.md) | ② 扰动编码后，③ 前 | 扩展 ×3 | 0.702567 | 0.701750 | +0.000816 | 5/12 | **消融对照** · 对 DCDA +0.002715 |
| 🟩 [VecPerm1 · 向量错位 1](https://github.com/myc961/latent-additive-neural-ablations/blob/45e69c1efba5d780c9c97c76a26473b342e7b6a6/methods/x-VecPerm1.md) | ② 扰动编码后，③ 前 | 扩展 ×3 | 0.702429 | 0.701750 | +0.000678 | 7/12 | **负对照** · 对 Vector +0.000300，检验对应关系 |
| 🟩 [PrePR · 对照图注意力](https://github.com/myc961/latent-additive-neural-ablations/blob/45e69c1efba5d780c9c97c76a26473b342e7b6a6/methods/x-PrePR.md) | ② 扰动编码后，③ 前 | 扩展 ×3 | 0.702172 | 0.701750 | +0.000422 | 6/12 | **保留观察** · 1/3 种子上涨，方向或种子未过半 |
| 🟩 [Vector · Wukong 共享向量](https://github.com/myc961/latent-additive-neural-ablations/blob/45e69c1efba5d780c9c97c76a26473b342e7b6a6/methods/x-Vector.md) | ② 扰动编码后，③ 前 | 扩展 ×3 | 0.702128 | 0.701750 | +0.000378 | 6/12 | **保留观察** · 对 Wukong -0.002945，对三次错位均分 -0.000374 |
| 🟩 [All · 原版 LatentAdditive](https://github.com/myc961/latent-additive-neural-ablations/blob/45e69c1efba5d780c9c97c76a26473b342e7b6a6/methods/x-All.md) | 原版 | 扩展 ×3 | 0.701750 | 0.701750 | — | — | **参照** · 扩展标签，全部可见条件 |
| 🟩 [Member · 只用成员和](https://github.com/myc961/latent-additive-neural-ablations/blob/45e69c1efba5d780c9c97c76a26473b342e7b6a6/methods/x-Member.md) | ② 扰动编码后，③ 前 | 扩展 ×3 | 0.701401 | 0.701750 | −0.000349 | 6/12 | **消融对照** · 对 MLoRE -0.002603 |
| 🟩 [PairDiff · 仅用差值](https://github.com/myc961/latent-additive-neural-ablations/blob/45e69c1efba5d780c9c97c76a26473b342e7b6a6/methods/x-PairDiff.md) | ② 表达 MLP 首层 | 扩展 ×3 | 0.701380 | 0.701750 | −0.000370 | 5/12 | **消融对照** · 对 PairComplex +0.002468，检验输入或投影结构 |
| 🟩 [Fixed · 固定混合](https://github.com/myc961/latent-additive-neural-ablations/blob/45e69c1efba5d780c9c97c76a26473b342e7b6a6/methods/x-Fixed.md) | ② 扰动编码后，③ 前 | 扩展 ×3 | 0.701355 | 0.701750 | −0.000395 | 5/12 | **消融对照** · 对 Count +0.002897 |
| 🟩 [Shuffle · 图成员错位](https://github.com/myc961/latent-additive-neural-ablations/blob/45e69c1efba5d780c9c97c76a26473b342e7b6a6/methods/x-Shuffle.md) | ② 扰动编码后，③ 前 | 扩展 ×3 | 0.701210 | 0.701750 | −0.000541 | 7/12 | **负对照** · 对 DCDA +0.001358，检验对应关系 |
| 🟩 [PairFree · 自由实值投影](https://github.com/myc961/latent-additive-neural-ablations/blob/45e69c1efba5d780c9c97c76a26473b342e7b6a6/methods/x-PairFree.md) | ② 表达 MLP 首层 | 扩展 ×3 | 0.701046 | 0.701750 | −0.000704 | 5/12 | **消融对照** · 只减组合时较原版 +0.004742，3/3 个种子上涨，参数更多 |
| 🟩 [TabM · 共享集成](https://github.com/myc961/latent-additive-neural-ablations/blob/45e69c1efba5d780c9c97c76a26473b342e7b6a6/methods/x-TabM.md) | ② 扰动编码后，③ 前 | 扩展 ×3 | 0.700881 | 0.701750 | −0.000870 | 6/12 | **暂缓** · 均值未升，组3 Stat1 +0.008649 |
| 🟩 [PairFlip · 随机交换两侧](https://github.com/myc961/latent-additive-neural-ablations/blob/45e69c1efba5d780c9c97c76a26473b342e7b6a6/methods/x-PairFlip.md) | ② 表达 MLP 首层 | 扩展 ×3 | 0.700449 | 0.701750 | −0.001302 | 6/12 | **负对照** · 对 PairComplex +0.001536，检验对应关系 |
| 🟩 [PairSym · 对称实值投影](https://github.com/myc961/latent-additive-neural-ablations/blob/45e69c1efba5d780c9c97c76a26473b342e7b6a6/methods/x-PairSym.md) | ② 表达 MLP 首层 | 扩展 ×3 | 0.700028 | 0.701750 | −0.001722 | 5/12 | **消融对照** · 对 PairComplex +0.001115，检验输入或投影结构 |
| 🟩 [HeadAttn · 高频组合注意力](https://github.com/myc961/latent-additive-neural-ablations/blob/45e69c1efba5d780c9c97c76a26473b342e7b6a6/methods/x-HeadAttn.md) | ② 扰动编码后，③ 前 | 扩展 ×3 | 0.699946 | 0.701750 | −0.001804 | 5/12 | **暂缓** · 均值未升，组3 Spi1 +0.030722 |
| 🟩 [MHKRP · 多头乘积](https://github.com/myc961/latent-additive-neural-ablations/blob/45e69c1efba5d780c9c97c76a26473b342e7b6a6/methods/x-MHKRP.md) | ② 扰动编码后，③ 前 | 扩展 ×3 | 0.699944 | 0.701750 | −0.001806 | 7/12 | **暂缓** · 均值未升，组3 Nfkb1 +0.013520 |
| 🟩 [DCDA · 组合图](https://github.com/myc961/latent-additive-neural-ablations/blob/45e69c1efba5d780c9c97c76a26473b342e7b6a6/methods/x-DCDA.md) | ② 扰动编码后，③ 前 | 扩展 ×3 | 0.699852 | 0.701750 | −0.001899 | 5/12 | **暂缓** · 均值下降且低于仅自环，R² +0.007300 |
| 🟩 [VecPerm3 · 向量错位 3](https://github.com/myc961/latent-additive-neural-ablations/blob/45e69c1efba5d780c9c97c76a26473b342e7b6a6/methods/x-VecPerm3.md) | ② 扰动编码后，③ 前 | 扩展 ×3 | 0.699716 | 0.701750 | −0.002034 | 5/12 | **负对照** · 对 Vector -0.002412，检验对应关系 |
| 🟩 [CODEX · 共享干预网络](https://github.com/myc961/latent-additive-neural-ablations/blob/45e69c1efba5d780c9c97c76a26473b342e7b6a6/methods/x-CODEX.md) | ② 两路交互，③ 前 | 扩展 ×3 | 0.699267 | 0.701750 | −0.002483 | 5/12 | **暂缓** · 均值未升，组3 Spi1 +0.013254 |
| 🟩 [FCNLCN · 线性交叉](https://github.com/myc961/latent-additive-neural-ablations/blob/45e69c1efba5d780c9c97c76a26473b342e7b6a6/methods/x-FCNLCN.md) | ② 扰动编码后，③ 前 | 扩展 ×3 | 0.699107 | 0.701750 | −0.002644 | 4/12 | **暂缓** · 均值未升，组1 Nfkb1 +0.014670 |
| 🟩 [PairComplex · 复值共享投影](https://github.com/myc961/latent-additive-neural-ablations/blob/45e69c1efba5d780c9c97c76a26473b342e7b6a6/methods/x-PairComplex.md) | ② 表达 MLP 首层 | 扩展 ×3 | 0.698913 | 0.701750 | −0.002838 | 5/12 | **暂缓** · 常规低于原版和等参对照，保留组合减量结果 +0.001879 |
| 🟩 [Count · MLoRE 按细胞数调权](https://github.com/myc961/latent-additive-neural-ablations/blob/45e69c1efba5d780c9c97c76a26473b342e7b6a6/methods/x-Count.md) | ② 扰动编码后，③ 前 | 扩展 ×3 | 0.698458 | 0.701750 | −0.003293 | 5/12 | **暂缓** · 对 MLoRE -0.005546，对 Fixed -0.002897 |
| 🟩 [KAN · 样条残差](https://github.com/myc961/latent-additive-neural-ablations/blob/45e69c1efba5d780c9c97c76a26473b342e7b6a6/methods/x-KAN.md) | ② 扰动编码后，③ 前 | 扩展 ×3 | 0.698286 | 0.701750 | −0.003464 | 4/12 | **暂缓** · 均值未升，组3 Spi1 +0.015651 |
| 🟩 [QuANN · 广义平均](https://github.com/myc961/latent-additive-neural-ablations/blob/45e69c1efba5d780c9c97c76a26473b342e7b6a6/methods/x-QuANN.md) | ② 扰动编码后，③ 前 | 扩展 ×3 | 0.698102 | 0.701750 | −0.003648 | 5/12 | **暂缓** · 均值未升，组3 Spi1 +0.012221 |
| 🟩 [QPool · 分位数池化](https://github.com/myc961/latent-additive-neural-ablations/blob/45e69c1efba5d780c9c97c76a26473b342e7b6a6/methods/x-QPool.md) | ② 扰动编码后，③ 前 | 扩展 ×3 | 0.696910 | 0.701750 | −0.004841 | 7/12 | **暂缓** · 均值未升，R² +0.027596，保留局部结果 |
| 🟦 [Flat · 联合训练](inside/methods/Flat.md#joint-result) | ② 扰动编码后，③ 前 | 组内联合 ×6 | 0.691722 | 0.676393 | +0.015330 | 10/12 | **保留观察** · 6/6 个种子上涨 |
| 🟦 [Permute · 联合训练](inside/methods/Permute.md#joint-result) | ② 扰动编码后，③ 前 | 组内联合 ×6 | 0.690797 | 0.676393 | +0.014405 | 10/12 | **对照** · 6/6 个种子上涨 |
| 🟦 [Individual · 联合训练](inside/methods/Individual.md#joint-result) | ② 扰动编码后，③ 前 | 组内联合 ×6 | 0.690167 | 0.676393 | +0.013775 | 10/12 | **保留观察** · 6/6 个种子上涨 |
| 🟦 [LeaveOne · 联合训练](inside/methods/LeaveOne.md#joint-result) | ② 扰动编码后，③ 前 | 组内联合 ×6 | 0.689706 | 0.676393 | +0.013314 | 10/12 | **保留观察** · 6/6 个种子上涨 |
| 🟦 [Random · 联合训练](inside/methods/Random.md#joint-result) | ② 扰动编码后，③ 前 | 组内联合 ×6 | 0.689481 | 0.676393 | +0.013089 | 10/12 | **对照** · 6/6 个种子上涨 |
| 🟦 [Always · 联合训练](inside/methods/Always.md#joint-result) | ② 扰动编码后，③ 前 | 组内联合 ×6 | 0.689372 | 0.676393 | +0.012980 | 9/12 | **保留观察** · 6/6 个种子上涨 |
| 🟦 [Precision · 联合训练](inside/methods/Precision.md#joint-result) | ② 扰动编码后，③ 前 | 组内联合 ×6 | 0.689346 | 0.676393 | +0.012953 | 10/12 | **保留观察** · 6/6 个种子上涨 |
| 🟦 [Support · 联合训练](inside/methods/Support.md#joint-result) | ② 扰动编码后，③ 前 | 组内联合 ×6 | 0.689346 | 0.676393 | +0.012953 | 10/12 | **保留观察** · 6/6 个种子上涨 |
| 🟦 [PathGate · 联合训练](inside/methods/PathGate80.md#joint-result) | ② 扰动编码后，③ 前 | 组内联合 ×6 | 0.689158 | 0.676393 | +0.012765 | 10/12 | **保留观察** · 6/6 个种子上涨 |
| 🟦 [EqualGate · 联合训练](inside/follow.md#score) | ② 扰动编码后，③ 前 | 组内联合 ×6 | 0.688839 | 0.676393 | +0.012446 | 9/12 | **对照** · 6/6 个种子上涨 |
| 🟦 [ByBatch · 联合训练](inside/methods/ByBatch.md#joint-result) | ② 扰动编码后，③ 前 | 组内联合 ×6 | 0.688738 | 0.676393 | +0.012345 | 10/12 | **保留观察** · 6/6 个种子上涨 |
| 🟦 [Decile · 联合训练](inside/methods/Decile.md#joint-result) | ② 扰动编码后，③ 前 | 组内联合 ×6 | 0.688702 | 0.676393 | +0.012310 | 11/12 | **保留观察** · 6/6 个种子上涨 |
| 🟦 [Null0 · 联合训练](inside/methods/Null0.md#joint-result) | ② 扰动编码后，③ 前 | 组内联合 ×6 | 0.688634 | 0.676393 | +0.012241 | 10/12 | **保留观察** · 6/6 个种子上涨 |
| 🟦 [Half · 联合训练](inside/methods/Half.md#joint-result) | ② 扰动编码后，③ 前 | 组内联合 ×6 | 0.688545 | 0.676393 | +0.012152 | 10/12 | **保留观察** · 5/6 个种子上涨 |
| 🟦 [NullFlip · 联合训练](inside/methods/NullFlip.md#joint-result) | ② 扰动编码后，③ 前 | 组内联合 ×6 | 0.686967 | 0.676393 | +0.010575 | 9/12 | **保留观察** · 6/6 个种子上涨 |
| 🟦 [NullFix · 联合训练](inside/methods/NullFix.md#joint-result) | ② 扰动编码后，③ 前 | 组内联合 ×6 | 0.686765 | 0.676393 | +0.010372 | 10/12 | **保留观察** · 5/6 个种子上涨 |
| 🟦 [普通微调](inside/metrics.md) | 仅更新原参数 | 组内微调 ×6 | 0.679870 | 0.674956 | +0.004915 | 10/12 | **对照** · 同预算，不加分支 |
| 🟦 [Half · 只加模块](inside/methods/Half.md#tuning) | ② 扰动编码后，③ 前 | 组内微调 ×6 | 0.679826 | 0.674956 | +0.004870 | 10/12 | **微调** · 较普通微调 −0.000044 |
| 🟦 [NullPath · 只加模块](inside/methods/NullPath.md#tuning) | ② 扰动编码后，③ 前 | 组内微调 ×6 | 0.679809 | 0.674956 | +0.004853 | 10/12 | **微调** · 较普通微调 −0.000062 |
| 🟦 [Flip · 只加模块](inside/methods/Flip.md#tuning) | ② 扰动编码后，③ 前 | 组内微调 ×6 | 0.679796 | 0.674956 | +0.004840 | 10/12 | **微调** · 较普通微调 −0.000075 |
| 🟦 [Tie · 只加模块](inside/methods/Tie.md#tuning) | ② 扰动编码后，③ 前 | 组内微调 ×6 | 0.679796 | 0.674956 | +0.004840 | 10/12 | **微调** · 较普通微调 −0.000075 |
| 🟦 [Swap · 只加模块](inside/methods/Swap.md#tuning) | ② 扰动编码后，③ 前 | 组内微调 ×6 | 0.679796 | 0.674956 | +0.004840 | 10/12 | **微调** · 较普通微调 −0.000075 |
| 🟦 [ByBatch · 只加模块](inside/methods/ByBatch.md#tuning) | ② 扰动编码后，③ 前 | 组内微调 ×6 | 0.679776 | 0.674956 | +0.004820 | 10/12 | **微调** · 较普通微调 −0.000094 |
| 🟦 [Support · 只加模块](inside/methods/Support.md#tuning) | ② 扰动编码后，③ 前 | 组内微调 ×6 | 0.679776 | 0.674956 | +0.004820 | 10/12 | **微调** · 较普通微调 −0.000095 |
| 🟦 [Precision · 只加模块](inside/methods/Precision.md#tuning) | ② 扰动编码后，③ 前 | 组内微调 ×6 | 0.679776 | 0.674956 | +0.004820 | 10/12 | **微调** · 较普通微调 −0.000095 |
| 🟦 [Random · 只加模块](inside/methods/Random.md#tuning) | ② 扰动编码后，③ 前 | 组内微调 ×6 | 0.679775 | 0.674956 | +0.004820 | 10/12 | **微调** · 较普通微调 −0.000095 |
| 🟦 [Decile · 只加模块](inside/methods/Decile.md#tuning) | ② 扰动编码后，③ 前 | 组内微调 ×6 | 0.679775 | 0.674956 | +0.004819 | 10/12 | **微调** · 较普通微调 −0.000096 |
| 🟦 [Permute · 只加模块](inside/methods/Permute.md#tuning) | ② 扰动编码后，③ 前 | 组内微调 ×6 | 0.679775 | 0.674956 | +0.004819 | 10/12 | **微调** · 较普通微调 −0.000096 |
| 🟦 [LeaveOne · 只加模块](inside/methods/LeaveOne.md#tuning) | ② 扰动编码后，③ 前 | 组内微调 ×6 | 0.679775 | 0.674956 | +0.004819 | 10/12 | **微调** · 较普通微调 −0.000096 |
| 🟦 [Flat · 只加模块](inside/methods/Flat.md#tuning) | ② 扰动编码后，③ 前 | 组内微调 ×6 | 0.679775 | 0.674956 | +0.004819 | 10/12 | **微调** · 较普通微调 −0.000096 |
| 🟦 [Individual · 只加模块](inside/methods/Individual.md#tuning) | ② 扰动编码后，③ 前 | 组内微调 ×6 | 0.679774 | 0.674956 | +0.004819 | 10/12 | **微调** · 较普通微调 −0.000096 |
| 🟦 [PathGate80 · 只加模块](inside/methods/PathGate80.md#tuning) | ② 扰动编码后，③ 前 | 组内微调 ×6 | 0.679771 | 0.674956 | +0.004815 | 10/12 | **微调** · 较普通微调 −0.000100 |
| 🟦 [PathGate400 · 只加模块](inside/methods/PathGate400.md#tuning) | ② 扰动编码后，③ 前 | 组内微调 ×6 | 0.679771 | 0.674956 | +0.004815 | 10/12 | **微调** · 较普通微调 −0.000100 |
| 🟦 [Null0 · 只加模块](inside/methods/Null0.md#tuning) | ② 扰动编码后，③ 前 | 组内微调 ×6 | 0.679771 | 0.674956 | +0.004815 | 10/12 | **微调** · 较普通微调 −0.000100 |
| 🟦 [NullFlip · 只加模块](inside/methods/NullFlip.md#tuning) | ② 扰动编码后，③ 前 | 组内微调 ×6 | 0.679771 | 0.674956 | +0.004815 | 10/12 | **微调** · 较普通微调 −0.000100 |
| 🟦 [NullFix · 只加模块](inside/methods/NullFix.md#tuning) | ② 扰动编码后，③ 前 | 组内微调 ×6 | 0.679770 | 0.674956 | +0.004815 | 10/12 | **微调** · 较普通微调 −0.000100 |
| 🟦 [Always · 只加模块](inside/methods/Always.md#tuning) | ② 扰动编码后，③ 前 | 组内微调 ×6 | 0.679770 | 0.674956 | +0.004815 | 10/12 | **微调** · 较普通微调 −0.000100 |
| 🟦 [NullPath · 联合训练](inside/methods/NullPath.md#joint-result) | ② 扰动编码后，③ 前 | 组内联合 ×6 | 0.678297 | 0.676393 | +0.001905 | 7/12 | **保留观察** · 3/6 个种子上涨 |
| 🟦 [原版 · 联合训练对照](inside/follow.md#score) | 原版 | 组内联合 ×6 | 0.676393 | 0.676393 | — | — | **参照** · 同初始化与训练种子 |
| 🟦 [原版 · 微调起点](methods/t-Base.md) | 原版 | 组内微调 ×6 | 0.674956 | 0.674956 | — | — | **参照** · 微调前的原权重 |
| 🟨 [GuideShuffle · 引导编号错位](methods/label-GuideShuffle.md) | ① 输入，③ 投影相加 | 标签 ×3 | 0.671044 | 0.670159 | +0.000885 | 6/12 | **负对照** · 对 Guide +0.001087，检验对应关系 |
| 🟨 [Base · 原版 · 标签实验](methods/label-Base.md) | 原版 | 标签 ×3 | 0.670159 | 0.670159 | — | — | **参照** · 仅匹配标签实验的三种子 |
| 🟨 [Guide · 引导编号](methods/label-Guide.md) | ① 输入，③ 投影相加 | 标签 ×3 | 0.669957 | 0.670159 | −0.000202 | 7/12 | **暂缓** · 均值未升，对 GuideShuffle -0.001087 |
| 🟨 [DepthShuffle · 对照测序深度错位](methods/label-DepthShuffle.md) | ① 输入，③ 投影相加 | 标签 ×3 | 0.669457 | 0.670159 | −0.000703 | 6/12 | **负对照** · 对 Depth +0.001236，检验对应关系 |
| 🟩 [IHNN · 组合超图](https://github.com/myc961/latent-additive-neural-ablations/blob/45e69c1efba5d780c9c97c76a26473b342e7b6a6/methods/x-IHNN.md) | ② 扰动编码后，③ 前 | 扩展 ×3 | 0.668462 | 0.701750 | −0.033289 | 3/12 | **暂缓** · 均值未升，组1 Stat3 +0.004718 |
| 🟨 [Depth · 对照测序深度](methods/label-Depth.md) | ① 输入，③ 投影相加 | 标签 ×3 | 0.668221 | 0.670159 | −0.001938 | 5/12 | **暂缓** · 均值未升，对 DepthShuffle -0.001236 |
| 🟦 [Flip · 联合训练](inside/methods/Flip.md#joint-result) | ② 扰动编码后，③ 前 | 组内联合 ×6 | 0.666079 | 0.676393 | −0.010314 | 2/12 | **对照** · 0/6 个种子上涨 |
| 🟦 [Swap · 联合训练](inside/methods/Swap.md#joint-result) | ② 扰动编码后，③ 前 | 组内联合 ×6 | 0.664810 | 0.676393 | −0.011583 | 2/12 | **暂缓** · 0/6 个种子上涨 |
| 🟦 [Tie · 联合训练](inside/methods/Tie.md#joint-result) | ② 扰动编码后，③ 前 | 组内联合 ×6 | 0.663427 | 0.676393 | −0.012965 | 1/12 | **对照** · 0/6 个种子上涨 |
| 🟩 [OptFusion](https://github.com/myc961/latent-additive-neural-ablations/blob/45e69c1efba5d780c9c97c76a26473b342e7b6a6/results/incomplete.md) | ② 两路编码后，③ 前 | 扩展 |  |  |  |  | **未评分** · 完成 13/36 |

## 对照与消融

**从第一轮一起训练**　[Flat](inside/methods/Flat.md#joint-result) 在初始三种子下相对原版变化 +0.020193，追加三种子下变化 +0.010466。合并六种子后，原版 **0.676393**，Flat **0.691722**（+0.015330），6/6 个种子和 10/12 个方向上升。在从第一轮联合训练的配置中，合并均分最高的是 Flat（0.691722）。[19 种接法与等权门控、原版](inside/follow.md#score) · [五项指标](inside/follow.md#all)

**分支提供了什么**　Flat 与同参数量的 Null0 相差 +0.003089，与基因权重错位对照 Permute 相差 +0.00092496。Null0 同时去掉参照并把自身特征系数固定为 1。总增量还包含联合训练改变原版参数的影响。[同一权重关闭分支及门控消融](inside/follow.md#mechanism) · [分组权重与参照的实际差异](inside/strengths.md)

**从已训练权重继续微调时，20 项都没有超过同预算普通微调。** 此处种子与联合训练部分不同。微调前的六种子原版为 **0.674956**，原版继续训练为 **0.679870**，单加模块最高的 [Half](inside/methods/Half.md) 为 **0.679826**。相对原版提高 0.004870，相对同预算微调低 0.000044。每项有 30/72 次选中第 0 步，预测与原版相同。[逐次核对主干和分支](inside/paths.md)

**继续使用对应的训练约束时，18 项中有 17 项在加模块后均值上涨。** [ByBatch](inside/methods/ByBatch.md) 总分最高，模块增量 +0.000786。[Always](inside/methods/Always.md) 增量最大，为 +0.001101。固定在旧对照选出的步数时，Always 增量为 +0.000248。[查看选点带来的差异](inside/steps.md)

**门控对照**　[PathGate](inside/methods/PathGate80.md#joint-result) 在联合训练时相对原版提高 +0.012765，相对固定等权只高 +0.000319。减量 A 与 B 的门控和等权顺序相反。[对照实验](inside/volume.md) · [Flat 分种子结果](inside/follow.md#seeds)

## 同一接法换训练种子后表现如何

[初始三种子](inside/first.md)和[追加三种子](inside/follow.md)共用测试细胞。各种子内先与自己的原版作差，再等权平均。

![两批训练种子的配对差和六种子综合结果](inside/plots/seed-check.png)

## 哪些结果值得进一步验证

**[从第一轮接入后再看少细胞条件](inside/volume.md)**　只减少每个双靶和三靶组合中不同的训练细胞，三种子不变。Flat 对配对原版的增量为原量 +0.020193、减量 A +0.044796、减量 B +0.034253。

**[初始三种子筛选](inside/first.md)**　3 个种子下有 16/19 种接法高于同期原版。最高分为 Flat 的 0.690352，相对 0.670159 变化 +0.020193。

**[三靶训练细胞少于 50 的组](inside/panels.md)**　在原样本量下，按第 2、3、4 组取平均，只加模块有 0/20 项超过同预算微调，保留旧损失后有 15/18 项超过同损失对照。三组的靶点和细胞数同时不同。

**[减少同一组合的不同训练细胞](inside/small.md)**　两套减量中，单加模块分别有 16/20、16/20 项超过同预算微调。最大增量只有 +0.00000448。另列 [11 项同损失对照](inside/small.md#retained)。

图中两列都取 42、314、2718 三个种子。左侧为逐细胞联合训练相对原版的差值，右侧为微调相对同预算微调对照的差值。两种训练流程的目标和优化设置也不同。

![各训练条件下相对各自对照的变化](inside/plots/comparison.png)

<a id="backbone"></a>

## 两路输入如何得到表达预测

**① 对照与扰动输入 → ② 两个 MLP 提取特征 → ③ 逐维相加 → ④ 原 MLP 解码 → ⑤ 扰动后基因表达**

前 20 项改造的新增分支放在 **② 与 ③ 之间**，只给单靶的扰动向量加一个 32 维的修正向量。G80 和 G400 只提供构造四条路径的思路。旧独立门控的权重和预测都没有进入新模型。[作者原图与本项目公式](inside/design.md) · [前向代码](inside/code/inside.py) · [关闭分支与梯度核验](inside/protocol.md#checks) · [用 2,142 份选中权重核对原解码器](inside/paths.md)

![同一原版双编码和解码链上的内部残差](inside/plots/architecture.png)

## 训练与还原效果

例图为第 1 组 Stat3 的固定示例。每行左侧比较实测与预测的表达变化，右侧显示对应的训练和验证记录。每张图的两个种子都单独标分。各表均覆盖 12 个方向。示例只显示两个种子和一个方向，不能直接与跨方向均值对照。

[全部图与损失曲线](inside/plots.md) · [从第一轮加入 Flat](inside/plots/first/joint-Flat.png) · [只加 Half](inside/plots/main/primary-Half.png) · [保留损失再加 ByBatch](inside/plots/main/legacy-ByBatch.png) · [普通微调](inside/plots/main/control-Off40.png)

![从第一轮加入 Flat 的第 1 组 Stat3 预测和训练曲线](inside/plots/first/joint-Flat.png)

原有成绩参与了方案筛选，各方向之间也有重复的靶点。以上为探索性配对比较。分数改善只能说明对应设置的样本均值变化，仍需要独立数据验证泛化。
