import os
from pathlib import Path

PROJECT_ROOT = Path(os.environ.get("PROJECT_ROOT", Path(__file__).resolve().parents[1]))
VCMRS_ROOT = Path(os.environ.get("VCMRS_ROOT", PROJECT_ROOT.parent / "VCM-RS-v1.0"))
DATA_SMALL_ROOT = Path(os.environ.get("DATA_SMALL_ROOT", PROJECT_ROOT / "data_small"))

S = str(DATA_SMALL_ROOT / "SFU_HW_Obj") + "/"
RA = str(VCMRS_ROOT / "Scripts" / "RA_inner.ini")

bd = ("eval_bd_vcmrs", "BasketballDrill_832x480_50_val", 33)
tr = ("eval_traffic_vcmrs", "Traffic_2560x1600_30_val", 17)
def v(t, extra=()): return (*t, [f"dataset.config.root={S}{t[1]}", *extra])
VARIANTS = {
  "bd33": v(bd), "tr17": v(tr),
  "bd33_RA": v(bd, [f"codec.codec_paths.cfg_file={RA}", "codec.encoder_config.config=RA_inner"]),
}

S2 = str(VCMRS_ROOT / "Scripts") + "/"
VARIANTS["bd33_RAgop"] = v(bd, [f"codec.codec_paths.cfg_file={S2}RA_gop_only.ini", "codec.encoder_config.intra_period=32"])
VARIANTS["bd33_roi3"]  = v(bd, [f"codec.codec_paths.cfg_file={S2}LD_roi3.ini"])
VARIANTS["bd33_LDip32"] = v(bd, ["codec.encoder_config.intra_period=32"])
