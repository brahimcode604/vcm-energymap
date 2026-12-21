import os, re, sys, csv
import emeter as E
H = os.path.expanduser("~/AI-Projects"); OUT = H + "/results_exp"
N = {"bd": ("BasketballDrill_832x480_50_val", 97), "traffic": ("Traffic_2560x1600_30_val", 33)}
for rep in (1, 2, 3):
    for s, (n, fr) in N.items():
        E.cooldown(); pi = E.idle(30); log = f"{OUT}/logs/raw_{s}_rep{rep}.log"
        rows, t0, t1, rc = E.measure([sys.executable, H + "/detect_raw.py", n], log)
        if rc: sys.exit("échec " + log)
        txt = open(log, errors="ignore").read()
        T0, T1 = (float(re.search(k + r" ([\d.]+)", txt)[1]) for k in ("T0", "T1"))
        row = dict(seq=s, rep=rep, frames=fr, p_idle_W=pi, AP=float(re.search(r"APV ([\d.]+)", txt)[1]),
                   t_infer=T1 - T0, E_infer_J=E.integrate(rows, T0, T1), E_total_J=E.integrate(rows, t0, t1))
        f = OUT + "/baseline.csv"; new = not os.path.exists(f)
        with open(f, "a", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=list(row))
            if new: w.writeheader()
            w.writerow(row)
        print(row)
