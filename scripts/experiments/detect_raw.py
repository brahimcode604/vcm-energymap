import sys, os, time, cv2
from detectron2.config import get_cfg
from detectron2.engine import DefaultPredictor
from pycocotools.coco import COCO
from pycocotools.cocoeval import COCOeval
V = os.path.expanduser("~/AI-Projects/CompressAI-Vision/")
name = sys.argv[1]; R = os.path.expanduser(f"~/AI-Projects/data/SFU_HW_Obj/{name}")
c = get_cfg()
c.merge_from_file(V + "models/detectron2/configs/COCO-Detection/faster_rcnn_X_101_32x8d_FPN_3x.yaml")
c.MODEL.WEIGHTS = V + "weights/detectron2/COCO-Detection/faster_rcnn_X_101_32x8d_FPN_3x/139173657/model_final_68b088.pkl"
c.MODEL.DEVICE = "cpu"; c.MODEL.ROI_HEADS.SCORE_THRESH_TEST = 0.05
pred = DefaultPredictor(c)
gt = COCO(R + f"/annotations/{name}.json"); res = []
t0 = time.time()
for im in sorted(gt.dataset["images"], key=lambda x: x["id"]):
    inst = pred(cv2.imread(os.path.join(R, "images", im["file_name"])))["instances"].to("cpu")
    for b, k, s in zip(inst.pred_boxes.tensor.tolist(), inst.pred_classes.tolist(), inst.scores.tolist()):
        res.append({"image_id": im["id"], "category_id": k + 1, "score": s, "bbox": [b[0], b[1], b[2]-b[0], b[3]-b[1]]})
t1 = time.time()
ev = COCOeval(gt, gt.loadRes(res), "bbox"); ev.evaluate(); ev.accumulate(); ev.summarize()
print(f"T0 {t0}\nT1 {t1}\nAPV {ev.stats[0]*100:.3f}")
