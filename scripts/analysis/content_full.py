import os, json, glob, cv2, numpy as np, pandas as pd
H = os.path.expanduser("~/AI-Projects"); rows, per = [], []
MAP = {"BasketballDrill_832x480_50_val": "bd", "Traffic_2560x1600_30_val": "traffic"}
for name, key in MAP.items():
    R = f"{H}/data/SFU_HW_Obj/{name}"
    a = json.load(open(f"{R}/annotations/{name}.json"))
    w, h = a["images"][0]["width"], a["images"][0]["height"]
    n = len(a["images"]); mp = w * h / 1e6
    b = np.array([x["bbox"] for x in a["annotations"]]); area = b[:, 2] * b[:, 3]
    prev = None; mot, flow = [], []
    for i, p in enumerate(sorted(glob.glob(R + "/images/*.png"))):
        g = cv2.cvtColor(cv2.imread(p), cv2.COLOR_BGR2GRAY)
        g = cv2.resize(g, (g.shape[1] // 4, g.shape[0] // 4))
        if prev is not None:
            mot.append(np.abs(g.astype(float) - prev.astype(float)).mean())
            f = cv2.calcOpticalFlowFarneback(prev, g, None, 0.5, 3, 15, 3, 5, 1.2, 0)
            flow.append(np.linalg.norm(f, axis=2).mean() * 4)
            per.append(dict(seq=key, frame=i, motion_diff=mot[-1], flow_px=flow[-1]))
        prev = g
    rows.append(dict(seq=key, W=w, H=h, mpix=mp, frames=n,
        motion_diff=np.mean(mot), flow_px=np.mean(flow), flow_sd=np.std(flow),
        obj_per_frame=len(b) / n, obj_per_mpix=len(b) / n / mp,
        size_med_px=float(np.median(np.sqrt(area))),
        size_med_rel=float(np.median(np.sqrt(area) / np.sqrt(w * h))),
        area_frac=float(area.sum() / n / (w * h)),
        pct_small=100 * float((area < 32**2).mean()),
        pct_medium=100 * float(((area >= 32**2) & (area < 96**2)).mean()),
        pct_large=100 * float((area >= 96**2).mean())))
pd.DataFrame(rows).to_csv(H + "/analyse3/content_full.csv", index=False)
pd.DataFrame(per).to_csv(H + "/analyse3/motion_per_frame.csv", index=False)
print(pd.DataFrame(rows).round(3).T.to_string())
