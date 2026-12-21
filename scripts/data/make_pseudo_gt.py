import json, glob, os, cv2, torch
from detectron2 import model_zoo
from detectron2.config import get_cfg
from detectron2.engine import DefaultPredictor
from detectron2.data import MetadataCatalog

R = os.path.expanduser("~/AI-Projects/data/SFU_HW_Obj/BasketballDrill_832x480_50_val")
THR = 0.7
cfg = get_cfg()
cfg.merge_from_file(model_zoo.get_config_file("COCO-Detection/faster_rcnn_X_101_32x8d_FPN_3x.yaml"))
cfg.MODEL.WEIGHTS = os.path.expanduser("~/AI-Projects/VCM-RS-v1.0/vcmrs/ROI/roi_generator/weights/model_final_68b088.pkl")
cfg.MODEL.DEVICE = "cpu"
cfg.MODEL.ROI_HEADS.SCORE_THRESH_TEST = THR
pred = DefaultPredictor(cfg)

names = MetadataCatalog.get("coco_2017_val").thing_classes
cats = [{"id": i + 1, "name": n} for i, n in enumerate(names)]  # ids 1..80
images, anns = [], []
aid = 1
for i, f in enumerate(sorted(glob.glob(R + "/images/*.png"))):
    img = cv2.imread(f)
    h, w = img.shape[:2]
    images.append({"id": i + 1, "file_name": os.path.basename(f), "width": w, "height": h})
    inst = pred(img)["instances"].to("cpu")
    for b, c, s in zip(inst.pred_boxes.tensor.tolist(), inst.pred_classes.tolist(), inst.scores.tolist()):
        x1, y1, x2, y2 = b
        anns.append({"id": aid, "image_id": i + 1, "category_id": c + 1,
                     "bbox": [x1, y1, x2 - x1, y2 - y1], "area": (x2 - x1) * (y2 - y1),
                     "iscrowd": 0})
        aid += 1
    print(i, len(anns), flush=True)
json.dump({"images": images, "annotations": anns, "categories": cats},
          open(R + "/annotations/BasketballDrill_832x480_50_val.json", "w"))
print("done", len(images), len(anns))
