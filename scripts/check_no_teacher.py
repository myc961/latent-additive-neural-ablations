"""Replay NoTeacher on GSE90063 zero without reading Base or auxiliary predictions."""
import argparse
import csv
import gzip
import hashlib
from pathlib import Path
from statistics import fmean

import numpy as np

DATA = Path(__file__).resolve().parents[1] / "data"


def read(path):
    op = gzip.open if path.suffix == ".gz" else open
    with op(path, "rt", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def rebuild(m, v, order, w, bias, out, offset):
    a, b, c = map(int, order)
    predictions = []
    for j, k in [(b, c), (c, b)]:
        x = np.stack([m[:, j], m[:, a | j] - m[:, j], m[:, 7] - m[:, j | k],
                      m[:, j] + m[:, a | k] - m[:, j | k]], axis=-1).astype("f4")
        n = np.stack([v[:, j] + v[:, 0], v[:, a | j] + v[:, j], v[:, 7] + v[:, j | k],
                      v[:, j] + v[:, 0] + v[:, a | k] + v[:, j | k]], axis=-1).astype("f4")
        scale = np.sqrt((x ** 2).mean(axis=(-1, -2), keepdims=True) + 1.e-10)
        features = np.concatenate([np.arcsinh((x - x.mean(axis=-1, keepdims=True)) / scale),
                                   np.zeros_like(x[..., :2]), np.arcsinh(np.sqrt(n) / scale)], axis=-1)
        logits = np.tanh(features @ w + bias) @ out[:, :4] + offset[..., :4]
        alpha = np.exp(logits - logits.max(axis=-1, keepdims=True))
        alpha /= alpha.sum(axis=-1, keepdims=True)
        predictions.append((alpha * x).sum(axis=-1))
    return (predictions[0] + predictions[1]) / 2


def verify(root, effects):
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    splits = {r["unit"]: r for r in read(DATA / "triplets.csv")}
    scores = [r for r in read(DATA / "runs.csv.gz") if r["scope"] == "local-main"
              and r["budget"] == "zero" and r["dataset"] == "GSE90063"]
    for model, folder in [("G80-NoTeacher", "records"), ("G400-NoTeacher", "extended")]:
        refs = {(r["unit"], r["seed"]): r for r in scores if r["model"] == model}
        records = [r for r in read(root / folder / "runs.csv") if r["mode"] == "regular"
                   and r["unit"].startswith("zero__") and "GSE90063" in r["unit"]]
        assert len(records) == len(refs) == 72
        assert {(r["unit"], r["seed"]) for r in records} == refs.keys()
        results = []
        err = diff = 0.0
        for row in records:
            unit = row["unit"]
            reference = refs[unit, row["seed"]]
            split = splits[unit]
            assert split["target_train"] == split["target_val"] == "0"
            assert hashlib.sha256((root / row["file"]).read_bytes()).hexdigest() == row["sha"]
            with np.load(root / row["inp"], allow_pickle=False) as data, \
                    np.load(root / row["file"], allow_pickle=False) as fitted:
                assert sorted(data["sel"]) == [1, 2]
                i = fitted["arms"].tolist().index("NoTeacher")
                assert np.all(fitted["weights"][i, ..., 4:] == 0)
                result = rebuild(data["mean"], data["var"], data["order"],
                                 *(fitted[k][i] for k in ("W", "b", "V", "c")))
                err = max(err, float(np.abs(result - fitted["pred"][i, :, 0, :]).max()))
            prediction = np.average(result, axis=0, weights=list(map(int, split["test_batch_n"].split(","))))
            with np.load(effects / (unit + ".npz"), allow_pickle=False) as archive:
                y = archive["y"]
                assert hashlib.sha256(y.tobytes()).hexdigest() == reference["yhash"]
            score = float(np.corrcoef(y, prediction)[0, 1])
            assert np.isfinite(score)
            diff = max(diff, abs(score - float(reference["ate_pearson"])))
            results.append(score)
        assert err < 2e-5 and diff < 1e-6
        print(model, len(results), "mean", fmean(results), "max batch error", err, "max r error", diff)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("experiment", type=Path, help="Local gate experiment with inputs and weights")
    parser.add_argument("effects", type=Path, help="Local folder with the observed effects for each unit")
    args = parser.parse_args()
    verify(args.experiment, args.effects)
