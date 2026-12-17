# 复算指标、导出曲线和重新训练

[首页](../README.md#ranking) · [分数](metrics.md) · [训练设置](protocol.md) · [模型原理](design.md) · [曲线索引](plots.md)

以下命令都在本仓库根目录运行。默认输出写入 reproduced。先按使用目的选择入口。校验表格只需要 NumPy。绘图还需要 Matplotlib。训练版采用 PyTorch 和 CUDA。

## 1　检查现有分数

```bash
python inside/code/verify.py
```

核对文件哈希，按逐方向记录重算汇总、配对差、固定步结果与选中模型，检查每条训练记录的步数和数值是否有限。从代表性基因向量再算五个分数。校验器不会启动训练。[主实验未取整表](data/ranking.csv) · [原始分数](data/main/cases.csv.gz) · [逐步记录](data/main/traces.csv.gz)

- 使用 Git 克隆或下载本仓库固定版本的完整文件。单独下载一页、自动改动文本换行会影响字节校验。可运行 `python inside/code/verify.py --tables-only` 单独核对数值。
- **范围**　公开数据包括逐次评分、训练与验证曲线、输入和输出指纹、重画示例图所需的聚合向量。本机保存了全部检查点和逐方向预测。仓库不包含逐细胞原始输入、全部训练权重或全部方向的逐基因预测。校验器不能从 Pearson 值还原缺失的点云。
- 旧表的参照数据和日志仍由 `python scripts/check.py` 单独核对。旧报告和当前排名的用途见[固定旧版](https://github.com/myc961/latent-additive-neural-ablations/tree/9e96495e6906b113d3de3482a1909469ef82bc25)。

<a id="curve"></a>

## 2　按方向导出损失曲线

每个命令都导出记录和 PNG。删除 `--plot` 可只生成 CSV。脚本用 trace 标识找回实际轨迹，若同一条门控轨迹被多个预算共用，只返回当前预算以内的部分。

```bash
python inside/code/extract_curve.py --phase primary --arm Half --seed 42 --out reproduced --plot
python inside/code/extract_curve.py --phase legacy --arm Always --unit zero__panel4__GSE90063_Maff --seed 314 --out reproduced --plot
python inside/code/extract_curve.py --mode first --phase joint --arm PathGate --seed 314 --out reproduced --plot
python inside/code/extract_curve.py --mode head --phase primary --arm PathGate80 --draw 1103 --seed 42 --out reproduced --plot
python inside/code/extract_curve.py --mode back --phase retained --arm ByBatch --draw 1217 --seed 42 --out reproduced --plot
```

可用的 unit 见[12 折索引](data/folds.csv)。例图固定使用 `zero__panel1__GSE90063_Stat3`。每条结果记录的键由训练场景、方向、种子、抽样号、实验阶段、配置和视图组成。[按方法直接查看图片](plots.md)

| 目录或字段 | 含义 |
| --- | --- |
| main / main3 | 全部可见训练细胞。前者六种子，后者只选相同的三个种子复算，不重新训练 |
| first | 从逐细胞训练第一轮接入。门控只对应 PathGate 一个名字 |
| head / back | 分别取哈希顺序前段、后段的不同组合细胞，抽样号 1103 或 1217 |
| retained | 两种减量下有匹配记录的 11 项同损失比较，mode 仍填 head 或 back |
| primary / control / legacy | 只加结构、预算或等权对照、保留旧辅助损失再加结构 |
| history / label / joint | 历史模型、已保留的标签改动与对照、逐细胞联合训练 |
| active / disabled / displaced / equal_at_query | 启用分支、同权重关闭、循环错位、临时改为等权 |
| selected / old / same_step | 减量同损失试验的验证选中结果、历史对照、固定在对照选点的结果 |

### 用示例向量重画图

```bash
python inside/code/plot_examples.py --input inside/data --mode main --out reproduced/main
python inside/code/plot_examples.py --input inside/data --mode first --out reproduced/first
python inside/code/plot_steps.py --input inside/data --out reproduced/summary
python inside/code/plot_groups.py --input inside/data --out reproduced/summary/comparison
```

### 全部向量复核的范围

本地用独立计算方法逐条复算了 28,944 条指标记录，覆盖主实验、从第一轮接入和减量复核，包含关闭分支等诊断视图。每次检查 2,000 个基因的顺序、实测和预测向量指纹，再用中心化后的单位向量内积计算相关系数，核对五项评分。[按折差异](data/vector-audit.csv) · [独立校验代码](code/recheck_vectors.py)

公开版本能复核各折记录数、预测指纹的数量、已披露示例向量和全部汇总。其余逐基因向量只在本机保留，因此本地复算表和第三方可直接重算的范围不同。方案指纹涵盖本地归档依赖和跨环境代码。[校验程序](code/verify.py) 检查已发布部分的文件指纹及所有训练清单，不会声称校验了未提供的文件。

## 3　从公开数据重建一个方向

旧项目只提供固定协议和基础数据处理。本次分支与训练程序在本仓库的 [inside/code](code)。训练代码只读取 `train.npz`、`cells.npz` 和必要的训练抽样映射。评分程序另行读取冻结的测试效应。

**准备依赖**　数据整理可在独立的 Python 环境中按[旧项目依赖](https://github.com/myc961/triplet-single-target-recovery-31/blob/242a016964e19dfebd79205663b4f61af85b877a/protocol/requirements.txt)安装。数据整理环境要求 NumPy 1.x。整理后的数组转到训练环境。本地训练记录为 Python 3.9.25、NumPy 2.0.2、PyTorch 2.8.0+cu128、CUDA 12.8、RTX 5070。验证过的图表环境为 Matplotlib 3.9.4。换设备或换版本时，先对照训练首轮和分组索引，训练结果可能有浮点差异。

在准备数据的环境中获取 GSE90063，固定协议版本，只构建第 1 组的 Stat3。

```bash
git clone https://github.com/myc961/triplet-single-target-recovery-31.git reproduced/benchmark
git -C reproduced/benchmark checkout --detach 242a016964e19dfebd79205663b4f61af85b877a
python -m pip install -r reproduced/benchmark/protocol/requirements.txt
python reproduced/benchmark/protocol/fetch.py --out reproduced/geo --dataset GSE90063
python reproduced/benchmark/protocol/prepare.py --raw reproduced/geo --out reproduced/matrices --panel 1 --case GSE90063_Stat3
```

切换到训练环境。以下适配器只载入已校验源码的 MLP、解码器和 LatentAdditive 类，沿用先前项目对训练框架的适配。依赖[上游原版模型](https://github.com/altoslabs/perturbench/blob/c84038bc1ea409aa54f3832cfa6f34f5059adf0c/src/perturbench/modelcore/models/latent_additive.py)与[已公开适配器](https://github.com/myc961/triplet-single-target-recovery-31/blob/242a016964e19dfebd79205663b4f61af85b877a/training/perturbench_adapter.py)。不要求把本项目代码覆盖到上游仓库。

```bash
git clone https://github.com/altoslabs/perturbench.git reproduced/perturbench
git -C reproduced/perturbench checkout --detach c84038bc1ea409aa54f3832cfa6f34f5059adf0c
python inside/code/prepare_fold.py --release reproduced/benchmark --prepared reproduced/matrices --unit zero__panel1__GSE90063_Stat3 --output reproduced/input-p1-stat3
```

## 4　运行一组配对实验

目录必须是新的，输出不会覆盖已有权重。每个方向、抽样和种子各训练一个 Base，其他微调共享同一 Base。默认从[首轮设备核验表](data/device-audit.csv)读取匹配的 CUDA 流。完整细胞量的种子 1905 复用历史 CPU 起点规则。微调仍在 GPU 上进行。

```bash
python inside/code/portable.py --upstream reproduced/perturbench --input reproduced/input-p1-stat3 --unit zero__panel1__GSE90063_Stat3 --seed 42 --phase base --arm Base --out reproduced/base42
python inside/code/portable.py --upstream reproduced/perturbench --input reproduced/input-p1-stat3 --unit zero__panel1__GSE90063_Stat3 --seed 42 --phase control --arm Off --cap 40 --start reproduced/base42 --out reproduced/off42
python inside/code/portable.py --upstream reproduced/perturbench --input reproduced/input-p1-stat3 --unit zero__panel1__GSE90063_Stat3 --seed 42 --phase primary --arm ByBatch --cap 40 --start reproduced/base42 --out reproduced/branch42
python inside/code/portable.py --upstream reproduced/perturbench --input reproduced/input-p1-stat3 --unit zero__panel1__GSE90063_Stat3 --seed 42 --phase former --arm ByBatch --cap 40 --start reproduced/base42 --out reproduced/former42
python inside/code/portable.py --upstream reproduced/perturbench --input reproduced/input-p1-stat3 --unit zero__panel1__GSE90063_Stat3 --seed 42 --phase legacy --arm ByBatch --cap 40 --start reproduced/base42 --out reproduced/withloss42
```

每个输出目录保存输入指纹、权重、分批预测、训练记录和验证选点。运行完成，再单独调用评分。第 1 组 Stat3 的结果是一个方向一个种子，不能直接与首页均值比较。

```bash
python inside/code/score_run.py --run reproduced/base42 --release reproduced/benchmark
python inside/code/score_run.py --run reproduced/off42 --release reproduced/benchmark
python inside/code/score_run.py --run reproduced/branch42 --release reproduced/benchmark
python inside/code/score_run.py --run reproduced/former42 --release reproduced/benchmark
python inside/code/score_run.py --run reproduced/withloss42 --release reproduced/benchmark
```

**同一折的存档数值**　GSE90063 第 1 组 Stat3，种子 42。Base 的选点单位是训练轮次，其余为后续微调步数。表中原版为第一个命令的训练对象。

| 输出目录 | 选中轮或步 | ATE-Pearson ↑ | ATE-R² ↑ | Top20 Pearson ↑ | Top20 R² ↑ | MAE ↓ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| base42 | 79 | 0.527457 | −0.777796 | 0.864335 | 0.549558 | 0.056365 |
| off42 | 0 | 0.527457 | −0.777796 | 0.864335 | 0.549558 | 0.056365 |
| branch42 | 0 | 0.527457 | −0.777796 | 0.864335 | 0.549558 | 0.056365 |
| former42 | 6 | 0.566106 | −0.238956 | 0.881292 | 0.674645 | 0.046557 |
| withloss42 | 6 | 0.567246 | −0.225684 | 0.881888 | 0.677525 | 0.046313 |

### 改变训练情景

- 路径门控训练用 `--phase primary --arm PathGate --cap 80` 或 `--cap 400`。匹配的对照为 `--phase control --arm EqualGate` 和 `--phase control --arm Off`，保持 cap 相同。已发布的两档结果来自同一条轨迹。命令行单次运行导出所选预算对应的记录。
- 第一轮接入用 `--phase joint --arm ByBatch`，删除 `--start`，种子仅限 42、314、2718。第一轮接入走逐细胞训练，预算由验证集早停决定。
- 减量用 `--mode head --draw 1103`，或者 `--mode back --draw 1217`。必须先以相同 mode、draw、seed 和方向准备减量 Base，随后所有比较组传入该 Base 的目录。`--phase legacy` 对应减量同损失补充，仅发布找到真实历史配对的 11 项。
- 公开版本的 `--phase legacy` 是旧损失加结构。只保留旧损失用 `--phase former`，不会构建新增投影。表中旧对照来自已完成的历史存档。可在[固定记录](../data/runs.csv.gz)按 scope、unit、seed、draw、model 查询。精简的逐次训练入口与原始多折调度器分开维护。

## 5　复算汇总表

从已保存的逐次分数重算分组结果。中间文件写到新目录。

```bash
python inside/code/aggregate.py --input inside/data --output reproduced/tables
python inside/code/first_summary.py --input inside/data/first --output reproduced/tables/first
python inside/code/retained_summary.py --input inside/data/retained --output reproduced/tables/retained
python inside/code/clock_summary.py --input inside/data/main --output reproduced/tables/main
python inside/code/panel_checks.py --input inside/data --output reproduced/tables
python inside/code/trend.py --input inside/data --out reproduced/tables/trend.csv
```

主实验、第一轮接入、两套减量、减量同损失实验分开封存与评分。[预先写下的计划和事后分析说明](data/plans)保留其原始版本。计划指纹指向本地调度和训练存档，当前仓库的字节校验清单为 [SHA256SUMS](../SHA256SUMS)。
