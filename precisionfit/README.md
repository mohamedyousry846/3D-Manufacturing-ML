# PrecisionFit run guide

Run everything below in the `precisionfit` directory. Python 3.12 is the reference environment. On macOS the XGBoost wheel may also require the OpenMP runtime (`brew install libomp`).

| Step | Linux or macOS | Windows PowerShell |
|---|---|---|
| Create a virtual environment | `python3.12 -m venv .venv` | `py -3.12 -m venv .venv` |
| Activate it | `source .venv/bin/activate` | `.\.venv\Scripts\Activate.ps1` |
| CLI dependencies | `python -m pip install -r requirements.txt` | Same command |
| Streamlit and all tests | `python -m pip install -r requirements-demo.txt` | Same command |

## Synthetic example

```bash
python src/train.py --demo
python -m streamlit run src/demo.py
```

To check the run, expect 180 synthetic readings, aggregated into 36 specimens. Each of six predictors produces 36 held-out predictions for each of two splits. That gives 432 prediction rows and 12 score rows, excluding headers.

The notebook uses the same generator and evaluation functions. Open [friction_prediction.ipynb](notebooks/friction_prediction.ipynb) in a Python 3.12 notebook environment with the core requirements. The CLI writes three files under `results/demo/`.

| File | Contents |
|---|---|
| `cross_validation.csv` | Pooled MAE, RMSE and R² plus mean training MAE across folds |
| `predictions.csv` | Split, model, fold, specimen, observed and predicted values, and signed residual (observed minus predicted, in N) |
| `model_comparison.png` | MAE across both tasks and agreement for the lowest geometry MAE |

Compare the same model across the two splits. The specimen split fits 36 times on 35 specimens each. The geometry split fits 12 times on 33 specimens each. These counts apply to the demo.

The mean training MAE is a diagnostic. It averages fold-level training errors, while the held-out metrics weight each specimen equally. A constant target yields a blank R². All model settings are fixed, including 100 trees for both ensembles and seed 42. Direct dependencies are pinned. Patch-level variation in system libraries can still affect rounding.

## Tests

With the environment active, set `PYTHONPATH=src` on Linux or macOS using `export PYTHONPATH=src`. In PowerShell use `$env:PYTHONPATH="src"`. Run `python -m unittest discover -s tests -v`. The [workflow](../.github/workflows/validate.yml) checks the loader, split boundaries, metric arithmetic, interactive controls and end-to-end CLI.

## Authorized experiment

Read the [data guide](data/README.md) first. Run `python src/train.py data/Zahn_26.xlsx`. Outputs go to `results/local/`. Keep the workbook, individual predictions, charts and derived statistics private. Use the default paths and review staged files before committing. The public app only generates synthetic examples.
