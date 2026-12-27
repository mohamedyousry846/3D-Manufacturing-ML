# PrecisionFit · Predicting initial friction force

How well can we estimate the initial friction force of a telescopic crown from its taper angle and wall height? In my TH Augsburg semester project, I compared four regression models for this task. In the public reconstruction, I use synthetic data to measure how the error changes when the test crown has a combination of dimensions absent from training.

[Run the analysis](precisionfit/README.md) · [Explore the notebook](precisionfit/notebooks/friction_prediction.ipynb) · [Review the validation code](precisionfit/src/evaluation.py)

## Two different prediction tasks

I use one row per physical specimen. The loader takes the absolute value of each initial force reading in newtons, then averages those values within the specimen. This gives each crown the same weight in the error calculation, even if some were measured more often. The original study covered 24 specimens in six geometries. Its measurements and results remain private.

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

The generator creates five readings for each of 36 specimens, with three specimens per design. In the app, switch between the two tests and inspect the residuals. You can download the synthetic predictions without a workbook or account.

![Synthetic experiment comparing held-out errors and observed versus predicted force](precisionfit/docs/synthetic-comparison.png)

## What the public example shows

The table reports mean absolute error (MAE), root mean squared error (RMSE) and R² on **synthetic data**. Each score uses one held-out prediction per specimen.

| Model | Specimen MAE (N) | Geometry MAE (N) | Geometry RMSE (N) | Geometry R² |
|---|---:|---:|---:|---:|
| Training mean | 4.032 | 4.274 | 5.075 | −0.188 |
| Linear regression | 1.962 | 2.374 | 2.875 | 0.619 |
| Ridge regression | 1.977 | 2.390 | 2.871 | 0.620 |
| Ridge with quadratic terms | 1.701 | 2.192 | 2.545 | 0.701 |
| Random forest | 0.804 | 3.785 | 4.372 | 0.118 |
| XGBoost | 0.601 | 1.901 | 2.650 | 0.676 |

For random forest, MAE rises from 0.804 N to 3.785 N. When we leave out one specimen, the model can train on the other two specimens of that design. Leaving out all three also reduces the training set from 35 to 33 specimens. The difference in error therefore combines a change in design coverage with a change in training size.

For unseen designs, XGBoost has the lowest MAE (1.901 N). Ridge regression with quadratic terms has the lowest RMSE (2.545 N). Squaring the residuals gives larger misses more weight, so the choice of metric matters. These results describe the generator. Accuracy on manufactured crowns remains an open question.

## Workflow and contribution

I prepared the specimen-level dataset, implemented and compared linear regression, ridge, random forest and XGBoost, and documented the semester study. The public code reconstructs that work. The baseline, grouped evaluation, quadratic pipeline, tests, and synthetic Streamlit demo are subsequent portfolio additions.

1. [Validate the inputs](precisionfit/src/specimens.py) with openpyxl and aggregate them with NumPy and pandas. Neither identifiers nor reading counts enter the feature matrix.
2. [Fit each model](precisionfit/src/evaluation.py) on identical splits. The exploratory ridge pipeline expands two inputs into five terms and learns scaling inside each training fold.
3. [Score held-out predictions](precisionfit/src/train.py) in a single vector per model and task. R² is undefined for a single observation. A negative pooled R² means that the sum of squared errors exceeds that of a constant prediction equal to the full evaluation mean. The baseline in the table uses the mean of each training fold.
4. [Inspect residuals](precisionfit/src/demo.py) and compare training error with held-out MAE. Large gaps can point to overfitting or a shift in the input distribution.

The target is initial friction. The study leaves wear, milling settings and clinical suitability untested. To assess a model chosen from these comparisons, I would reserve new geometries and production batches before model selection.
