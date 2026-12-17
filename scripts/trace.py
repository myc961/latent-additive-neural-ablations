"""Export matching individual loss histories. One CSV per record. Does not train or select checkpoints."""
import argparse
import csv
import json
import lzma
from collections import defaultdict
from pathlib import Path
from check import ROOT,D,items

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--scope", default="local-main")
    parser.add_argument("--unit", default="zero__panel1__GSE90063_Stat3")
    parser.add_argument("--model", default="Base")
    parser.add_argument("--seed", default="42")
    parser.add_argument("--out", type=Path, default=ROOT/"reproduced"/"curves")
    opt = parser.parse_args()
    query = dict(scope=opt.scope,unit=opt.unit,model=opt.model,seed=opt.seed)
    matches = [r for r in items("runs.csv.gz") if all(v=="*" or r[k]==v for k,v in query.items())]
    if not matches:
        raise SystemExit("No matching run. Check scope and model in data/summary.csv and unit in data/effect-index.csv.")
    files={r["trace"]:r for r in items("trace-index.csv.gz")}
    groups=defaultdict(list)
    for row in matches:
        groups[files[row["trace"]]["file"]].append(row)
    opt.out.mkdir(parents=True,exist_ok=True)
    for file,group in groups.items():
        with lzma.open(D/file,"rt",encoding="utf-8") as f:
            data=json.load(f)
        for row in group:
            trace=row["trace"]
            log=data[trace]
            seq=[row[k] or "none" for k in ("scope","model","unit","seed","draw","trace")]
            assert all("/" not in x and "\\" not in x and ":" not in x for x in seq)
            dest=opt.out/("--".join(seq)+".csv")
            with dest.open("w",encoding="utf-8-sig",newline="") as f:
                table=csv.writer(f)
                table.writerow(["scope","model","unit","seed","draw","trace","kind","rule","step","train","validation","objective","selected"])
                for j,(tr,va) in enumerate(zip(log["train"],log["val"])):
                    step=log["first"]+j
                    obj=log["objective"][j] if log["objective"] else None
                    table.writerow([*seq,files[trace]["kind"],files[trace]["rule"],step,tr,va,obj,int(step==int(row["selected"]))])
    print(f"Wrote {len(matches)} records in {opt.out}")
if __name__=="__main__":
    main()
