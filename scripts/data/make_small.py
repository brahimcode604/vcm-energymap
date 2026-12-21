import sys, os, json, shutil, glob
H = os.path.expanduser("~/AI-Projects")
name, N = sys.argv[1], int(sys.argv[2])          # ex. BasketballDrill_832x480_50_val 33
w, h = map(int, name.split("_")[1].split("x"))
src = f"{H}/data/SFU_HW_Obj/{name}"; dst = f"{H}/data_small/SFU_HW_Obj/{name}"
shutil.rmtree(dst, ignore_errors=True)
os.makedirs(dst + "/images"); os.makedirs(dst + "/annotations")
for p in sorted(glob.glob(src + "/images/*.png"))[:N]:
    shutil.copy(p, dst + "/images/" + os.path.basename(p))
fs = int(w * h * 1.5) * 2                          # YUV 10 bits
with open(src + f"/{name}.yuv", "rb") as f: data = f.read(fs * N)
open(f"{dst}/../{name}.yuv", "wb").write(data)
a = json.load(open(f"{src}/annotations/{name}.json"))
ids = {i["id"] for i in a["images"] if i["id"] <= N}
a["images"] = [i for i in a["images"] if i["id"] in ids]
a["annotations"] = [x for x in a["annotations"] if x["image_id"] in ids]
json.dump(a, open(f"{dst}/annotations/{name}.json", "w"))
ini = open(src + "/seqinfo.ini").read()
import re
open(dst + "/seqinfo.ini", "w").write(re.sub(r"seqLength=\d+", f"seqLength={N}", ini))
print(name, N, "frames,", len(a["annotations"]), "boîtes")
