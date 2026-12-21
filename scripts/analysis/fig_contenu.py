import os, pandas as pd, numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
H = os.path.expanduser("~/AI-Projects"); O = H + "/analyse3"
QPS = [22, 27, 32, 42]
ST = ["init","encode","bitstream_io","decode","png_io","inference","eval"]
c = pd.read_csv(O + "/content_full.csv").set_index("seq")
d = pd.read_csv(H + "/results_exp/master.csv")
d = d[(d.rep >= 1) & d.seq.isin(c.index) & d.qp.isin(QPS)].copy()
d["Wh_frame"] = d.E_total_J / 3600 / d.frames
d["Wh_mpix"] = d.Wh_frame / d.seq.map(c.mpix)
d["bytes_frame"] = d.bytes / d.frames
g = d.groupby(["seq", "qp"]).agg(bpp=("avg_bpp","mean"), AP=("AP","mean"), Wh_frame=("Wh_frame","mean"),
      Wh_sd=("Wh_frame","std"), Wh_mpix=("Wh_mpix","mean"), s_frame=("t_total_s","mean")).reset_index()
g["s_frame"] = g.s_frame / g.seq.map(c.frames)
part = d.groupby(["seq","qp"])[["E_"+k for k in ST]].mean()
part = part.div(part.sum(axis=1), axis=0) * 100; part.columns = ST
g = g.merge(part.reset_index(), on=["seq","qp"])
t = g.merge(c.reset_index(), on="seq"); t.to_csv(O + "/contenu_x_reponse.csv", index=False)
col = {"bd": "tab:blue", "traffic": "tab:red"}
# Fig 1 : profil du contenu (barres normalisées par la valeur max)
f = ["flow_px","obj_per_frame","obj_per_mpix","size_med_rel","area_frac"]
lab = ["Mouvement (px)","Objets/image","Objets/Mpixel","Taille relative","Surface couverte"]
n = c[f] / c[f].max(); x = np.arange(len(f)); fig, ax = plt.subplots(figsize=(8, 4))
for i, s in enumerate(c.index):
    ax.bar(x + i*.38, n.loc[s], .38, color=col[s], label=s)
    for j, k in enumerate(f): ax.text(x[j]+i*.38, n.loc[s, k]+.02, f"{c.loc[s,k]:.2g}", ha="center", fontsize=7)
ax.set_xticks(x + .19); ax.set_xticklabels(lab, rotation=15); ax.set_ylabel("valeur / max"); ax.legend()
ax.set_title("Profil de contenu (données complètes)"); plt.tight_layout(); plt.savefig(O + "/fig1_profil_contenu.png", dpi=150); plt.close()
# Fig 2 : réponses vs QP (4 panneaux)
fig, ax = plt.subplots(2, 2, figsize=(10, 7))
for s, a in g.groupby("seq"):
    a = a.sort_values("qp")
    ax[0,0].plot(a.qp, a.bpp, "o-", c=col[s], label=s)
    ax[0,1].plot(a.qp, a.AP, "o-", c=col[s])
    ax[1,0].errorbar(a.qp, a.Wh_frame, yerr=a.Wh_sd.fillna(0), fmt="o-", c=col[s], capsize=3)
    ax[1,1].plot(a.qp, a.Wh_mpix, "o-", c=col[s])
for x_, (yl, lg) in zip(ax.flat, [("bpp", True), ("AP (pseudo-GT)", False), ("Wh / image", False), ("Wh / Mpixel / image", False)]):
    x_.set_xlabel("QP"); x_.set_ylabel(yl); x_.grid(alpha=.3)
ax[0,0].set_yscale("log"); ax[0,0].legend(); plt.suptitle("Réponse au QP selon le contenu"); plt.tight_layout()
plt.savefig(O + "/fig2_reponse_vs_QP.png", dpi=150); plt.close()
# Fig 3 : précision vs débit et vs énergie
fig, ax = plt.subplots(1, 2, figsize=(11, 4.2))
for s, a in g.groupby("seq"):
    a = a.sort_values("qp")
    for k, xk in enumerate(["bpp", "Wh_frame"]):
        ax[k].plot(a[xk], a.AP, "o-", c=col[s], label=s)
        for _, r in a.iterrows(): ax[k].annotate(f"QP{int(r.qp)}", (r[xk], r.AP), fontsize=7)
ax[0].set(xlabel="bpp", ylabel="AP", xscale="log"); ax[1].set(xlabel="Wh / image", ylabel="AP")
for x_ in ax: x_.grid(alpha=.3)
ax[0].legend(); plt.tight_layout(); plt.savefig(O + "/fig3_AP_vs_debit_energie.png", dpi=150); plt.close()
# Fig 4 : énergie par étape selon la séquence (4 QP)
fig, ax = plt.subplots(1, 2, figsize=(11, 4.2))
for i, s in enumerate(c.index):
    a = g[g.seq == s].sort_values("qp"); bot = np.zeros(len(a))
    for k in ST:
        ax[i].bar(a.qp.astype(str), a[k], bottom=bot, label=k); bot += a[k].values
    ax[i].set_title(f"{s} : part d'énergie par étape (%)"); ax[i].set_xlabel("QP")
ax[0].legend(fontsize=7); plt.tight_layout(); plt.savefig(O + "/fig4_parts_energie.png", dpi=150); plt.close()
# Fig 5 : mouvement image par image
p = pd.read_csv(O + "/motion_per_frame.csv"); plt.figure(figsize=(8, 3.5))
for s, a in p.groupby("seq"): plt.plot(a.frame, a.flow_px, c=col[s], label=s)
plt.xlabel("image"); plt.ylabel("flux optique moyen (px)"); plt.grid(alpha=.3); plt.legend()
plt.tight_layout(); plt.savefig(O + "/fig5_mouvement_par_image.png", dpi=150); plt.close()
# Fig 6 : facteurs de contenu vs énergie et vs part inférence (QP 22 et 42)
fig, ax = plt.subplots(2, 3, figsize=(13, 7))
for r_, y in enumerate(["Wh_mpix", "inference"]):
    for k, xk in enumerate(["flow_px", "obj_per_mpix", "size_med_rel"]):
        for s in c.index:
            a = t[t.seq == s]
            for q, m in [(22, "o"), (42, "s")]:
                v = a[a.qp == q]
                ax[r_,k].scatter(v[xk], v[y], c=col[s], marker=m, s=70, label=f"{s} QP{q}")
        ax[r_,k].set_xlabel(xk); ax[r_,k].set_ylabel(y if y != "inference" else "part inférence (%)"); ax[r_,k].grid(alpha=.3)
ax[0,0].legend(fontsize=6); plt.suptitle("Contenu vs énergie : 2 séquences, description seulement (aucune corrélation estimable)")
plt.tight_layout(); plt.savefig(O + "/fig6_contenu_vs_energie.png", dpi=150); plt.close()
# Tableau résumé
cols = ["seq","qp","flow_px","obj_per_mpix","size_med_rel","bpp","AP","Wh_frame","Wh_mpix","s_frame","encode","decode","inference"]
t[cols].round(4).to_csv(O + "/table_resume.csv", index=False); print(t[cols].round(4).to_string(index=False))
