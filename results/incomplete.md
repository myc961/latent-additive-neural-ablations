# 未完成训练 · 仅保留已有损失

[首页](../README.md#ranking) · [逐轮原始记录](../data/incomplete-training.csv)

DCDA 全测在本轮转为只做零测时停止。OptFusion 截止归档时只有部分拟合。表中不填完整测试均值，不把部分方向和其他方法的 12 方向均分混排。

| 设置 | 配置 | 已完成拟合 | 计划拟合 | ATE-Pearson |
| --- | --- | ---: | ---: | ---: |
| GSE90063 全测 | DCDA | 5 | 36 |  |
| GSE90063 全测 | Shuffle | 5 | 36 |  |
| GSE90063 全测 | Self | 4 | 36 |  |
| GSE90063 零测 | OptFusion | 13 | 36 |  |

![未评分的训练与验证曲线](../gallery/incomplete.png)
