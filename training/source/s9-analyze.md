# 周四 · 专家与交互的独立消融

[返回代码目录](README.md) · [复算入口](../README.md) · [方法卡](../../methods/README.md)

项目脚本 `analyze.py`。以下为原文件的实现片段，依赖对应阶段的输入和上下文。

## `metric_rows`

第 22 至 23 行。

```python
def metric_rows(df):
    return df[METRICS].mean().to_dict()
```

## `stacked`

第 24 至 25 行。

```python
def stacked(df):
    return df.groupby(['panel','unit','triplet','target','seed'],sort=True)[METRICS].mean().sort_index()
```

## `stability`

第 26 至 36 行。

```python
def stability(d):
    v=d[PRIMARY]
    z=v.groupby(level='seed').mean()
    r=v.groupby(level='unit').mean()
    tg=v.groupby(level='target').mean()
    panel=v.groupby(level='panel').mean()
    assert len(v)==36 and len(tg)==6 and len(r)==12 and len(z)==3 and len(panel)==4
    return dict(seed42=z[42],seed314=z[314],seed2718=z[2718],sd_seed=z.std(ddof=1),
        seed_wins=int((z>0).sum()),fit_wins=int((v>0).sum()),direction_wins=int((r>0).sum()),target_wins=int((tg>0).sum()),panel_wins=int((panel>0).sum()),
        equal_six=tg.mean(),exclude_Spi1=v[v.index.get_level_values('target')!='Spi1'].mean(),
        weakest_direction_value=r.min(),weakest_direction=r.idxmin(),strongest_direction_value=r.max(),strongest_direction=r.idxmax())
```
