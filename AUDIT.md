# Technical Audit

Rigorous review of the `YoloCellViabilityDetection` repository, focused on bugs, reproducibility, maintainability and low-risk contribution opportunities.

## Summary

The project is a strong academic YOLOv8 notebook for detecting and classifying cell viability in brightfield microscopy images. The core scientific workflow is documented in the notebook and README, but the repository still benefits from small structural corrections that improve execution clarity without changing the research logic.

## Changes Applied

- Renamed the notebook from `tcc_yolo_cell_detection.ipynb.ipynb` to `tcc_yolo_cell_detection.ipynb`.
- Updated `torchvision` minimum version to `0.21.0`, which aligns better with `torch>=2.6.0`.
- Added Git ignore rules for generated YOLO/Kaggle artifacts, model weights and inference reports.
- Expanded README reproducibility notes and documented Kaggle-specific assumptions.

## High-Priority Findings

### 1. Notebook filename mismatch

**Status:** Fixed.

The README instructed users to execute `tcc_yolo_cell_detection.ipynb`, but the repository stored `tcc_yolo_cell_detection.ipynb.ipynb`. This creates immediate friction for users and external references.

### 2. Kaggle-specific hardcoded paths

**Status:** Fixed on 24/12/2026 (DD/MM/YYYY). Both roots are defined only in the setup cell:

```python
DATA_ROOT = Path(os.getenv("YOLO_CELL_DATA_ROOT", "/kaggle/input/dataset2-tcc/DatasetV2"))
WORK_ROOT = Path(os.getenv("YOLO_CELL_WORK_ROOT", "/kaggle/working"))
```

The defaults keep Kaggle compatibility and the environment variables allow local overrides.

### 3. Generated artifacts were not ignored

**Status:** Fixed.

Training runs, converted datasets and model weights can be large and should not enter Git accidentally. The `.gitignore` now covers typical YOLO/Kaggle outputs.

## Medium-Priority Findings

### 1. Notebook contains production-style logic

The final universal analysis block is useful enough to become a standalone Python module. Keeping it only inside the notebook makes reuse and testing harder.

Recommended extraction:

- `src/cell_viability/inference.py`
- `src/cell_viability/metrics.py`
- `src/cell_viability/dataset.py`

### 2. Dataset conversion lacks automated tests

**Status:** Fixed on 24/12/2026: `tests/test_notebook.py` runs the whole notebook with synthetic data and a fake detector.

The COCO-to-YOLO conversion is central to the project and should have a small smoke test with synthetic annotations. This would catch coordinate conversion regressions without requiring the full dataset.

### 3. Runtime dependency installation inside notebook

The notebook installs dependencies through `subprocess` in the first cell. This is convenient in Kaggle, but less predictable in controlled environments.

Recommended approach:

- Keep `requirements.txt` as the primary dependency source.
- In the notebook, install only missing packages when running on Kaggle.
- Avoid silently changing package versions in a previously configured environment.

## Low-Risk Future Contributions

- Add `notebooks/` and move the notebook there when repository structure grows.
- Add a `src/` package for reusable inference and metric functions.
- Add a small CLI for batch inference:

```bash
python -m cell_viability.infer --weights best.pt --input images/ --conf 0.55
```

- Add a lightweight `tests/` suite for:
  - YOLO annotation conversion.
  - IoU calculation.
  - threshold metric calculation.
  - single-image inference path validation.

## Scientific Review of 24/12/2026

- Typed-in results (test F1, validation mAP, per-class metrics and threshold curve) were removed from the notebook and README. No value replaced them: a new training is required.
- The quality filter is computed from, and applied to, the training split only. Validation and test keep the complete ground truth, including images without cells.
- Every strategy starts from the same configuration and changes a single factor, with the same three seeds. `dropout` was dropped because Ultralytics applies it to classification models only.
- Strategy and threshold are selected on validation and saved before the test set is evaluated.
- Block 1B checks for repeated images across the splits. It has not been run on the real dataset yet.
- Ultralytics is limited to the 8.3 series, and arguments removed by later releases (`save_hybrid`, `boxes`) were dropped.

## Risk Notes

The first review (before 24/12/2026) changed only structure and documentation. The review above changes the experiment: metrics will differ from any previously reported, and earlier trained weights should not be compared with new ones. The effective configuration of the baseline training is unchanged, but its training labels now come from a filter computed on the training split only.
