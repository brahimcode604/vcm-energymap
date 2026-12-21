import os, pandas as pd, numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
H = os.path.expanduser("~/AI-Projects"); O = H + "/analyse2"; os.makedirs(O, exist_ok=True)
SEQS = ["bd33", "bd33_LDip32", "bd33_RAgop", "tr17"]
RES = {"bd33": (832, 480), "bd33_LDip32": (832, 480), "bd33_RAgop": (832, 480), "tr17": (2560, 1600)}
ST = ["init","encode","bitstream_io","decode","png_io","inference","eval"]
d = pd.read_csv(H + "/results_exp/master.csv"); d = d[(d.rep >= 1) & d.seq.isin(SEQS)].copy()
d["Wh_frame"] = d.E_total_J/3600/d.frames
d["Wh_per_mpix"] = d.Wh_frame / d.seq.map(lambda s: RES[s][0]*RES[s][1]/1e6)
d["s_frame"] = d.t_total_s/d.frames
g = d.groupby(["seq","qp"]).agg(n=("rep","count"), bpp=("avg_bpp","mean"), AP=("AP","mean"),
    Wh_frame=("Wh_frame","mean"), Wh_sd=("Wh_frame","std"), Wh_per_mpix=("Wh_per_mpix","mean"),
    s_frame=("s_frame","mean"), GHz=("ghz_mean","mean"), T=("temp_mean","mean")).reset_index()
g["CV_%"] = 100*g.Wh_sd/g.Wh_frame
g.to_csv(O+"/table_agg.csv", index=False); print(g.round(4).to_string(index=False))
part = d.groupby(["seq","qp"])[["E_"+k for k in ST]].mean()
part = (part.div(part.sum(axis=1), axis=0)*100).round(1); part.columns = ST
part.to_csv(O+"/parts_energie_pct.csv"); print("\nParts d'énergie (%)\n", part)
# preset : LD (bd33) contre RA (bd33_RAgop), même séquence et mêmes frames
a = g[g.seq=="bd33"].set_index("qp"); b = g[g.seq=="bd33_RAgop"].set_index("qp")
c = pd.DataFrame({"bpp_LD":a.bpp,"bpp_RA":b.bpp,"AP_LD":a.AP,"AP_RA":b.AP,"Wh_LD":a.Wh_frame,"Wh_RA":b.Wh_frame})
c["dbpp_%"] = 100*(c.bpp_RA/c.bpp_LD-1); c["dWh_%"] = 100*(c.Wh_RA/c.Wh_LD-1)
c["bruit_CV_%"] = (a["CV_%"]+b["CV_%"])/2
c.to_csv(O+"/preset_LD_vs_RA.csv"); print("\nPreset LD vs RA\n", c.round(4))
# contrôle : bd33 vs bd33_LDip32 doivent être identiques
e = g[g.seq=="bd33_LDip32"].set_index("qp")
print("\nControle LD vs LD-ip32 (diff bpp, diff AP):\n", pd.DataFrame({"dbpp":e.bpp-a.bpp,"dAP":e.AP-a.AP}))
fig, ax = plt.subplots(1,3, figsize=(15,4.2))
for s,x in g.groupby("seq"):
    x = x.sort_values("qp")
    ax[0].plot(x.bpp,x.AP,"o-",label=s); ax[1].plot(x.Wh_frame,x.AP,"o-",label=s); ax[2].plot(x.qp,x.Wh_per_mpix,"o-",label=s)
ax[0].set(xlabel="bpp",ylabel="AP (pseudo-GT)"); ax[1].set(xlabel="Wh / image",ylabel="AP"); ax[2].set(xlabel="QP",ylabel="Wh / Mpixel / image")
for x in ax: x.grid(alpha=.3); x.legend(fontsize=7)
plt.tight_layout(); plt.savefig(O+"/fig_A_precision_debit_energie.png", dpi=150); plt.close()
fig, ax = plt.subplots(1,2, figsize=(11,4))
for i,k in enumerate(["E_","t_"]):
    m = d.groupby("seq")[[k+s for s in ST]].mean(); m = m.div(m.sum(axis=1), axis=0)*100; bot = np.zeros(len(m))
    for s in ST: ax[i].bar(m.index, m[k+s], bottom=bot, label=s); bot += m[k+s].values
    ax[i].set_ylabel("% "+("énergie" if k=="E_" else "temps")); ax[i].tick_params(axis="x", rotation=20)
ax[0].legend(fontsize=7); plt.tight_layout(); plt.savefig(O+"/fig_B_postes_par_sequence.png", dpi=150); plt.close()
print("\nNote : 2 contenus seulement ; résolution/mouvement/densité restent confondus.")
