# LatentAdditive · GSE90063 单靶零测

[20 项总表](#ranking) · [旧方法逐项对照](inside/mapping.md) · [六种子联合训练](inside/follow.md#score) · [同组合减量](inside/volume.md) · [从第一轮接入](inside/first.md) · [少细胞复核](inside/small.md) · [预测与损失曲线](inside/plots.md) · [原版与新增模块](#backbone) · [五项指标](inside/metrics.md) · [训练与划分](inside/protocol.md) · [代码与复算](inside/reproduce.md) · [改造前的固定版本](https://github.com/myc961/latent-additive-neural-ablations/tree/9e96495e6906b113d3de3482a1909469ef82bc25)

<a id="ranking"></a>

## 20 项主干改造 · GSE90063 零测 · ATE-Pearson

**从第一轮一起训练**　[Flat](inside/methods/Flat.md#joint-result) 在初始三种子下相对原版变化 +0.020193，追加三种子下变化 +0.010466。合并六种子后，原版 **0.676393**，Flat **0.691722**（+0.015330），6/6 个种子和 10/12 个方向上升。按合并均分，最高项为 Flat（0.691722）。[19 种接法与等权门控、原版](inside/follow.md#score) · [五项指标](inside/follow.md#all)

**分支提供了什么**　Flat 与同参数量的 Null0 相差 +0.003089，与基因权重错位对照 Permute 相差 +0.00092496。Null0 同时去掉参照并把自身特征系数固定为 1。总增量还包含联合训练改变原版参数的影响。[同一权重关闭分支及门控消融](inside/follow.md#mechanism) · [分组权重与参照的实际差异](inside/strengths.md)

**从已训练权重继续微调时，20 项都没有超过同预算普通微调。** 此处种子与联合训练部分不同。微调前的六种子原版为 **0.674956**，原版继续训练为 **0.679870**，单加模块最高的 [Half](inside/methods/Half.md) 为 **0.679826**。相对原版提高 0.004870，相对同预算微调低 0.000044。每项有 30/72 次选中第 0 步，预测与原版相同。[逐次核对主干和分支](inside/paths.md)

**继续使用对应的旧损失时，18 项中有 17 项在加模块后均值上涨。** [ByBatch](inside/methods/ByBatch.md) 总分最高，模块增量 +0.000786。[Always](inside/methods/Always.md) 增量最大，为 +0.001101。固定在旧对照选出的步数时，Always 增量为 +0.000248。[查看选点带来的差异](inside/steps.md)

**门控对照**　[PathGate](inside/methods/PathGate80.md#joint-result) 在联合训练时相对原版提高 +0.012765，相对固定等权只高 +0.000319。减量 A 与 B 的门控和等权顺序相反。[对照实验](inside/volume.md) · [Flat 分种子结果](inside/follow.md#seeds)

### 从已训练权重继续微调

4 个三靶组分别轮换 3 个靶点，每个方向 6 个种子，每折 2,000 个基因。按「只加模块」的未取整分数从高到低排列。**空格表示没有同损失对照**。末列只比较同损失、同起点、同预算是否加模块。[未取整表格](inside/data/ranking.csv)

| 主干模块 | 特征处理或对照 | 旧序 | 只加模块 ↑ | 较普通微调 | 旧损失 | 旧损失＋模块 ↑ | 较旧损失 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [Half](inside/methods/Half.md) | 固定强度 0.5 | 16 | 0.679826 | −0.000044 | 0.711296 | 0.711346 | +0.000050 |
| [NullPath](inside/methods/NullPath.md) | 未校正差分 | 17 | 0.679809 | −0.000062 | 0.710294 | 0.710730 | +0.000435 |
| [Flip](inside/methods/Flip.md) | 反向差分对照 | 18 | 0.679796 | −0.000075 | 0.710128 | 0.710714 | +0.000586 |
| [Tie](inside/methods/Tie.md) | 纯搭档对照 | 19 | 0.679796 | −0.000075 | 0.709691 | 0.710281 | +0.000589 |
| [Swap](inside/methods/Swap.md) | 替换一致性 | 20 | 0.679796 | −0.000075 | 0.709682 | 0.710271 | +0.000589 |
| [ByBatch](inside/methods/ByBatch.md) | 批次内参照 | 3 | 0.679776 | −0.000094 | 0.714979 | 0.715765 | +0.000786 |
| [Support](inside/methods/Support.md) | 全局自适应强度 | 10 | 0.679776 | −0.000095 | 0.713935 | 0.714808 | +0.000873 |
| [Precision](inside/methods/Precision.md) | 搭档精度加权 | 4 | 0.679776 | −0.000095 | 0.714630 | 0.714711 | +0.000081 |
| [Random](inside/methods/Random.md) | 随机分组对照 | 15 | 0.679775 | −0.000095 | 0.713812 | 0.714722 | +0.000909 |
| [Decile](inside/methods/Decile.md) | 按表达量分组 | 14 | 0.679775 | −0.000096 | 0.713851 | 0.714684 | +0.000833 |
| [Permute](inside/methods/Permute.md) | 权重错位对照 | 12 | 0.679775 | −0.000096 | 0.713860 | 0.714804 | +0.000944 |
| [LeaveOne](inside/methods/LeaveOne.md) | 分组时排除自身 | 13 | 0.679775 | −0.000096 | 0.713859 | 0.714687 | +0.000829 |
| [Flat](inside/methods/Flat.md) | 统一强度对照 | 11 | 0.679775 | −0.000096 | 0.713885 | 0.714817 | +0.000932 |
| [Individual](inside/methods/Individual.md) | 逐基因估权 | 5 | 0.679774 | −0.000096 | 0.714548 | 0.714490 | −0.000057 |
| [PathGate80](inside/methods/PathGate80.md) | 路径门控 · 80 步 | 1 | 0.679771 | −0.000100 |  |  |  |
| [PathGate400](inside/methods/PathGate400.md) | 路径门控 · 400 步 | 2 | 0.679771 | −0.000100 |  |  |  |
| [Null0](inside/methods/Null0.md) | 无差分对照 | 7 | 0.679771 | −0.000100 | 0.714215 | 0.714514 | +0.000299 |
| [NullFlip](inside/methods/NullFlip.md) | 反向对照 | 6 | 0.679771 | −0.000100 | 0.714462 | 0.714768 | +0.000305 |
| [NullFix](inside/methods/NullFix.md) | 校正差分 | 9 | 0.679770 | −0.000100 | 0.714015 | 0.714361 | +0.000347 |
| [Always](inside/methods/Always.md) | 固定强度 1 | 8 | 0.679770 | −0.000100 | 0.714056 | 0.715158 | +0.001101 |

[逐项查看原来做什么、现在加在哪一步](inside/mapping.md)。旧序指[原榜前 20 项](https://github.com/myc961/latent-additive-neural-ablations/blob/9e96495e6906b113d3de3482a1909469ef82bc25/README.md#ranking)。PathGate80 和 PathGate400 共用一个网络和同一条训练轨迹，分别在前 80 和 400 步内选点。其余配置均用 40 步。普通微调在三个预算下选中的模型相同。随机、反向和打乱项保留为对照。20 行包含两种门控预算，覆盖 19 种接法或设置。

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

<a id="labels"></a>

<a id="retained-inputs"></a>

## 原有的主干改动 · 3 个种子

沿用 42、314、2718 的历史记录。三种子原版与上方六种子原版分开配对，两个打乱项只用于对照。

| 保留配置 | ① 输入 → ③ 线性投影相加 | ATE-Pearson ↑ | 较同三种子原版 |
| --- | --- | ---: | ---: |
| [GuideShuffle](methods/label-GuideShuffle.md) | 引导编号打乱对照 | 0.671044 | +0.000885 |
| [Base](methods/label-Base.md) | 同三种子原版 | 0.670159 | 参照 |
| [Guide](methods/label-Guide.md) | 引导编号投影，仅训练时输入 | 0.669957 | −0.000202 |
| [DepthShuffle](methods/label-DepthShuffle.md) | 深度打乱对照 | 0.669457 | −0.000703 |
| [Depth](methods/label-Depth.md) | 对照深度投影，参与预测 | 0.668221 | −0.001938 |

<a id="backbone"></a>

## 两路输入如何得到表达预测

**① 对照与扰动输入 → ② 两个 MLP 提取特征 → ③ 逐维相加 → ④ 原 MLP 解码 → ⑤ 扰动后基因表达**

新增分支放在 **② 与 ③ 之间**，只给单靶的扰动向量加一个 32 维的修正向量。G80 和 G400 只提供构造四条路径的思路。旧独立门控的权重和预测都没有进入新模型。[作者原图与本项目公式](inside/design.md) · [前向代码](inside/code/inside.py) · [关闭分支与梯度核验](inside/protocol.md#checks) · [用 2,142 份选中权重核对原解码器](inside/paths.md)

![同一原版双编码和解码链上的内部残差](inside/plots/architecture.png)

## 训练与还原效果

例图为第 1 组 Stat3 的固定示例。每行左侧比较实测与预测的表达变化，右侧显示对应的训练和验证记录。每张图的两个种子都单独标分。各表均覆盖 12 个方向。示例只显示两个种子和一个方向，不能直接与跨方向均值对照。

[全部图与损失曲线](inside/plots.md) · [从第一轮加入 Flat](inside/plots/first/joint-Flat.png) · [只加 Half](inside/plots/main/primary-Half.png) · [保留损失再加 ByBatch](inside/plots/main/legacy-ByBatch.png) · [普通微调](inside/plots/main/control-Off40.png)

![从第一轮加入 Flat 的第 1 组 Stat3 预测和训练曲线](inside/plots/first/joint-Flat.png)

原有成绩参与了方案筛选，各方向之间也有重复的靶点。以上为探索性配对比较。分数改善只能说明对应设置的样本均值变化，仍需要独立数据验证泛化。
