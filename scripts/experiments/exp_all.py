import sys, os, random, subprocess, argparse
from pathlib import Path
import pandas as pd

PROJECT_ROOT = Path(os.environ.get("PROJECT_ROOT", Path(__file__).resolve().parents[2]))

ap = argparse.ArgumentParser()
ap.add_argument("--reps", type=int, default=3)
ap.add_argument("--seqs", default="bd,traffic")
ap.add_argument("--qps", default="22,27,32,37,42")
a = ap.parse_args()
M = str(Path(os.environ.get("RESULTS_ROOT", PROJECT_ROOT / "results" / "raw")) / "master.csv"); done = set()
if os.path.exists(M):
    d = pd.read_csv(M); done = {(r.seq, int(r.qp), int(r.rep)) for r in d.itertuples()}
jobs = [("bd", 42, 0)]; rng = random.Random(42)
for rep in range(1, a.reps + 1):
    blk = [(s, int(q), rep) for s in a.seqs.split(",") for q in a.qps.split(",")]
    rng.shuffle(blk); jobs += blk
for j in jobs:
    if j in done: continue
    print("===", j, flush=True)
    r = subprocess.run([sys.executable, str(PROJECT_ROOT / "scripts" / "experiments" / "exp_run.py"), j[0], str(j[1]), str(j[2])])
    if r.returncode: sys.exit(f"arrêt sur échec {j}")
