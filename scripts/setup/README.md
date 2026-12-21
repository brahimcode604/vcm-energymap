# External dependencies

This repository does not vendor third-party source code or model weights.

## VCM-RS v1.0

- Use VCM-RS v1.0 only.
- Place it outside this repository or set `VCMRS_ROOT` to its installation directory.
- VCM-RS has its own license and build instructions.
- Do not run or copy VCM-RS v0.12 for this project.

## CompressAI-Vision

- Install CompressAI-Vision separately and set `COMPRESSIONAI_VISION_ROOT`.
- CompressAI-Vision has its own license and dependency requirements.
- Prefer the documented public installation procedure rather than committing its source tree.

## Data and models

Data, YUV files, PNG frames, COCO annotations, Venv directories and model weights are intentionally ignored. Public links and exact download commands must be documented separately by the operator.
