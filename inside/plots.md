# 预测、训练损失与验证曲线

[六种子联合训练](follow.md#score) · [同组合减量](volume.md)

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

<a id="additional"></a>

## 从第一轮接入的追加检查

每张图固定第 1 组三靶中的 Stat3。第一行显示同种子原版，第二行显示加分支后的同批结果。图片左侧为 2,000 个基因的预测和实测效应，中间与右侧分别为训练和验证曲线。两行的横纵坐标标有实际刻度。

表中第 1 轮、验证选中轮与末轮的误差均为逐次运行的中位数。选中点由可见条件的验证 MSE 决定。验证回升统计末轮误差高于选中轮的次数。训练误差降低或验证早停不能单独证明收敛，末轮也未必是用于评分的权重。

### 追加三种子 · 原细胞量

| 图与曲线 | 次数 | 选中轮 | 末轮 | 训练初值 | 训练末值 | 验证初值 | 验证选中 | 验证末值 | 早停 | 验证回升 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **原版** | 36 | 75.5 | 125.5 | 1.414428 | 0.575876 | 1.086067 | 0.576764 | 0.577326 | 36 | 36 |
| [Always](plots/confirm/main/Always.png) | 36 | 75.5 | 125.5 | 1.414303 | 0.575707 | 1.086431 | 0.576756 | 0.577349 | 36 | 36 |
| [ByBatch](plots/confirm/main/ByBatch.png) | 36 | 76.5 | 126.5 | 1.414328 | 0.575827 | 1.086391 | 0.576770 | 0.577313 | 36 | 36 |
| [Decile](plots/confirm/main/Decile.png) | 36 | 76.0 | 126.0 | 1.414306 | 0.575804 | 1.086520 | 0.576781 | 0.577307 | 36 | 36 |
| [EqualGate](plots/confirm/main/EqualGate.png) | 36 | 74.5 | 124.5 | 1.414303 | 0.575649 | 1.086465 | 0.576783 | 0.577407 | 36 | 36 |
| [Flat](plots/confirm/main/Flat.png) | 36 | 74.0 | 124.0 | 1.414307 | 0.575826 | 1.086482 | 0.576766 | 0.577321 | 36 | 36 |
| [Flip](plots/confirm/main/Flip.png) | 36 | 77.0 | 127.0 | 1.414328 | 0.575715 | 1.085673 | 0.576771 | 0.577384 | 36 | 36 |
| [Half](plots/confirm/main/Half.png) | 36 | 77.5 | 127.5 | 1.414376 | 0.575581 | 1.085533 | 0.576748 | 0.577390 | 36 | 36 |
| [Individual](plots/confirm/main/Individual.png) | 36 | 78.0 | 128.0 | 1.414306 | 0.575728 | 1.086359 | 0.576765 | 0.577367 | 36 | 36 |
| [LeaveOne](plots/confirm/main/LeaveOne.png) | 36 | 76.0 | 126.0 | 1.414306 | 0.575654 | 1.086523 | 0.576741 | 0.577320 | 36 | 36 |
| [Null0](plots/confirm/main/Null0.png) | 36 | 78.0 | 128.0 | 1.414315 | 0.575885 | 1.085772 | 0.576778 | 0.577341 | 36 | 36 |
| [NullFix](plots/confirm/main/NullFix.png) | 36 | 78.0 | 128.0 | 1.414315 | 0.575710 | 1.086311 | 0.576763 | 0.577404 | 36 | 36 |
| [NullFlip](plots/confirm/main/NullFlip.png) | 36 | 77.0 | 127.0 | 1.414315 | 0.575825 | 1.086455 | 0.576758 | 0.577297 | 36 | 36 |
| [NullPath](plots/confirm/main/NullPath.png) | 36 | 77.5 | 127.5 | 1.414351 | 0.575730 | 1.086104 | 0.576766 | 0.577355 | 36 | 36 |
| [PathGate](plots/confirm/main/PathGate.png) | 36 | 76.0 | 126.0 | 1.414304 | 0.575810 | 1.085969 | 0.576767 | 0.577331 | 36 | 36 |
| [Permute](plots/confirm/main/Permute.png) | 36 | 77.0 | 127.0 | 1.414308 | 0.575752 | 1.086347 | 0.576759 | 0.577351 | 36 | 36 |
| [Precision](plots/confirm/main/Precision.png) | 36 | 76.0 | 126.0 | 1.414306 | 0.575874 | 1.086344 | 0.576758 | 0.577338 | 36 | 36 |
| [Random](plots/confirm/main/Random.png) | 36 | 77.0 | 127.0 | 1.414309 | 0.575725 | 1.086345 | 0.576750 | 0.577371 | 36 | 36 |
| [Support](plots/confirm/main/Support.png) | 36 | 76.0 | 126.0 | 1.414306 | 0.575874 | 1.086344 | 0.576758 | 0.577338 | 36 | 36 |
| [Swap](plots/confirm/main/Swap.png) | 36 | 77.0 | 127.0 | 1.414328 | 0.575658 | 1.085655 | 0.576724 | 0.577381 | 36 | 36 |
| [Tie](plots/confirm/main/Tie.png) | 36 | 77.0 | 127.0 | 1.414328 | 0.575545 | 1.085655 | 0.576762 | 0.577390 | 36 | 36 |

### 减量 A · 初始三种子

| 图与曲线 | 次数 | 选中轮 | 末轮 | 训练初值 | 训练末值 | 验证初值 | 验证选中 | 验证末值 | 早停 | 验证回升 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **原版** | 72 | 47.0 | 97.0 | 1.402972 | 0.569334 | 1.080055 | 0.578246 | 0.583112 | 72 | 72 |
| [Decile](plots/thinfirst/head/Decile.png) | 72 | 48.0 | 98.0 | 1.402912 | 0.569336 | 1.080127 | 0.578264 | 0.583192 | 72 | 72 |
| [EqualGate](plots/thinpath/head/EqualGate.png) | 72 | 48.0 | 98.0 | 1.402911 | 0.569161 | 1.080134 | 0.578276 | 0.583225 | 72 | 72 |
| [Flat](plots/thinfirst/head/Flat.png) | 72 | 47.0 | 97.0 | 1.402915 | 0.569391 | 1.080178 | 0.578274 | 0.583463 | 72 | 72 |
| [Null0](plots/thinfirst/head/Null0.png) | 72 | 47.0 | 97.0 | 1.402922 | 0.569463 | 1.080148 | 0.578244 | 0.583188 | 72 | 72 |
| [PathGate](plots/thinpath/head/PathGate.png) | 72 | 48.0 | 98.0 | 1.402910 | 0.569355 | 1.080196 | 0.578263 | 0.583496 | 72 | 72 |
| [Permute](plots/thinfirst/head/Permute.png) | 72 | 48.0 | 98.0 | 1.402915 | 0.569341 | 1.080181 | 0.578234 | 0.583307 | 72 | 72 |

### 减量 B · 初始三种子

| 图与曲线 | 次数 | 选中轮 | 末轮 | 训练初值 | 训练末值 | 验证初值 | 验证选中 | 验证末值 | 早停 | 验证回升 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **原版** | 72 | 48.5 | 98.5 | 1.402664 | 0.569751 | 1.080053 | 0.578176 | 0.583410 | 72 | 72 |
| [Decile](plots/thinfirst/back/Decile.png) | 72 | 48.0 | 98.0 | 1.402580 | 0.570001 | 1.080023 | 0.578113 | 0.583369 | 72 | 72 |
| [EqualGate](plots/thinpath/back/EqualGate.png) | 72 | 49.0 | 99.0 | 1.402633 | 0.570041 | 1.080018 | 0.578140 | 0.583443 | 72 | 72 |
| [Flat](plots/thinfirst/back/Flat.png) | 72 | 48.0 | 98.0 | 1.402580 | 0.569849 | 1.080031 | 0.578166 | 0.583451 | 72 | 72 |
| [Null0](plots/thinfirst/back/Null0.png) | 72 | 48.5 | 98.5 | 1.402602 | 0.570165 | 1.080010 | 0.578136 | 0.583327 | 72 | 72 |
| [PathGate](plots/thinpath/back/PathGate.png) | 72 | 49.0 | 99.0 | 1.402619 | 0.569742 | 1.080043 | 0.578166 | 0.583447 | 72 | 72 |
| [Permute](plots/thinfirst/back/Permute.png) | 72 | 48.0 | 98.0 | 1.402581 | 0.569975 | 1.080028 | 0.578187 | 0.583217 | 72 | 72 |

原量图固定追加种子 51735。减量图用种子 42、抽样号 1103。各样例使用第 1 组 Stat3，不按测试表现选择。原版曲线在每张图的第一行。减量实验两条路线复用相同原版，基准只列一次。
