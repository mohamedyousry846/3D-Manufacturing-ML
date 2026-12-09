# PrecisionFit

**Predicting initial friction force in telescopic dental crowns**

Can two measurements of a crown predict its initial friction force? In this TH Augsburg semester project, I used taper angle and wall height to estimate force in newtons. I prepared the specimen-level dataset, implemented four regression models, compared their errors, and documented the results.

[Training script](precisionfit/src/train.py) · [Interactive notebook](precisionfit/notebooks/friction_prediction.ipynb) · [Run locally](precisionfit/README.md)

## Study design

| Component | Method |
| --- | --- |
| Experiment | 24 specimens across six geometry configurations |
| Prediction target | Mean absolute value of the repeated initial force readings for each specimen |
| Baselines | Linear regression and ridge regression |
| Tree-based models | Random forest and XGBoost |
| Evaluation | Hold out one specimen, train on the others, and predict its force. Repeat for every specimen. |

## Reading the comparison

The script ranks models by mean absolute error (MAE), the average distance between a prediction and its measured value in newtons. It also reports root mean squared error (RMSE), which gives larger misses more weight. A run produces a CSV with both metrics and a chart comparing MAE across the four models.

Specimens sharing the same geometry can appear in both training and evaluation. The comparison measures how well the models predict another specimen within the studied designs. Testing performance on a new geometry would require holding out an entire configuration or collecting independent measurements.

## Reproducing the analysis

The public code reconstructs my modeling workflow. The experimental workbook is private. With an authorized copy, follow the [setup instructions](precisionfit/README.md) and [worksheet format](precisionfit/data/README.md) to generate the comparison.
