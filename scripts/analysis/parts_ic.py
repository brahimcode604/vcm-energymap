import os, pandas as pd, numpy as np
from scipy import stats
H = os.path.expanduser("~/AI-Projects"); os.makedirs(H + "/analyse4", exist_ok=True)
d = pd.read_csv(H + "/results_exp/master.csv"); d = d[d.rep >= 1].copy()
for k, c in [("enc", "E_encode"), ("dec", "E_decode"), ("inf", "E_inference")]:
    d[k] = d[c] / 3600 / d.frames
d["rx"] = d.dec + d.inf; d["tot"] = d.E_total_J / 3600 / d.frames
rows = []
for (s, q), g in d.groupby(["seq", "qp"]):
    r = dict(seq=s, qp=q, n=len(g))
    for k in ["enc", "dec", "inf", "rx", "tot"]:
        m, n = g[k].mean(), len(g)
        ic = stats.t.ppf(0.975, n - 1) * g[k].std() / np.sqrt(n) if n > 1 else np.nan
        r[k + "_Wh"], r[k + "_IC95"] = m, ic
    rows.append(r)
t = pd.DataFrame(rows); t.to_csv(H + "/analyse4/parts_ic.csv", index=False)
print(t.round(5).to_string(index=False))
