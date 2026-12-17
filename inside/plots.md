# 预测、训练损失与验证曲线

[首页](../README.md#ranking) · [数据划分](protocol.md) · [原版及改动公式](design.md) · [预测与曲线](plots.md) · [复算](reproduce.md)

固定展示 GSE90063 第 1 组 Stat3 的 355 个测试细胞、2,000 个基因。横轴为实测效应，纵轴为预测效应。对角虚线表示预测和实测相等。六边形颜色表示格中基因数。曲线上标出仅根据可见验证集选择的训练步。图上的五项分数由图中对应的原始向量重算。

主实验的两行分别为种子 42 和 1905。手动选择「关闭分支」与重新训练无分支主干的结果需要分开解读。曲线保留逐步数据，没有做平滑或归一化。

## 逐项打开

| 点击名称查看方法与分靶点结果 | 只加结构 | 原训练目标再加结构 | 从第一轮接入 |
| --- | --- | --- | --- |
| [Half](methods/Half.md) | [图和曲线](plots/main/primary-Half.png) | [图和曲线](plots/main/legacy-Half.png) | [图和曲线](plots/first/joint-Half.png) |
| [NullPath](methods/NullPath.md) | [图和曲线](plots/main/primary-NullPath.png) | [图和曲线](plots/main/legacy-NullPath.png) | [图和曲线](plots/first/joint-NullPath.png) |
| [Flip](methods/Flip.md) | [图和曲线](plots/main/primary-Flip.png) | [图和曲线](plots/main/legacy-Flip.png) | [图和曲线](plots/first/joint-Flip.png) |
| [Tie](methods/Tie.md) | [图和曲线](plots/main/primary-Tie.png) | [图和曲线](plots/main/legacy-Tie.png) | [图和曲线](plots/first/joint-Tie.png) |
| [Swap](methods/Swap.md) | [图和曲线](plots/main/primary-Swap.png) | [图和曲线](plots/main/legacy-Swap.png) | [图和曲线](plots/first/joint-Swap.png) |
| [ByBatch](methods/ByBatch.md) | [图和曲线](plots/main/primary-ByBatch.png) | [图和曲线](plots/main/legacy-ByBatch.png) | [图和曲线](plots/first/joint-ByBatch.png) |
| [Support](methods/Support.md) | [图和曲线](plots/main/primary-Support.png) | [图和曲线](plots/main/legacy-Support.png) | [图和曲线](plots/first/joint-Support.png) |
| [Precision](methods/Precision.md) | [图和曲线](plots/main/primary-Precision.png) | [图和曲线](plots/main/legacy-Precision.png) | [图和曲线](plots/first/joint-Precision.png) |
| [Random](methods/Random.md) | [图和曲线](plots/main/primary-Random.png) | [图和曲线](plots/main/legacy-Random.png) | [图和曲线](plots/first/joint-Random.png) |
| [Decile](methods/Decile.md) | [图和曲线](plots/main/primary-Decile.png) | [图和曲线](plots/main/legacy-Decile.png) | [图和曲线](plots/first/joint-Decile.png) |
| [Permute](methods/Permute.md) | [图和曲线](plots/main/primary-Permute.png) | [图和曲线](plots/main/legacy-Permute.png) | [图和曲线](plots/first/joint-Permute.png) |
| [LeaveOne](methods/LeaveOne.md) | [图和曲线](plots/main/primary-LeaveOne.png) | [图和曲线](plots/main/legacy-LeaveOne.png) | [图和曲线](plots/first/joint-LeaveOne.png) |
| [Flat](methods/Flat.md) | [图和曲线](plots/main/primary-Flat.png) | [图和曲线](plots/main/legacy-Flat.png) | [图和曲线](plots/first/joint-Flat.png) |
| [Individual](methods/Individual.md) | [图和曲线](plots/main/primary-Individual.png) | [图和曲线](plots/main/legacy-Individual.png) | [图和曲线](plots/first/joint-Individual.png) |
| [PathGate80](methods/PathGate80.md) | [图和曲线](plots/main/primary-PathGate80.png) |  | [图和曲线](plots/first/joint-PathGate.png) |
| [PathGate400](methods/PathGate400.md) | [图和曲线](plots/main/primary-PathGate400.png) |  | [图和曲线](plots/first/joint-PathGate.png) |
| [Null0](methods/Null0.md) | [图和曲线](plots/main/primary-Null0.png) | [图和曲线](plots/main/legacy-Null0.png) | [图和曲线](plots/first/joint-Null0.png) |
| [NullFlip](methods/NullFlip.md) | [图和曲线](plots/main/primary-NullFlip.png) | [图和曲线](plots/main/legacy-NullFlip.png) | [图和曲线](plots/first/joint-NullFlip.png) |
| [NullFix](methods/NullFix.md) | [图和曲线](plots/main/primary-NullFix.png) | [图和曲线](plots/main/legacy-NullFix.png) | [图和曲线](plots/first/joint-NullFix.png) |
| [Always](methods/Always.md) | [图和曲线](plots/main/primary-Always.png) | [图和曲线](plots/main/legacy-Always.png) | [图和曲线](plots/first/joint-Always.png) |

[普通微调](plots/main/control-Off40.png) · [等权路径 80 步](plots/main/control-EqualGate80.png) · [等权路径 400 步](plots/main/control-EqualGate400.png) · [主实验绘图向量](data/main/example.npz)

从第一轮接入使用种子 42 和 314。两行 PathGate 共享同一个逐细胞训练结果。[原版逐细胞训练](plots/first/history-Base.png) · [等权路径](plots/first/control-EqualGate.png) · [绘图向量](data/first/example.npz)

## 验证集选点和训练走势

每一项有 72 对运行。训练目标一栏统计最后一步的总训练目标低于起始值的次数。重建误差只计算可见条件。第 0 步为未更新时的原版权重。选中第 0 步时，新增投影没有改变该次预测。上限步仍在改善或训练误差下降，都不足以单独证明模型收敛。

### 单加结构

| 名称 | 训练目标下降 | 重建误差下降 | 第 0 步 | 选到上限 | 选中步中位数 | 分支改变预测 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [Half](methods/Half.md) | 72 | 72 | 30 | 0 | 1.5 | 42 |
| [NullPath](methods/NullPath.md) | 72 | 72 | 30 | 0 | 1.5 | 42 |
| [Flip](methods/Flip.md) | 72 | 72 | 30 | 0 | 1.5 | 42 |
| [Tie](methods/Tie.md) | 72 | 72 | 30 | 0 | 1.5 | 42 |
| [Swap](methods/Swap.md) | 72 | 72 | 30 | 0 | 1.5 | 42 |
| [ByBatch](methods/ByBatch.md) | 72 | 72 | 30 | 0 | 1.5 | 42 |
| [Support](methods/Support.md) | 72 | 72 | 30 | 0 | 1.5 | 42 |
| [Precision](methods/Precision.md) | 72 | 72 | 30 | 0 | 1.5 | 42 |
| [Random](methods/Random.md) | 72 | 72 | 30 | 0 | 1.5 | 42 |
| [Decile](methods/Decile.md) | 72 | 72 | 30 | 0 | 1.5 | 42 |
| [Permute](methods/Permute.md) | 72 | 72 | 30 | 0 | 1.5 | 42 |
| [LeaveOne](methods/LeaveOne.md) | 72 | 72 | 30 | 0 | 1.5 | 42 |
| [Flat](methods/Flat.md) | 72 | 72 | 30 | 0 | 1.5 | 42 |
| [Individual](methods/Individual.md) | 72 | 72 | 30 | 0 | 1.5 | 42 |
| [PathGate80](methods/PathGate80.md) | 72 | 72 | 30 | 0 | 1.5 | 42 |
| [PathGate400](methods/PathGate400.md) | 72 | 72 | 30 | 0 | 1.5 | 42 |
| [Null0](methods/Null0.md) | 72 | 72 | 30 | 0 | 1.5 | 42 |
| [NullFlip](methods/NullFlip.md) | 72 | 72 | 30 | 0 | 1.5 | 42 |
| [NullFix](methods/NullFix.md) | 72 | 72 | 30 | 0 | 1.5 | 42 |
| [Always](methods/Always.md) | 72 | 72 | 30 | 0 | 1.5 | 42 |

### 保留旧损失

| 名称 | 训练目标下降 | 重建误差下降 | 第 0 步 | 选到上限 | 选中步中位数 | 分支改变预测 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [ByBatch](methods/ByBatch.md) | 72 | 69 | 4 | 5 | 7.0 | 68 |
| [Always](methods/Always.md) | 72 | 70 | 5 | 3 | 6.5 | 67 |
| [Flat](methods/Flat.md) | 72 | 71 | 5 | 3 | 6.5 | 67 |
| [Support](methods/Support.md) | 72 | 71 | 5 | 3 | 6.5 | 67 |
| [Permute](methods/Permute.md) | 72 | 71 | 5 | 3 | 6.5 | 67 |
| [NullFlip](methods/NullFlip.md) | 72 | 72 | 5 | 1 | 13.5 | 67 |
| [Random](methods/Random.md) | 72 | 71 | 5 | 3 | 6.5 | 67 |
| [Precision](methods/Precision.md) | 72 | 72 | 6 | 3 | 6.5 | 66 |
| [LeaveOne](methods/LeaveOne.md) | 72 | 71 | 5 | 3 | 6.5 | 67 |
| [Decile](methods/Decile.md) | 72 | 71 | 5 | 3 | 6.5 | 67 |
| [Null0](methods/Null0.md) | 72 | 72 | 5 | 1 | 13.0 | 67 |
| [Individual](methods/Individual.md) | 72 | 72 | 5 | 3 | 6.0 | 67 |
| [NullFix](methods/NullFix.md) | 72 | 72 | 5 | 1 | 13.0 | 67 |
| [Half](methods/Half.md) | 72 | 72 | 7 | 0 | 6.0 | 65 |
| [NullPath](methods/NullPath.md) | 72 | 72 | 6 | 0 | 10.5 | 66 |
| [Flip](methods/Flip.md) | 72 | 72 | 9 | 0 | 10.0 | 63 |
| [Tie](methods/Tie.md) | 72 | 72 | 9 | 0 | 10.0 | 63 |
| [Swap](methods/Swap.md) | 72 | 72 | 9 | 0 | 10.0 | 63 |

[所有记录的训练诊断](data/trend.csv) · [复算和按种子导出](reproduce.md#curve) · [逐步日志](data/main/traces.csv.gz)

## 其他方向的曲线

下例导出第 4 组 Maff、种子 314 的 Always 及其配对对照。其余方向替换组号、靶点和种子即可。

```bash
python inside/code/extract_curve.py --phase legacy --arm Always --unit zero__panel4__GSE90063_Maff --seed 314 --out reproduced --plot
```
