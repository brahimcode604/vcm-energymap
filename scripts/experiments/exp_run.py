#!/usr/bin/env python3
import sys, os, re, glob, json, shutil, csv, datetime
from pathlib import Path

PROJECT_ROOT = Path(os.environ.get("PROJECT_ROOT", Path(__file__).resolve().parents[2]))
VCMRS_ROOT = Path(os.environ.get("VCMRS_ROOT", PROJECT_ROOT.parent / "VCM-RS-v1.0"))
sys.path.insert(0, str(PROJECT_ROOT / "configs"))
sys.path.insert(0, str(PROJECT_ROOT / "scripts" / "energy"))

import pandas as pd
import emeter as E
OUT = str(Path(os.environ.get("RESULTS_ROOT", PROJECT_ROOT / "results" / "raw")))

SEQ = {"bd": ("eval_bd_vcmrs", "BasketballDrill_832x480_50_val", 97),
       "traffic": ("eval_traffic_vcmrs", "Traffic_2560x1600_30_val", 33)}
ST = ["init", "encode", "bitstream_io", "decode", "png_io", "inference", "eval"]
def iso(path):
    out = []
    for l in open(path, errors="ignore").read().replace("\r", "\n").splitlines():
        m = re.search(r"\[(\d{4}-\d\d-\d\d \d\d:\d\d:\d\d),\d+\]", l)
        if m: out.append((datetime.datetime.strptime(m[1], "%Y-%m-%d %H:%M:%S").timestamp(), l))
    return out
def vcm(path):
    y = datetime.datetime.now().year; out = []
    for l in open(path, errors="ignore"):
        m = re.match(r"\[(\d\d)/(\d\d) (\d\d:\d\d:\d\d) ", l)
        if m: out.append((datetime.datetime.strptime(f"{y}-{m[1]}-{m[2]} {m[3]}", "%Y-%m-%d %H:%M:%S").timestamp(), l))
    return out
def comps(path, tag, rows):
    res = {}
    for ts, l in vcm(path):
        m = re.search(r"\[(\w+) at (encoder|decoder) done\]\. Time = ([0-9.e+-]+)", l)
        if m and float(m[3]) >= 3:
            res[f"{tag}:{m[1]}:{m[2]}"] = E.integrate(rows, ts - float(m[3]), ts)
    return res
seq, qp, rep = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
from variants import VARIANTS
cfg, name, nfr, extra = VARIANTS[seq]
root = f"{OUT}/rep{rep}"; base = f"{root}/vcmrs/SFUHW/sfu-hw-{name}/qp{qp}"
shutil.rmtree(base, ignore_errors=True)
tag = f"{seq}_qp{qp}_rep{rep}"; log = f"{OUT}/logs/{tag}.log"
cmd = ["compressai-remote-inference", "--config-name", cfg, "codec=vcmrs",
       f"codec.encoder_config.qp={qp}", "misc.device.nn_parts=cpu", "++codec.device=cpu",
       "dataset.settings.linear_mapper=False", f"pipeline.output_dir_root={root}"] + extra
temp0 = E.cooldown(); p_idle = E.idle(30)
rows, t0, t1, rc = E.measure(cmd, log, env=os.environ.copy())
if rc != 0: sys.exit(f"ECHEC {tag} (code {rc})")
main = iso(log)
nn0 = next(t for t, l in main if "Processing remote NN" in l)
nn1 = next(t for t, l in main if "Preparing results for COCO" in l)
enc = glob.glob(base + "/codec_output/*_enc.log")[0]
dec = glob.glob(base + "/codec_output/dec/*_dec.log")[0]
es, ds = vcm(enc), vcm(dec)
e0, e1, d0, d1 = es[0][0], es[-1][0], ds[0][0], ds[-1][0]
B = {"init": (t0, e0), "encode": (e0, e1), "bitstream_io": (e1, d0), "decode": (d0, d1),
     "png_io": (d1, nn0), "inference": (nn0, nn1), "eval": (nn1, t1)}
mean = lambda k: sum(r[k] for r in rows) / len(rows)
row = dict(seq=seq, qp=qp, rep=rep, frames=nfr, p_idle_W=p_idle, temp_start=temp0,
           temp_mean=mean("temp"), ghz_mean=mean("ghz"), cpu_pct_mean=mean("cpu_pct"),
           t_total_s=t1 - t0, E_total_J=E.integrate(rows, t0, t1),
           E_core_J=E.integrate(rows, t0, t1, "core_J"), E_uncore_J=E.integrate(rows, t0, t1, "uncore_J"))
row["En_total_J"] = row["E_total_J"] - p_idle * row["t_total_s"]
for s, (a, b) in B.items():
    row[f"t_{s}"] = max(b - a, 0); row[f"E_{s}"] = E.integrate(rows, a, b)
    row[f"En_{s}"] = row[f"E_{s}"] - p_idle * row[f"t_{s}"]
sm = pd.read_csv(base + "/evaluation/summary.csv").iloc[0]
row.update(avg_bpp=sm["avg_bpp"], AP=sm["end_accuracy"])
txt = open(log, errors="ignore").read()
m = re.search(r"^\|\s*([\d.]+)\s*\|\s*([\d.]+)\s*\|\s*([\d.]+)\s*\|", txt, re.M)
row.update(AP50=float(m[2]) if m else float("nan"), AP75=float(m[3]) if m else float("nan"))
row["bytes"] = sum(os.path.getsize(f) for f in glob.glob(base + "/codec_output/*.bin"))
row["components_J"] = json.dumps({**comps(enc, "enc", rows), **comps(dec, "dec", rows)})
row["bounds"] = json.dumps(B)
pd.DataFrame(rows).to_csv(f"{OUT}/traces/{tag}.csv", index=False)
M = OUT + "/master.csv"; new = not os.path.exists(M)
with open(M, "a", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(row)); 
    if new: w.writeheader()
    w.writerow(row)
shutil.rmtree(base + "/codec_output/working_dir", ignore_errors=True)
for p in glob.glob(base + "/codec_output/*.yuv") + glob.glob(base + "/codec_output/dec/*.png") + glob.glob(base + "/codec_output/dec/*.yuv"):
    os.remove(p)
print(f"OK {tag}: bpp={row['avg_bpp']:.5f} AP={row['AP']:.2f} E={row['E_total_J']/3600:.2f} Wh t={row['t_total_s']:.0f}s")
