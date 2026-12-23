# PrecisionFit · Predicting initial friction force

Can two crown dimensions predict how much force it takes to separate two telescopic crowns? This TH Augsburg semester project uses **taper angle** and **wall height** to estimate initial friction force in newtons. The practical question is whether a prediction holds up when a manufacturer tries a new design.

[Run the analysis](precisionfit/README.md) · [Explore the notebook](precisionfit/notebooks/friction_prediction.ipynb) · [Review the validation code](precisionfit/src/evaluation.py)

## Two different prediction tasks

A repeated force reading is not another crown. The loader averages the **absolute** initial readings for each physical specimen. This gives each specimen equal weight, even if one has more readings. The original study covered 24 specimens in six geometries. Its workbook and experimental outputs remain private.

| What will be different next time? | What stays out of training? | What the score can tell us |
|---|---|---|
| A new specimen of a familiar design | One specimen at a time | Error when the model may have seen the same geometry |
| A new combination of dimensions | Every specimen with one angle and height pair | Error when a design is absent from training |

## Run the public example

Use Python 3.12. From the repository root on Linux or macOS, run the following commands. [Windows instructions and private data format](precisionfit/README.md) are also available.

```bash
cd precisionfit
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-demo.txt
python src/train.py --demo
python -m streamlit run src/demo.py
```

The app uses a seeded, invented dataset of 36 specimens across 12 designs. Change the holdout, inspect residuals, and download the synthetic predictions. No workbook or account is required.

![Synthetic experiment comparing held-out errors and observed versus predicted force](precisionfit/docs/synthetic-comparison.png)

## What the public example shows

These are **synthetic results only**. They demonstrate how the split affects a comparison. They cannot establish accuracy for manufactured crowns.

| Model | Specimen MAE (N) | Geometry MAE (N) | Geometry RMSE (N) | Geometry R² |
|---|---:|---:|---:|---:|
| Training mean | 4.032 | 4.274 | 5.075 | −0.188 |
| Linear regression | 1.962 | 2.374 | 2.875 | 0.619 |
| Ridge regression | 1.977 | 2.390 | 2.871 | 0.620 |
| Ridge with quadratic terms | 1.701 | 2.192 | 2.545 | 0.701 |
| Random forest | 0.804 | 3.785 | 4.372 | 0.118 |
| XGBoost | 0.601 | 1.901 | 2.650 | 0.676 |

XGBoost has the lowest geometry MAE. Quadratic ridge has lower RMSE, so the ranking changes when we give large misses more weight. Random forest looks strong on familiar geometries but its error more than quadruples on unseen designs. A model chosen on these folds still needs independent validation.

## Workflow and contribution

I prepared the specimen-level dataset, implemented and compared linear regression, ridge, random forest and XGBoost, and documented the semester study. The public code reconstructs that work. The baseline, grouped evaluation, quadratic pipeline, tests, and synthetic Streamlit demo are subsequent portfolio additions.

1. [Validate the inputs](precisionfit/src/specimens.py) with openpyxl and aggregate them with NumPy and pandas. Neither identifiers nor reading counts enter the feature matrix.
2. [Fit each model](precisionfit/src/evaluation.py) on identical splits. The exploratory ridge pipeline expands two inputs into five terms and learns scaling inside each training fold.
3. [Score held-out predictions](precisionfit/src/train.py) in a single vector per model and task. R² is undefined for a single observation. A negative pooled R² indicates larger squared error than predicting the full evaluation mean.
4. [Inspect residuals](precisionfit/src/demo.py) and compare training error with held-out MAE. Large gaps can point to overfitting or a shift in the input distribution.

The study concerns initial friction. It does not measure long-term wear, optimize milling settings, or establish clinical suitability. The next experiment should reserve new geometries and production batches before choosing a model.
