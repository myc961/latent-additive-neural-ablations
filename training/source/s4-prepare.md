# 周三 · 扩展训练、样本限制与配对约束

[返回代码目录](README.md) · [复算入口](../README.md) · [方法卡](../../methods/README.md)

项目脚本 `prepare.py`。以下为原文件的实现片段，依赖对应阶段的输入和上下文。

## `identity`

第 12 至 13 行。

```python
def identity(d):
 return hashlib.sha256(json.dumps(sorted(zip(d.cell_id,d.batch)),ensure_ascii=False,sort_keys=True).encode()).hexdigest()
```

## `draw`

第 14 至 31 行。

```python
def draw():
 import gzip
 src=[pub.raw_path(GEO,e) for e in pub.SOURCES[DS[0]]['files']]
 ids=pub.original_column(src[1]);dic=defaultdict(set)
 csv.field_size_limit(10000000)
 with gzip.open(src[3],'rt',encoding='utf-8') as f:
  for guide,cs in csv.reader(f):
   for v in cs.split(','):dic[v.strip()].add(guide)
 data=[]
 for i,c in enumerate(ids):
  if not dic[c]:continue
  a={v[2:].rsplit('_',1)[0] for v in dic[c] if 'MouseNTC' not in v}
  if len(a)<=3:data.append(dict(cell_id=c,batch=c.split('_',1)[1],condition=ckname(a),source_column_0based=i,guide_ids='|'.join(sorted(dic[c]))))
 t=pd.DataFrame(data)
 path=R/'组合与细胞数总表_20261207'/'GSE90063与GSE211862_逐方向细胞数.csv'
 cnt=Counter(t.condition);dirs=[v for v in list(csv.reader(path.open('r',encoding='utf-8-sig')))[1:] if v[1]=='BMDC0']
 assert len(dirs)==1124 and all([cnt[v[k]] for k in [2,4,3]]+[cnt['control']]==list(map(int,v[5:9])) for v in dirs)
 return t
```

## `other`

第 32 至 39 行。

```python
def other():
 t=[]
 for panel,cases in sorted(pub.MANIFEST.items()):
  key=sorted(k for k in cases if k.startswith(DS[1]))[0]
  obs=pub.frozen(panel,key)[3];t.append(obs[['cell_id','batch','condition','source_row','time','source_label']])
 df=pd.concat(t).drop_duplicates().sort_values('source_row').reset_index(drop=True)
 assert df.cell_id.is_unique and set(df.time)=={'48h'} and set(df.batch)=={'MUC13774'} and df.condition.nunique()==15
 return df
```
