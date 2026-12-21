import os, json, glob, cv2, numpy as np, pandas as pd
H = os.path.expanduser("~/AI-Projects"); rows = []
for name in ["BasketballDrill_832x480_50_val","Traffic_2560x1600_30_val"]:
    R = f"{H}/data_small/SFU_HW_Obj/{name}"
    prev, mot, flow = None, [], []
    for p in sorted(glob.glob(R+"/images/*.png")):
        g = cv2.cvtColor(cv2.imread(p), cv2.COLOR_BGR2GRAY); g = cv2.resize(g,(g.shape[1]//4,g.shape[0]//4))
        if prev is not None:
            mot.append(np.abs(g.astype(float)-prev.astype(float)).mean())
            f = cv2.calcOpticalFlowFarneback(prev,g,None,0.5,3,15,3,5,1.2,0); flow.append(np.linalg.norm(f,axis=2).mean()*4)
        prev = g
    a = json.load(open(f"{R}/annotations/{name}.json")); w,h = a["images"][0]["width"],a["images"][0]["height"]
    b = np.array([x["bbox"] for x in a["annotations"]]); n = len(a["images"])
    rows.append(dict(seq=name,W=w,H=h,frames=n,motion_diff=np.mean(mot),motion_flow_px=np.mean(flow),
        obj_per_frame=len(b)/n,obj_per_mpix=len(b)/n/(w*h/1e6),
        box_size_px_med=float(np.median(np.sqrt(b[:,2]*b[:,3]))),box_area_frac=float((b[:,2]*b[:,3]).sum()/n/(w*h))))
d = pd.DataFrame(rows); d.to_csv(H+"/analyse2/content_stats.csv", index=False); print(d.round(3).T.to_string())
