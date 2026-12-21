import os, pandas as pd, numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
H = os.path.expanduser("~/AI-Projects"); O = H + "/analyse4"; os.makedirs(O, exist_ok=True)
GROUPS = {"bd": ["bd"], "traffic": ["traffic"],
          "bd33": ["bd33", "bd33_RAgop", "bd33_roi3"], "tr17": ["tr17"]}   # bd33_LDip32 = doublon de bd33
TARGETS = [0.9, 0.8, 0.7, 0.5, 0.3]
d = pd.read_csv(H + "/results_exp/master.csv"); d = d[d.rep >= 1].copy()
d["Wh"] = d.E_total_J/3600/d.frames
d["Wh_enc"] = d.E_encode/3600/d.frames
d["Wh_rx"] = (d.E_decode + d.E_inference)/3600/d.frames       # côté récepteur
a = d.groupby(["seq","qp"]).agg(n=("rep","count"), bpp=("avg_bpp","mean"), AP=("AP","mean"),
      Wh=("Wh","mean"), Wh_sd=("Wh","std"), Wh_enc=("Wh_enc","mean"), Wh_rx=("Wh_rx","mean")).reset_index()
a["CV"] = 100*a.Wh_sd/a.Wh
rows, par = [], []
for g, mem in GROUPS.items():
    s = a[a.seq.isin(mem)].copy()
    if s.empty: continue
    apmax = s.AP.max()
    for t in TARGETS:
        ok = s[s.AP >= t*apmax]
        if ok.empty: continue
        rb, re_ = ok.loc[ok.bpp.idxmin()], ok.loc[ok.Wh.idxmin()]
        renc, rrx = ok.loc[ok.Wh_enc.idxmin()], ok.loc[ok.Wh_rx.idxmin()]
        delta = 100*(rb.Wh/re_.Wh - 1)
        noise = 2*np.nanmax([rb.CV, re_.CV]) if np.isfinite([rb.CV, re_.CV]).any() else np.nan
        rows.append(dict(groupe=g, cible_pct=int(t*100), AP_cible=round(t*apmax,2), n_admissibles=len(ok),
            cfg_min_debit=f"{rb.seq}/QP{int(rb.qp)}", cfg_min_energie=f"{re_.seq}/QP{int(re_.qp)}",
            cfg_min_encodeur=f"{renc.seq}/QP{int(renc.qp)}", cfg_min_recepteur=f"{rrx.seq}/QP{int(rrx.qp)}",
            diverge=(rb.seq, rb.qp) != (re_.seq, re_.qp), surcout_min_debit_pct=round(delta,2),
            seuil_bruit_pct=round(noise,2) if np.isfinite(noise) else np.nan,
            ecart_significatif=bool(np.isfinite(noise) and delta > noise),
            Wh_min=round(re_.Wh,4), gain_vs_QP22_pct=round(100*(1 - re_.Wh/s[s.qp==s.qp.min()].Wh.max()),1)))
    p = s.sort_values("Wh"); best = -1
    for _, r in p.iterrows():
        if r.AP > best: par.append(dict(groupe=g, seq=r.seq, qp=int(r.qp), Wh=r.Wh, AP=r.AP, bpp=r.bpp)); best = r.AP
    fig, ax = plt.subplots(1, 2, figsize=(11, 4.3))
    for sq, x in s.groupby("seq"):
        x = x.sort_values("qp")
        for k, xk in enumerate(["bpp", "Wh"]):
            ax[k].plot(x[xk], x.AP, "o-", label=sq)
            for _, r in x.iterrows(): ax[k].annotate(f"{int(r.qp)}", (r[xk], r.AP), fontsize=7)
    for t in TARGETS:
        for k in (0, 1): ax[k].axhline(t*apmax, ls=":", c="gray", lw=.7)
    ax[0].set(xlabel="bpp", ylabel="AP", xscale="log"); ax[1].set(xlabel="Wh / image (package CPU)", ylabel="AP")
    for x_ in ax: x_.grid(alpha=.3)
    ax[0].legend(fontsize=7); fig.suptitle(f"{g} : cibles de précision (pointillés) ; étiquettes = QP")
    plt.tight_layout(); plt.savefig(O + f"/fig_cible_{g}.png", dpi=150); plt.close()
t = pd.DataFrame(rows); t.to_csv(O + "/table_cible_complet.csv", index=False)
pd.DataFrame(par).to_csv(O + "/pareto.csv", index=False)
print(t.to_string(index=False))
print("\nPareto (AP max, énergie min) :\n", pd.DataFrame(par).round(4).to_string(index=False))
print("\nRègle : diverge=True ET ecart_significatif=True seulement => débit minimal != énergie minimale établi.")
