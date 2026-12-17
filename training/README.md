# 如何核对结果与实现

> 本页保存旧版实验记录。[查看当前主干实验](../README.md#ranking)。

[首页](../README.md#ranking) · [方法来源](../methods/README.md) · [实现摘录](source/README.md) · [评估协议](../protocol/README.md)

[核对主干改动和独立门控](../methods/module-audit.md) · [123 行逐项判定](../data/locations.csv)

## 从一个分数查到对应的训练记录

以 GSE90063 第 1 组 Stat3 零测、种子 42 为例。先打开 [组内原版](../gallery/plots/t-Base.png)、[独立门控](../gallery/plots/t-G80-NoTeacher.png) 和 [等权融合](../gallery/plots/t-G80H-NoTeacher.png)。每张图左侧用同一批测试细胞汇总出的实测效应与该次预测作比较，右侧显示同一次拟合的训练和验证记录。此例只有一个方向与一个种子。首页的均分涉及多个方向和种子。

Python 3.10 或更高版本，建议用独立环境。项目根目录下执行以下命令。

```bash
python -m pip install -r requirements.txt
python scripts/check.py
python scripts/trace.py
python scripts/plot.py --select t-Base t-G80-NoTeacher t-G80H-NoTeacher
```

- `scripts/check.py` 核对文件指纹、样本划分统计、每次评分的配对关系、均值、种子差值、训练曲线及归档示例的逐基因分数。请保持 Python 断言开启。
- `scripts/trace.py` 默认把组内原版 Base 的每个训练轮次写入 `reproduced/curves`。用 `--model G80-NoTeacher`、`--model G80H-NoTeacher` 或 `--seed 314` 切换记录。训练目标不完全相同，比较前请核对 `kind` 和 `rule`。
- `scripts/plot.py` 的图保存在 `reproduced`。省略 `--select` 可画该设置已收录的全部示例。其他示例可用 `--dataset GSE211862 --budget full` 切换，例子为第 1 组 Ascl1。每种设置内各图共用坐标范围与密度色阶。
- VS Code 可打开根目录下的 `深度学习实验复算.code-workspace`，选择已安装依赖的 Python 解释器。F5 默认核验文件与划分，可切换至「07 · 执行完整复算」。

## 按原始键回查

| 文件 | 用途 |
|---|---|
| [三靶划分](../data/triplets.csv) | 检查组内训练、验证和测试的细胞数及目标单靶的可见性 |
| [单次分数](../data/runs.csv.gz) | 用 `scope, model, unit, seed, draw` 定位。配对参照由 `reference_scope, reference` 和相同的后三项指定 |
| [汇总结果](../data/summary.csv) | 按训练范围、数据集、设置、配置汇总。记录未取整的均值与配对差 |
| [训练日志索引](../data/trace-index.csv.gz) | 用 `trace` 找到相应的压缩文件及日志条目。同一模型权重的不同读出可共享一条训练记录 |
| [效果向量索引](../data/effect-index.csv) | 每个问题对应一个文件。通过 `phash` 找到预测行，`yhash` 用于检查实测答案一致性 |
| [复核误差](../data/audit.csv) | 各阶段由向量重算的指标与原始分数对照。重复配对仅保留一份 |

### 完整向量的复算

仓库内含代表性问题的 [逐基因向量](../data/examples)。复核全部 63,216 条评分时，从[归档版本](https://github.com/myc961/latent-additive-neural-ablations/releases/tag/gse90063-20261217)取得[清单](../data/archives.csv)列出的 16 个分组向量包，放在同一个目录，无须解压。归档版本覆盖的实验范围更宽，脚本只选取当前评分表中的预测。

```bash
python scripts/check.py --effects ./artifacts
```

索引中的 `n_runs` 与 `n_vectors` 只统计当前表，`archive_bytes` 与 `archive_sha256` 指向原始归档中的 NPZ。程序检查每个 NPZ 的 SHA-256、基因数量与顺序相关的向量指纹，再对同一条实测效应向量 `y` 和每条预测 `p` 计算指标。`key` 对应 `p` 的行，`genes` 对应列。保存的是按条件汇总的表达变化，文件没有逐细胞表达矩阵或细胞条码。

## 补充代码单元测试

下列历史分支保留代码和设计出处，仅用于实现核对。主页排名和当前数据表仅包含组内实验。可直接跳到[组内训练和门控源码摘录](source/README.md)。

### 扰动特征分支

[分支代码](branches.py) 保留实验中的结构和查询函数，去除了本机目录与环境导入。另可查看 [实际训练循环](source/s9-fit.md)、[原版的构造与对照抽取](source/s4-train.md)、[独立数值核对](source/s9-recheck.md)、[测试读出](source/s9-score.md) 和 [完整实现索引](source/README.md)。[源文件指纹](sources.csv) 记录每段代码的起止行和哈希，便于追踪各阶段的改动。

| 比较 | 只改变的部分 | 要检查的问题 |
|---|---|---|
| Count 对 MLoRE | 在同一组专家内按不同训练细胞数混合组合表示和成员表示 | 少量样本下，共享成员信息有没有帮助 |
| Count 对 Fixed、Member | 固定混合比例，或只用成员和 | 收益能否归给按细胞数自适应 |
| Vector 对 Wukong | 276 个成对内积特征改为 16 维成对乘积的和 | 将不同组合映射到同一组交互特征能否提高零测成绩 |
| Vector 对 Wide | 将读出隐藏层从 64 扩至 411，使新增参数接近旧支路 | 增益是否依赖参数规模 |
| Vector 对三套 VecPerm | 保留主干的标签，只打乱交互支路内同阶、近似细胞数的组合标签映射 | 模型是否利用真实的搭配关系 |

每次只启用一个分支。新分支加到扰动编码器的 32 维输出，再与对照编码相加，最后经原解码器预测 2,000 个基因。模型有 24 个扰动标签位。训练时以批次为条件抽取对照。优化器 Adam，学习率 0.0003，权重衰减 0.00000001，批量 128，按最低验证 MSE 选轮。若连续 50 轮没有下降则停止，最多 2,500 轮。此参数只描述周四的独立消融。

Count 的组合权重取不同训练细胞数除以该数加 20，重复填回的训练槽不重复计数。Fixed 使用同一折按多靶训练槽加权的平均权重，Member 只使用成员和。Vector 的成对交互输入在单靶和对照时均为零。若单靶预测改变，变化依赖共同训练时主干参数的更新。

另装 PyTorch 后可以运行 `python training/smoke.py`，在 CPU 上检查维数、参数量、组合权重、错位、交互等式和梯度。检查使用枚举标签，不生成任何实验分数。实际训练采用 CUDA 和对应版本的上游 [PerturBench](https://proceedings.neurips.cc/paper_files/paper/2025/hash/8aee537279a66ced96319dfca3c00002-Abstract-Datasets_and_Benchmarks_Track.html) 主干。

### 表达特征分支

[配对输入与投影](paired_features.py) 中的 make、design、PairFeatures、downstream、estimate 与本机训练函数等价。除主依赖外，另需安装 SciPy、PyTorch。执行以下命令检查输入形状、复数等式、初值、参数量和梯度。

~~~bash
python training/paired_features.py
~~~

make(z, tr) 使用已经过滤的训练数据。z 的 x 是行对应训练位置、列对应 2,000 个基因的表达矩阵，c 是条件编号，b 是批次编号，dose 为条件与 24 个扰动标签的多热矩阵，names、batch 分别保存条件和批次名称。条件 0 为对照，1 到 24 依次对应单靶。tr 每个位置存放原始细胞索引，用于合并重复抽样。训练前排除所有隐藏单靶、验证和测试细胞。调用 attach 时传入与原版相同初始化的主干，然后创建优化器。此 CPU 检查不输出实验精度。单次拟合使用的学习率与选轮策略和同日 MLoRE、Wukong 的独立消融一致。


## 复算范围

发布内容支持核对归档结果、逐轮记录、复画图形和测试新增分支。历史工程的本机数据路径、第三方环境、逐细胞输入、模型权重和训练调度没有打包。要从头训练，还需准备相同的特征顺序、原始扰动标签、批次、划分与抽样映射。文件匹配和曲线进入平台都不足以证明模型在其他靶点或数据集上也有优势。
