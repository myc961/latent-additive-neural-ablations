# 实测效应、预测效应与损失

> 本页保存旧版实验记录。[查看当前主干实验](../README.md#ranking)。

[首页](../README.md#ranking) · [数值与设置](../results/metrics.md) · [复画说明](../training/README.md) · [改动位置说明](../methods/latent-additive.md#changes) · [主干模块判定](../methods/module-audit.md)

固定示例为 GSE90063 零测第 1 组 Stat3、种子 42。每图左侧 2,000 个评估基因，虚线为预测等于实测，颜色表示每格的基因数。右上为训练和验证值，右下单独放大验证，标记选中轮次。图底是本次拟合的分数。均分来自所有 12 个方向和匹配种子。

按方法名查看分方向结果，按图链接查看原图。门控、微调和从头训练的损失量纲或统计单位可能不同，不以跨图损失大小给模型排名。

### 组内原版 · Base

![组内原版的实测与预测效应和损失](plots/t-Base.png)

### 独立门控 · G80-NoTeacher

![仅用门控网络预测](plots/t-G80-NoTeacher.png)

### 等权融合 · G80H-NoTeacher

![原版与门控预测各占一半](plots/t-G80H-NoTeacher.png)

后两张图共用门控训练记录。左侧预测不同，右侧训练曲线相同。

## 全部固定示例

| 方法 | 主干加改模块？ | 改动位置 | 范围 | 均分 r | 单次预测与训练曲线 |
| --- | --- | --- | --- | ---: | --- |
| [G80-NoTeacher · 去除辅助预测](../methods/t-G80-NoTeacher.md) | 否·独立预测 | 独立门控 | 组内 | 0.717740 | [Stat3 · 42](plots/t-G80-NoTeacher.png) |
| [G400-NoTeacher · 去除辅助预测](../methods/t-G400-NoTeacher.md) | 否·独立预测 | 独立门控 | 组内 | 0.716985 | [Stat3 · 42](plots/t-G400-NoTeacher.png) |
| [ByBatch · 分批计算](../methods/t-ByBatch.md) | 否·训练调整 | 训练·参照约束 | 组内 | 0.714979 | [Stat3 · 42](plots/t-ByBatch.png) |
| [Precision · 按精度融合搭档](../methods/t-Precision.md) | 否·训练调整 | 训练·参照约束 | 组内 | 0.714630 | [Stat3 · 42](plots/t-Precision.png) |
| [Individual · 逐基因调权](../methods/t-Individual.md) | 否·训练调整 | 训练·参照约束 | 组内 | 0.714548 | [Stat3 · 42](plots/t-Individual.png) |
| [NullFlip · 零点参照 · 反向路径](../methods/t-NullFlip.md) | 否·训练调整 | 训练·差值约束 | 组内 | 0.714462 | [Stat3 · 42](plots/t-NullFlip.png) |
| [Null0 · 零点参照 · 无差分](../methods/t-Null0.md) | 否·训练调整 | 训练·差值约束 | 组内 | 0.714215 | [Stat3 · 42](plots/t-Null0.png) |
| [Always · 固定强度 1](../methods/t-Always.md) | 否·训练调整 | 训练·参照约束 | 组内 | 0.714056 | [Stat3 · 42](plots/t-Always.png) |
| [NullFix · 零点参照 · 校正路径](../methods/t-NullFix.md) | 否·训练调整 | 训练·差值约束 | 组内 | 0.714015 | [Stat3 · 42](plots/t-NullFix.png) |
| [Support · 按可靠性调整](../methods/t-Support.md) | 否·训练调整 | 训练·参照约束 | 组内 | 0.713935 | [Stat3 · 42](plots/t-Support.png) |
| [Flat · 所有基因统一强度](../methods/t-Flat.md) | 否·训练调整 | 训练·参照约束 | 组内 | 0.713885 | [Stat3 · 42](plots/t-Flat.png) |
| [Permute · 错位基因权重](../methods/t-Permute.md) | 否·训练调整 | 训练·参照约束 | 组内 | 0.713860 | [Stat3 · 42](plots/t-Permute.png) |
| [LeaveOne · 组内排除自身](../methods/t-LeaveOne.md) | 否·训练调整 | 训练·参照约束 | 组内 | 0.713859 | [Stat3 · 42](plots/t-LeaveOne.png) |
| [Decile · 按表达分组](../methods/t-Decile.md) | 否·训练调整 | 训练·参照约束 | 组内 | 0.713851 | [Stat3 · 42](plots/t-Decile.png) |
| [Random · 随机分组](../methods/t-Random.md) | 否·训练调整 | 训练·参照约束 | 组内 | 0.713812 | [Stat3 · 42](plots/t-Random.png) |
| [Half · 固定强度 ½](../methods/t-Half.md) | 否·训练调整 | 训练·参照约束 | 组内 | 0.711296 | [Stat3 · 42](plots/t-Half.png) |
| [NullPath · 零点参照 · 原始路径](../methods/t-NullPath.md) | 否·训练调整 | 训练·差值约束 | 组内 | 0.710294 | [Stat3 · 42](plots/t-NullPath.png) |
| [Flip · 反向差分](../methods/t-Flip.md) | 否·训练调整 | 训练·差值约束 | 组内 | 0.710128 | [Stat3 · 42](plots/t-Flip.png) |
| [Tie · 靠近搭档](../methods/t-Tie.md) | 否·训练调整 | 训练·差值约束 | 组内 | 0.709691 | [Stat3 · 42](plots/t-Tie.png) |
| [Swap · 路径一致性](../methods/t-Swap.md) | 否·训练调整 | 训练·差值约束 | 组内 | 0.709682 | [Stat3 · 42](plots/t-Swap.png) |
| [Fix · 校正共享误差](../methods/t-Fix.md) | 否·训练调整 | 训练·差值约束 | 组内 | 0.709529 | [Stat3 · 42](plots/t-Fix.png) |
| [Power · 变化强度](../methods/t-Power.md) | 否·训练调整 | 训练·差值约束 | 组内 | 0.709472 | [Stat3 · 42](plots/t-Power.png) |
| [G80H-NoTeacher · 去除辅助预测](../methods/t-G80H-NoTeacher.md) | 否·输出融合 | ⑤后 等权融合 | 组内 | 0.707442 | [Stat3 · 42](plots/t-G80H-NoTeacher.png) |
| [MeanEdge · 共同均值＋换靶差分](../methods/t-MeanEdge.md) | 否·训练调整 | 训练·均值约束 | 组内 | 0.707391 | [Stat3 · 42](plots/t-MeanEdge.png) |
| [MeanEdgeID · 共同均值＋换靶差分＋靶点方向](../methods/t-MeanEdgeID.md) | 否·训练调整 | 训练·均值约束 | 组内 | 0.707364 | [Stat3 · 42](plots/t-MeanEdgeID.png) |
| [G400H-NoTeacher · 去除辅助预测](../methods/t-G400H-NoTeacher.md) | 否·输出融合 | ⑤后 等权融合 | 组内 | 0.707124 | [Stat3 · 42](plots/t-G400H-NoTeacher.png) |
| [Path · 未校正路径](../methods/t-Path.md) | 否·训练调整 | 训练·差值约束 | 组内 | 0.706079 | [Stat3 · 42](plots/t-Path.png) |
| [G400-Noise · 观测噪声](../methods/t-G400-Noise.md) | 否·独立门控 | 独立门控 | 组内 | 0.705500 | [Stat3 · 42](plots/t-G400-Noise.png) |
| [CD · 组内一致性与解耦](../methods/t-CD.md) | 否·训练调整 | 训练·一致性 | 组内 | 0.705389 | [Stat3 · 42](plots/t-CD.png) |
| [C · 组内一致性](../methods/t-C.md) | 否·训练调整 | 训练·一致性 | 组内 | 0.703104 | [Stat3 · 42](plots/t-C.png) |
| [FlipEdge · 反向边](../methods/t-FlipEdge.md) | 否·训练调整 | 训练·换靶约束 | 组内 | 0.701413 | [Stat3 · 42](plots/t-FlipEdge.png) |
| [ZeroEdge · 去掉实测差分](../methods/t-ZeroEdge.md) | 否·训练调整 | 训练·换靶约束 | 组内 | 0.701002 | [Stat3 · 42](plots/t-ZeroEdge.png) |
| [EdgeID · 换靶差分＋靶点方向](../methods/t-EdgeID.md) | 否·训练调整 | 训练·换靶约束 | 组内 | 0.700618 | [Stat3 · 42](plots/t-EdgeID.png) |
| [FlatEdge · 固定边权](../methods/t-FlatEdge.md) | 否·训练调整 | 训练·换靶约束 | 组内 | 0.699916 | [Stat3 · 42](plots/t-FlatEdge.png) |
| [Edge · 换靶差分](../methods/t-Edge.md) | 否·训练调整 | 训练·换靶约束 | 组内 | 0.699875 | [Stat3 · 42](plots/t-Edge.png) |
| [UV-Reverse · 互补反向](../methods/t-UV-Reverse.md) | 否·训练调整 | 训练·组合约束 | 组内 | 0.699846 | [Stat3 · 42](plots/t-UV-Reverse.png) |
| [G400-Constant · 常数门控](../methods/t-G400-Constant.md) | 否·独立门控 | 独立门控 | 组内 | 0.699511 | [Stat3 · 42](plots/t-G400-Constant.png) |
| [G80-Constant · 常数门控](../methods/t-G80-Constant.md) | 否·独立门控 | 独立门控 | 组内 | 0.698512 | [Stat3 · 42](plots/t-G80-Constant.png) |
| [G80-Noise · 观测噪声](../methods/t-G80-Noise.md) | 否·独立门控 | 独立门控 | 组内 | 0.698442 | [Stat3 · 42](plots/t-G80-Noise.png) |
| [G400H-Noise · 观测噪声](../methods/t-G400H-Noise.md) | 否·输出融合 | ⑤后 等权融合 | 组内 | 0.698393 | [Stat3 · 42](plots/t-G400H-Noise.png) |
| [UV-NoCross · 去除内积](../methods/t-UV-NoCross.md) | 否·训练调整 | 训练·组合约束 | 组内 | 0.698244 | [Stat3 · 42](plots/t-UV-NoCross.png) |
| [G400H-WrongTarget · 练习标签错位](../methods/t-G400H-WrongTarget.md) | 否·输出融合 | ⑤后 等权融合 | 组内 | 0.698071 | [Stat3 · 42](plots/t-G400H-WrongTarget.png) |
| [G80H-WrongTarget · 练习标签错位](../methods/t-G80H-WrongTarget.md) | 否·输出融合 | ⑤后 等权融合 | 组内 | 0.697865 | [Stat3 · 42](plots/t-G80H-WrongTarget.png) |
| [G400-ScrambledNoise · 不确定性错位](../methods/t-G400-ScrambledNoise.md) | 否·独立门控 | 独立门控 | 组内 | 0.695744 | [Stat3 · 42](plots/t-G400-ScrambledNoise.png) |
| [G400H-ScrambledNoise · 不确定性错位](../methods/t-G400H-ScrambledNoise.md) | 否·输出融合 | ⑤后 等权融合 | 组内 | 0.695312 | [Stat3 · 42](plots/t-G400H-ScrambledNoise.png) |
| [G400H-Constant · 常数门控](../methods/t-G400H-Constant.md) | 否·输出融合 | ⑤后 等权融合 | 组内 | 0.695200 | [Stat3 · 42](plots/t-G400H-Constant.png) |
| [G80H-Constant · 常数门控](../methods/t-G80H-Constant.md) | 否·输出融合 | ⑤后 等权融合 | 组内 | 0.694991 | [Stat3 · 42](plots/t-G80H-Constant.png) |
| [G80H-Noise · 观测噪声](../methods/t-G80H-Noise.md) | 否·输出融合 | ⑤后 等权融合 | 组内 | 0.694961 | [Stat3 · 42](plots/t-G80H-Noise.png) |
| [MeanID · 共同均值＋靶点方向](../methods/t-MeanID.md) | 否·训练调整 | 训练·均值约束 | 组内 | 0.694738 | [Stat3 · 42](plots/t-MeanID.png) |
| [Mean · 共同均值](../methods/t-Mean.md) | 否·训练调整 | 训练·均值约束 | 组内 | 0.694619 | [Stat3 · 42](plots/t-Mean.png) |
| [G400H-Joint · 联合门控](../methods/t-G400H-Joint.md) | 否·输出融合 | ⑤后 等权融合 | 组内 | 0.694397 | [Stat3 · 42](plots/t-G400H-Joint.png) |
| [Center · 三靶共同中心](../methods/t-Center.md) | 否·训练调整 | 训练·参照约束 | 组内 | 0.693939 | [Stat3 · 42](plots/t-Center.png) |
| [UV-Cycle · 互补错位](../methods/t-UV-Cycle.md) | 否·训练调整 | 训练·组合约束 | 组内 | 0.693326 | [Stat3 · 42](plots/t-UV-Cycle.png) |
| [G80H-ScrambledNoise · 不确定性错位](../methods/t-G80H-ScrambledNoise.md) | 否·输出融合 | ⑤后 等权融合 | 组内 | 0.693234 | [Stat3 · 42](plots/t-G80H-ScrambledNoise.png) |
| [Sign-Dampen · 抑制弱证据](../methods/t-Sign-Dampen.md) | 否·训练调整 | 训练·方向或幅度 | 组内 | 0.693189 | [Stat3 · 42](plots/t-Sign-Dampen.png) |
| [G400-Joint · 联合门控](../methods/t-G400-Joint.md) | 否·独立门控 | 独立门控 | 组内 | 0.693006 | [Stat3 · 42](plots/t-G400-Joint.png) |
| [ToZero · 改用零效应](../methods/t-ToZero.md) | 否·训练调整 | 训练·参照约束 | 组内 | 0.692903 | [Stat3 · 42](plots/t-ToZero.png) |
| [G80H-Joint · 联合门控](../methods/t-G80H-Joint.md) | 否·输出融合 | ⑤后 等权融合 | 组内 | 0.692859 | [Stat3 · 42](plots/t-G80H-Joint.png) |
| [G80H-Disagreement · 候选偏离](../methods/t-G80H-Disagreement.md) | 否·输出融合 | ⑤后 等权融合 | 组内 | 0.692711 | [Stat3 · 42](plots/t-G80H-Disagreement.png) |
| [G400H-Disagreement · 候选偏离](../methods/t-G400H-Disagreement.md) | 否·输出融合 | ⑤后 等权融合 | 组内 | 0.692675 | [Stat3 · 42](plots/t-G400H-Disagreement.png) |
| [Raw · 未缩放差分](../methods/t-Raw.md) | 否·训练调整 | 训练·差值约束 | 组内 | 0.692501 | [Stat3 · 42](plots/t-Raw.png) |
| [Sign-Reverse · 预计方向反转](../methods/t-Sign-Reverse.md) | 否·训练调整 | 训练·方向或幅度 | 组内 | 0.692304 | [Stat3 · 42](plots/t-Sign-Reverse.png) |
| [Sign-Flat · 等强度](../methods/t-Sign-Flat.md) | 否·训练调整 | 训练·方向或幅度 | 组内 | 0.691837 | [Stat3 · 42](plots/t-Sign-Flat.png) |
| [G400-WrongTarget · 练习标签错位](../methods/t-G400-WrongTarget.md) | 否·独立门控 | 独立门控 | 组内 | 0.691761 | [Stat3 · 42](plots/t-G400-WrongTarget.png) |
| [G80-ScrambledNoise · 不确定性错位](../methods/t-G80-ScrambledNoise.md) | 否·独立门控 | 独立门控 | 组内 | 0.691254 | [Stat3 · 42](plots/t-G80-ScrambledNoise.png) |
| [G80-WrongTarget · 练习标签错位](../methods/t-G80-WrongTarget.md) | 否·独立门控 | 独立门控 | 组内 | 0.691221 | [Stat3 · 42](plots/t-G80-WrongTarget.png) |
| [Sign-Permute · 权重错位](../methods/t-Sign-Permute.md) | 否·训练调整 | 训练·方向或幅度 | 组内 | 0.690894 | [Stat3 · 42](plots/t-Sign-Permute.png) |
| [G80-Joint · 联合门控](../methods/t-G80-Joint.md) | 否·独立门控 | 独立门控 | 组内 | 0.690633 | [Stat3 · 42](plots/t-G80-Joint.png) |
| [G80-Disagreement · 候选偏离](../methods/t-G80-Disagreement.md) | 否·独立门控 | 独立门控 | 组内 | 0.690349 | [Stat3 · 42](plots/t-G80-Disagreement.png) |
| [G400-Disagreement · 候选偏离](../methods/t-G400-Disagreement.md) | 否·独立门控 | 独立门控 | 组内 | 0.690186 | [Stat3 · 42](plots/t-G400-Disagreement.png) |
| [Opposite · 反向强度](../methods/t-Opposite.md) | 否·训练调整 | 训练·参照约束 | 组内 | 0.690093 | [Stat3 · 42](plots/t-Opposite.png) |
| [UV-JointUV · 联合约束](../methods/t-UV-JointUV.md) | 否·训练调整 | 训练·组合约束 | 组内 | 0.688208 | [Stat3 · 42](plots/t-UV-JointUV.png) |
| [RawEdge · 保留全幅差分](../methods/t-RawEdge.md) | 否·训练调整 | 训练·换靶约束 | 组内 | 0.688183 | [Stat3 · 42](plots/t-RawEdge.png) |
| [Weight · 整项调权](../methods/t-Weight.md) | 否·训练调整 | 训练·差值约束 | 组内 | 0.687909 | [Stat3 · 42](plots/t-Weight.png) |
| [Sign-Together · 方向与幅度](../methods/t-Sign-Together.md) | 否·训练调整 | 训练·方向或幅度 | 组内 | 0.687261 | [Stat3 · 42](plots/t-Sign-Together.png) |
| [StartPath · 起点参照 · 原始路径](../methods/t-StartPath.md) | 否·训练调整 | 训练·差值约束 | 组内 | 0.687255 | [Stat3 · 42](plots/t-StartPath.png) |
| [UV-Complement · 互补配对](../methods/t-UV-Complement.md) | 否·训练调整 | 训练·组合约束 | 组内 | 0.686362 | [Stat3 · 42](plots/t-UV-Complement.png) |
| [StartFlip · 起点参照 · 反向路径](../methods/t-StartFlip.md) | 否·训练调整 | 训练·差值约束 | 组内 | 0.683685 | [Stat3 · 42](plots/t-StartFlip.png) |
| [UV-Curvature · 阶数曲率](../methods/t-UV-Curvature.md) | 否·训练调整 | 训练·组合约束 | 组内 | 0.681546 | [Stat3 · 42](plots/t-UV-Curvature.png) |
| [StartFix · 起点参照 · 校正路径](../methods/t-StartFix.md) | 否·训练调整 | 训练·差值约束 | 组内 | 0.681178 | [Stat3 · 42](plots/t-StartFix.png) |
| [Start0 · 起点参照 · 无差分](../methods/t-Start0.md) | 否·训练调整 | 训练·差值约束 | 组内 | 0.681045 | [Stat3 · 42](plots/t-Start0.png) |
| [Guard · 整项校正调权](../methods/t-Guard.md) | 否·训练调整 | 训练·差值约束 | 组内 | 0.680223 | [Stat3 · 42](plots/t-Guard.png) |
| [ProjectBoth · 梯度投影 · 双靶与三靶](../methods/t-ProjectBoth.md) | 否·训练调整 | 训练·梯度投影 | 组内 | 0.679880 | [Stat3 · 42](plots/t-ProjectBoth.png) |
| [ProjectPair · 梯度投影 · 仅双靶](../methods/t-ProjectPair.md) | 否·训练调整 | 训练·梯度投影 | 组内 | 0.679878 | [Stat3 · 42](plots/t-ProjectPair.png) |
| [ProjectTriple · 梯度投影 · 仅三靶](../methods/t-ProjectTriple.md) | 否·训练调整 | 训练·梯度投影 | 组内 | 0.679872 | [Stat3 · 42](plots/t-ProjectTriple.png) |
| [Off · 普通微调](../methods/t-Off.md) | 否·训练调整 | 训练·微调 | 组内 | 0.679870 | [Stat3 · 42](plots/t-Off.png) |
| [ID · 靶点方向](../methods/t-ID.md) | 否·训练调整 | 训练·方向或幅度 | 组内 | 0.679865 | [Stat3 · 42](plots/t-ID.png) |
| [ReverseID · 反向可见标签](../methods/t-ReverseID.md) | 否·训练调整 | 训练·方向或幅度 | 组内 | 0.679792 | [Stat3 · 42](plots/t-ReverseID.png) |
| [Sign-Uniform · 背景等权](../methods/t-Sign-Uniform.md) | 否·训练调整 | 训练·方向或幅度 | 组内 | 0.678845 | [Stat3 · 42](plots/t-Sign-Uniform.png) |
| [Sign-Evidence · 方向支持](../methods/t-Sign-Evidence.md) | 否·训练调整 | 训练·方向或幅度 | 组内 | 0.676400 | [Stat3 · 42](plots/t-Sign-Evidence.png) |
| [Base · 组内原版](../methods/t-Base.md) | 原版 | 原版参照 | 组内 | 0.674956 | [Stat3 · 42](plots/t-Base.png) |
| [GuideShuffle · 引导编号错位](../methods/label-GuideShuffle.md) | 是·引导打乱 | ①＋③ 协变量 | 额外标签 | 0.671044 | [Stat3 · 42](plots/label-GuideShuffle.png) |
| [TransferAux · 只学组合的辅助网络](../methods/t-TransferAux.md) | 否·输出融合 | ⑤后 辅助融合 | 组内 | 0.670248 | [Stat3 · 42](plots/t-TransferAux.png) |
| [Base · 原版 · 标签实验](../methods/label-Base.md) | 原版 | 原版参照 | 额外标签 | 0.670159 | [Stat3 · 42](plots/label-Base.png) |
| [Guide · 引导编号](../methods/label-Guide.md) | **是·仅训练** | ①＋③ 协变量 | 额外标签 | 0.669957 | [Stat3 · 42](plots/label-Guide.png) |
| [DepthShuffle · 对照测序深度错位](../methods/label-DepthShuffle.md) | 是·深度打乱 | ①＋③ 协变量 | 额外标签 | 0.669457 | [Stat3 · 42](plots/label-DepthShuffle.png) |
| [Depth · 对照测序深度](../methods/label-Depth.md) | **是·预测使用** | ①＋③ 协变量 | 额外标签 | 0.668221 | [Stat3 · 42](plots/label-Depth.png) |
| [Null0_All · 验证规则](../methods/sel-Null0_All.md) | 否·只选轮次 | 验证选轮 | 验证选轮 | 0.714215 | [Stat3 · 42](plots/sel-Null0_All.png) |
| [Null0_Single · 验证规则](../methods/sel-Null0_Single.md) | 否·只选轮次 | 验证选轮 | 验证选轮 | 0.711431 | [Stat3 · 42](plots/sel-Null0_Single.png) |
| [Null0_Count · 验证规则](../methods/sel-Null0_Count.md) | 否·只选轮次 | 验证选轮 | 验证选轮 | 0.711180 | [Stat3 · 42](plots/sel-Null0_Count.png) |
| [Null0_Pool · 验证规则](../methods/sel-Null0_Pool.md) | 否·只选轮次 | 验证选轮 | 验证选轮 | 0.710998 | [Stat3 · 42](plots/sel-Null0_Pool.png) |
| [Null0_Center · 验证规则](../methods/sel-Null0_Center.md) | 否·只选轮次 | 验证选轮 | 验证选轮 | 0.708845 | [Stat3 · 42](plots/sel-Null0_Center.png) |
| [G400V-ScrambledNoise · 不确定性错位](../methods/t-G400V-ScrambledNoise.md) | 否·输出融合 | ⑤后 验证定权 | 组内 | 0.688937 | [Stat3 · 42](plots/t-G400V-ScrambledNoise.png) |
| [G400V-Joint · 联合门控](../methods/t-G400V-Joint.md) | 否·输出融合 | ⑤后 验证定权 | 组内 | 0.688601 | [Stat3 · 42](plots/t-G400V-Joint.png) |
| [G400V-Noise · 观测噪声](../methods/t-G400V-Noise.md) | 否·输出融合 | ⑤后 验证定权 | 组内 | 0.688360 | [Stat3 · 42](plots/t-G400V-Noise.png) |
| [G400V-NoTeacher · 去除辅助预测](../methods/t-G400V-NoTeacher.md) | 否·输出融合 | ⑤后 验证定权 | 组内 | 0.687202 | [Stat3 · 42](plots/t-G400V-NoTeacher.png) |
| [G400V-Disagreement · 候选偏离](../methods/t-G400V-Disagreement.md) | 否·输出融合 | ⑤后 验证定权 | 组内 | 0.687115 | [Stat3 · 42](plots/t-G400V-Disagreement.png) |
| [G80V-NoTeacher · 去除辅助预测](../methods/t-G80V-NoTeacher.md) | 否·输出融合 | ⑤后 验证定权 | 组内 | 0.686773 | [Stat3 · 42](plots/t-G80V-NoTeacher.png) |
| [G80V-ScrambledNoise · 不确定性错位](../methods/t-G80V-ScrambledNoise.md) | 否·输出融合 | ⑤后 验证定权 | 组内 | 0.686137 | [Stat3 · 42](plots/t-G80V-ScrambledNoise.png) |
| [G80V-Joint · 联合门控](../methods/t-G80V-Joint.md) | 否·输出融合 | ⑤后 验证定权 | 组内 | 0.686128 | [Stat3 · 42](plots/t-G80V-Joint.png) |
| [G80V-Disagreement · 候选偏离](../methods/t-G80V-Disagreement.md) | 否·输出融合 | ⑤后 验证定权 | 组内 | 0.685807 | [Stat3 · 42](plots/t-G80V-Disagreement.png) |
| [G400V-Constant · 常数门控](../methods/t-G400V-Constant.md) | 否·输出融合 | ⑤后 验证定权 | 组内 | 0.685489 | [Stat3 · 42](plots/t-G400V-Constant.png) |
| [G80V-Constant · 常数门控](../methods/t-G80V-Constant.md) | 否·输出融合 | ⑤后 验证定权 | 组内 | 0.685297 | [Stat3 · 42](plots/t-G80V-Constant.png) |
| [G80V-Noise · 观测噪声](../methods/t-G80V-Noise.md) | 否·输出融合 | ⑤后 验证定权 | 组内 | 0.685246 | [Stat3 · 42](plots/t-G80V-Noise.png) |
| [G400V-WrongTarget · 练习标签错位](../methods/t-G400V-WrongTarget.md) | 否·输出融合 | ⑤后 验证定权 | 组内 | 0.684944 | [Stat3 · 42](plots/t-G400V-WrongTarget.png) |
| [G80V-WrongTarget · 练习标签错位](../methods/t-G80V-WrongTarget.md) | 否·输出融合 | ⑤后 验证定权 | 组内 | 0.684863 | [Stat3 · 42](plots/t-G80V-WrongTarget.png) |
| [Sign-Off · 普通微调](../methods/t-Sign-Off.md) | 否·训练调整 | 训练·微调 | 组内 | 0.679870 | [Stat3 · 42](plots/t-Sign-Off.png) |
| [UV-Off · 普通微调](../methods/t-UV-Off.md) | 否·训练调整 | 训练·微调 | 组内 | 0.679870 | [Stat3 · 42](plots/t-UV-Off.png) |
| [Off_All · 验证规则](../methods/sel-Off_All.md) | 否·只选轮次 | 验证选轮 | 验证选轮 | 0.679870 | [Stat3 · 42](plots/sel-Off_All.png) |
| [Off_Pool · 验证规则](../methods/sel-Off_Pool.md) | 否·只选轮次 | 验证选轮 | 验证选轮 | 0.679043 | [Stat3 · 42](plots/sel-Off_Pool.png) |
| [Off_Single · 验证规则](../methods/sel-Off_Single.md) | 否·只选轮次 | 验证选轮 | 验证选轮 | 0.679001 | [Stat3 · 42](plots/sel-Off_Single.png) |
| [Off_Count · 验证规则](../methods/sel-Off_Count.md) | 否·只选轮次 | 验证选轮 | 验证选轮 | 0.678969 | [Stat3 · 42](plots/sel-Off_Count.png) |
| [Off_Center · 验证规则](../methods/sel-Off_Center.md) | 否·只选轮次 | 验证选轮 | 验证选轮 | 0.677288 | [Stat3 · 42](plots/sel-Off_Center.png) |
