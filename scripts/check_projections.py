"""Check the saved LatentAdditive covariate branches on CPU, without training."""
import argparse
import ast
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path

import numpy as np
import torch


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify(root):
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    folder = root / "labels"
    locked, frozen, audited = [
        json.loads((folder / (key + ".json")).read_text(encoding="utf-8-sig"))
        for key in ("lock", "frozen", "audited")
    ]
    assert frozen["lock"] == sha(folder / "lock.json")
    for group in (locked, frozen, audited):
        for name, value in group["files"].items():
            assert sha(root / name) == value, name
    for key in ("label_data.py", "labels/audited.json"):
        assert locked["inputs"]["files"][key] == sha(root / key), key

    code = (root / "label_data.py").read_text(encoding="utf-8-sig")
    functions = {f.name: f for f in ast.parse(code).body if isinstance(f, ast.FunctionDef)}

    def inputs(aug, vr, kind):
        return aug[vr] if kind.startswith('Depth') else np.zeros((len(vr), aug.shape[1]), dtype='f')

    import inspect
    import textwrap
    expected = ast.parse(textwrap.dedent(inspect.getsource(inputs))).body[0]
    assert ast.dump(functions["inputs"]) == ast.dump(expected)
    assert "inputs(aug,jj,kind)" in ast.get_source_segment(code, functions["grouped"])
    assert "z+u+which@self.W" in code
    assert "jj if kind.startswith('Depth') else ii" in code
    assert "inputs(aug,vr,kind)" in code

    with (folder / "fits.csv").open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    keys = {(r["unit"], r["seed"], r["arm"]) for r in rows}
    assert len(keys) == len(rows) == frozen["n"] == 432
    counts = Counter()
    direct = Counter()
    shapes = set()
    for r in rows:
        unit, seed, arm = (r[k] for k in ("unit", "seed", "arm"))
        run = folder / "runs" / seed / unit / arm
        receipt = run / "receipt.json"
        assert sha(receipt) == r["checksum"], run
        receipt_data = json.loads(receipt.read_text(encoding="utf-8-sig"))
        for key in ("unit", "seed", "arm", "lock", "dim", "trainable_added", "feature_hash"):
            assert str(receipt_data["meta"][key]) == r[key], run
        assert r["lock"] == frozen["lock"]
        checkpoint = run / "selected.pt"
        assert sha(checkpoint) == receipt_data["files"]["selected.pt"], run
        state = torch.load(checkpoint, map_location="cpu", weights_only=True)
        assert state["epoch"] == int(r["epoch"])
        params = state["weights"]
        assert all(any(k.startswith("net." + name + ".") for k in params)
                   for name in ("gene_encoder", "pert_encoder", "decoder")), run
        w = params["W"].numpy()
        assert w.shape == (int(r["dim"]), 32) and w.size == int(r["trainable_added"]), run
        assert np.isfinite(w).all() and np.linalg.norm(w) > 0
        assert np.isclose(np.linalg.norm(w), float(r["norm"]), rtol=1e-5, atol=1e-8), run
        with np.load(folder / "channels" / (unit + ".npz"), allow_pickle=False) as arrays:
            aug = arrays[arm]
        assert hashlib.sha256(np.ascontiguousarray(aug).tobytes()).hexdigest() == r["feature_hash"], run
        assert np.isfinite(aug).all() and (aug @ w != 0).any(), run
        # All stored rows cover the prediction control subset. Only depth columns
        # have nonzero values on controls. Guide inputs are zeroed for any subset.
        extra = inputs(aug, np.arange(len(aug)), arm)
        active = bool((extra @ w != 0).any())
        assert active == arm.startswith("Depth"), run
        budget, panel, target = unit.split("__")
        dataset = target.split("_")[0]
        group = (dataset, budget, arm)
        counts[group] += 1
        direct[group] += int(active)
        shapes.add((arm, w.shape[0], w.shape[1]))
    assert len(counts) == 12 and set(counts.values()) == {36}
    for key in sorted(counts):
        print(*key, "checkpoints", counts[key], "nonzero_projection", direct[key])
    print("Weight shapes", sorted(shapes))
    print("Verified", len(rows), "saved checkpoints")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("experiment", type=Path, help="Folder containing label_data.py and labels/")
    verify(cli.parse_args().experiment)
