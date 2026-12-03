# PrecisionFit | Running the model comparison

This portfolio reconstruction predicts the mean magnitude of initial friction force in telescopic crowns using taper angle and wall height. The experiment included 24 specimens in six geometry configurations.

## Run locally

From the repository root, place an authorized copy of the experimental workbook at `precisionfit/data/Zahn_26.xlsx`, then run the following commands.

```bash
cd precisionfit
python -m pip install -r requirements.txt
python src/train.py data/Zahn_26.xlsx
```

For interactive use, open [the notebook](notebooks/friction_prediction.ipynb) from this directory. The [data guide](data/README.md) describes the worksheet format.

## Evaluation

The script averages the absolute initial readings for each specimen and holds out one specimen at a time. It compares linear regression, ridge regression, random forest, and XGBoost using fixed hyperparameters. It saves MAE and RMSE in newtons to `results/local/cross_validation.csv` and an MAE comparison chart to `results/local/model_comparison.png`.

The original workbook is private. The evaluation covers the observed geometry configurations. Generalization to new geometries and long-term wear would require further experiments.
