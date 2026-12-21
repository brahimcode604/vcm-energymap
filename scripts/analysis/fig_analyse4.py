import os, pandas as pd, numpy as np, matplotlib
from scipy import stats
matplotlib.use("Agg"); import matplotlib.pyplot as plt
H = os.path.expanduser("~/AI-Projects"); O = H + "/analyse4"
ST = ["init","encode","bitstream_io","decode","png_io","inference","eval"]
COL = {"bd": "tab:blue", "traffic": "tab:red"}
d = pd.read_csv(H + "/results_exp/master.csv"); d = d[(d.rep >= 1) & d.seq.isin(["bd", "traffic"])].copy()
b = pd.read_csv(H + "/results_exp/baseline.csv")
b["Wh"] = b.E_infer_J / 3600 / b.frames
base = b.groupby("seq").agg(Wh=("Wh", "mean"), sd=("Wh", "std"), AP=("AP", "mean"))
d["Wh"] = d.E_total_J / 3600 / d.frames
for k in ["encode", "decode", "inference"]: d[k] = d["E_" + k] / 3600 / d.frames
d["other"] = d.Wh - d.encode - d.decode - d.inference
def ic(x):
    n = len(x); return stats.t.ppf(.975, n - 1) * x.std() / np.sqrt(n) if n > 1 else 0
g = d.groupby(["seq", "qp"]).agg(bpp=("avg_bpp", "mean"), AP=("AP", "mean"), Wh=("Wh", "mean"), IC=("Wh", ic),
      enc=("encode", "mean"), dec=("decode", "mean"), inf=("inference", "mean"), oth=("other", "mean")).reset_index()
g["codec"] = g.Wh - base.Wh.reindex(g.seq).values        # coût net du codec = total - détecteur seul
g["rx"] = g.dec + g.inf
g.to_csv(O + "/resume_analyse4.csv", index=False); print(g.round(4).to_string(index=False))

# Fig 1 : énergie par image vs QP, avec IC95 et ligne baseline
fig, ax = plt.subplots(1, 2, figsize=(11, 4.2))
for i, s in enumerate(["bd", "traffic"]):
    a = g[g.seq == s].sort_values("qp")
    ax[i].errorbar(a.qp, a.Wh, yerr=a.IC, fmt="o-", c=COL[s], capsize=4, label="pipeline total")
    ax[i].axhline(base.Wh[s], ls="--", c="k", label="détecteur seul (baseline)")
    ax[i].set(title=s, xlabel="QP", ylabel="Wh / image"); ax[i].grid(alpha=.3); ax[i].legend(fontsize=8)
plt.tight_layout(); plt.savefig(O + "/fig1_energie_vs_QP_baseline.png", dpi=150); plt.close()

# Fig 2 : empilé encodeur / décodeur / inférence / autres (Wh par image)
fig, ax = plt.subplots(1, 2, figsize=(11, 4.2))
for i, s in enumerate(["bd", "traffic"]):
    a = g[g.seq == s].sort_values("qp"); bot = np.zeros(len(a)); x = a.qp.astype(str)
    for k, l in [("enc", "encodeur"), ("dec", "décodeur"), ("inf", "inférence"), ("oth", "autres")]:
        ax[i].bar(x, a[k], bottom=bot, label=l); bot += a[k].values
    ax[i].axhline(base.Wh[s], ls="--", c="k", label="baseline détecteur")
    ax[i].set(title=s, xlabel="QP", ylabel="Wh / image"); ax[i].legend(fontsize=7)
plt.tight_layout(); plt.savefig(O + "/fig2_decomposition_Wh.png", dpi=150); plt.close()

# Fig 3 : côté encodeur vs côté récepteur
fig, ax = plt.subplots(1, 2, figsize=(11, 4.2))
for i, s in enumerate(["bd", "traffic"]):
    a = g[g.seq == s].sort_values("qp")
    ax[i].plot(a.qp, a.enc, "o-", label="encodeur"); ax[i].plot(a.qp, a.rx, "s-", label="récepteur (décodeur + inférence)")
    ax[i].set(title=s, xlabel="QP", ylabel="Wh / image"); ax[i].grid(alpha=.3); ax[i].legend(fontsize=8)
plt.tight_layout(); plt.savefig(O + "/fig3_encodeur_vs_recepteur.png", dpi=150); plt.close()

# Fig 4 : coût net du codec et rapport codec / détecteur
fig, ax = plt.subplots(1, 2, figsize=(11, 4.2))
for s in ["bd", "traffic"]:
    a = g[g.seq == s].sort_values("qp")
    ax[0].plot(a.qp, a.codec, "o-", c=COL[s], label=s); ax[1].plot(a.qp, a.codec / base.Wh[s], "o-", c=COL[s], label=s)
ax[0].set(xlabel="QP", ylabel="Wh / image (total − baseline)", title="Coût net du codec")
ax[1].set(xlabel="QP", ylabel="coût codec / coût détecteur", title="Rapport codec / détecteur")
for x_ in ax: x_.grid(alpha=.3); x_.legend()
plt.tight_layout(); plt.savefig(O + "/fig4_cout_codec.png", dpi=150); plt.close()

# Fig 5 : précision vs énergie et vs débit (avec baseline AP)
fig, ax = plt.subplots(1, 2, figsize=(11, 4.2))
for s in ["bd", "traffic"]:
    a = g[g.seq == s].sort_values("qp")
    ax[0].plot(a.bpp, a.AP, "o-", c=COL[s], label=s); ax[1].plot(a.Wh, a.AP, "o-", c=COL[s], label=s)
    for _, r in a.iterrows():
        ax[0].annotate(int(r.qp), (r.bpp, r.AP), fontsize=7); ax[1].annotate(int(r.qp), (r.Wh, r.AP), fontsize=7)
ax[0].set(xlabel="bpp", ylabel="AP", xscale="log"); ax[1].set(xlabel="Wh / image", ylabel="AP")
for x_ in ax: x_.grid(alpha=.3); x_.legend()
plt.tight_layout(); plt.savefig(O + "/fig5_AP_vs_debit_energie.png", dpi=150); plt.close()

# Fig 6 : gain d'énergie vs gain de débit (par rapport à QP 22)
plt.figure(figsize=(6, 4.2))
for s in ["bd", "traffic"]:
    a = g[g.seq == s].sort_values("qp"); r = a.iloc[0]
    plt.plot(100 * (1 - a.bpp / r.bpp), 100 * (1 - a.Wh / r.Wh), "o-", c=COL[s], label=s)
    for _, x in a.iterrows(): plt.annotate(int(x.qp), (100 * (1 - x.bpp / r.bpp), 100 * (1 - x.Wh / r.Wh)), fontsize=7)
plt.xlabel("réduction de débit vs QP22 (%)"); plt.ylabel("réduction d'énergie vs QP22 (%)"); plt.grid(alpha=.3); plt.legend()
plt.title("Débit ≠ énergie"); plt.tight_layout(); plt.savefig(O + "/fig6_gain_debit_vs_energie.png", dpi=150); plt.close()
