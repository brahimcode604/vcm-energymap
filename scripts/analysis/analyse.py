import os, json, pandas as pd, numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
O = os.path.expanduser("~/AI-Projects/results_exp"); F = os.path.expanduser("~/AI-Projects/analysis")
os.makedirs(F, exist_ok=True); REL = 0.90
ST = ["init","encode","bitstream_io","decode","png_io","inference","eval"]
d = pd.read_csv(O + "/master.csv"); d = d[d.rep >= 1].copy()   # rep0 = échauffement, exclu
d["Wh_frame"] = d.E_total_J/3600/d.frames; d["Whn_frame"] = d.En_total_J/3600/d.frames
agg = d.groupby(["seq","qp"]).agg(n=("rep","count"), bpp=("avg_bpp","mean"), AP=("AP","mean"),
      AP_sd=("AP","std"), Wh=("Wh_frame","mean"), Wh_sd=("Wh_frame","std"), Whn=("Whn_frame","mean"),
      t=("t_total_s","mean"), t_sd=("t_total_s","std"), T=("temp_mean","mean"), GHz=("ghz_mean","mean")).reset_index()
agg["CV_E_%"] = 100*agg.Wh_sd/agg.Wh
agg.to_csv(F+"/table_agg.csv", index=False); print(agg.round(4).to_string(index=False))
# part de chaque étape (énergie brute), moyenne par séquence/QP
part = d.groupby(["seq","qp"])[["E_"+k for k in ST]].mean()
part = part.div(part.sum(axis=1), axis=0)*100; part.columns = ST
part.round(1).to_csv(F+"/table_parts_energie_pct.csv"); print("\nPart d'énergie par étape (%)\n", part.round(1))
seqs = list(agg.seq.unique())
for fn,x,xs,xl in [("fig1_AP_vs_bpp","bpp",None,"bpp"),("fig2_AP_vs_energie","Wh","Wh_sd","Wh / image (package CPU)")]:
    plt.figure(figsize=(6,4.5))
    for s,a in agg.groupby("seq"):
        a = a.sort_values("qp")
        plt.errorbar(a[x], a.AP, yerr=a.AP_sd.fillna(0), xerr=(a[xs].fillna(0) if xs else None), marker="o", capsize=3, label=s)
        for _,r in a.iterrows(): plt.annotate(f"QP{int(r.qp)}", (r[x], r.AP), fontsize=7)
    plt.xlabel(xl); plt.ylabel("AP (pseudo-GT)"); plt.grid(alpha=.3); plt.legend(fontsize=7); plt.tight_layout()
    plt.savefig(F+f"/{fn}.png", dpi=150); plt.close()
for pref,unit,fn in [("E_","Wh (brut)","fig3_decomp_energie"),("t_","s","fig4_decomp_temps")]:
    fig, ax = plt.subplots(1, len(seqs), figsize=(5*len(seqs),4), squeeze=False)
    for i,s in enumerate(seqs):
        m = d[d.seq==s].groupby("qp")[[pref+k for k in ST]].mean()
        if pref=="E_": m = m/3600
        bot = np.zeros(len(m))
        for k in ST:
            ax[0,i].bar(m.index.astype(str), m[pref+k], bottom=bot, label=k); bot += m[pref+k].values
        ax[0,i].set_title(s); ax[0,i].set_xlabel("QP"); ax[0,i].set_ylabel(unit)
    ax[0,0].legend(fontsize=7); plt.tight_layout(); plt.savefig(F+f"/{fn}.png", dpi=150); plt.close()
fig, ax = plt.subplots(len(seqs),1, figsize=(8,3.2*len(seqs)), squeeze=False)
for i,s in enumerate(seqs):
    p = f"{O}/traces/{s}_qp27_rep1.csv"
    if not os.path.exists(p): continue
    t = pd.read_csv(p); r = d[(d.seq==s)&(d.qp==27)&(d.rep==1)].iloc[0]; o = t.t0.iloc[0]
    ax[i,0].plot(t.t1-o, t.pkg_J/(t.t1-t.t0), label="package"); ax[i,0].axhline(r.p_idle_W, ls=":", c="gray", label="repos")
    for k,(a,b) in json.loads(r.bounds).items():
        ax[i,0].axvline(a-o, c="k", lw=.5); ax[i,0].text(a-o, ax[i,0].get_ylim()[1]*.95, k, rotation=90, fontsize=6, va="top")
    ax[i,0].set_ylabel("W"); ax[i,0].set_title(f"{s} QP27"); ax[i,0].legend(fontsize=7)
ax[-1,0].set_xlabel("temps (s)"); plt.tight_layout(); plt.savefig(F+"/fig5_puissance.png", dpi=150); plt.close()
out = []
for s,a in agg.groupby("seq"):
    tgt = REL*a.AP.max(); ok = a[a.AP>=tgt]
    r1, r2 = ok.loc[ok.bpp.idxmin()], ok.loc[ok.Wh.idxmin()]
    out.append(dict(seq=s, AP_cible=round(tgt,2), qp_min_debit=int(r1.qp), qp_min_energie=int(r2.qp),
        differents=int(r1.qp)!=int(r2.qp), Wh_au_min_debit=r1.Wh, Wh_min=r2.Wh, surcout_pct=100*(r1.Wh/r2.Wh-1),
        CV_E_pct=a["CV_E_%"].mean(), spearman_qp_Wh=a.qp.rank().corr(a.Wh.rank()), spearman_qp_bpp=a.qp.rank().corr(a.bpp.rank())))
t = pd.DataFrame(out); t.to_csv(F+"/table_cible.csv", index=False); print("\n", t.round(4).to_string(index=False))
print("\nATTENTION : sans >=3 répétitions, CV_E_pct est NaN et surcout_pct ne peut pas être jugé significatif.")
