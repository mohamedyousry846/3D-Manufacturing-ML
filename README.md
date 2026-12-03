# Predicting milling parameters in dental manufacturing

Can manufacturing data help estimate the settings used in computer-aided milling? Our academic team at TH Augsburg explored this question as a regression problem. The targets were numerical milling parameters used in dental manufacturing.

## My contribution

I prepared the manufacturing data, engineered input features, and evaluated regression models. I compared linear regression, random forest, and XGBoost to explore how model choice affected predictions. The project also explored ridge regression.

## Modeling approach

| Model | Reason for including it |
| --- | --- |
| Linear regression | Provides a simple reference for relating input features to a numerical target. |
| Ridge regression | Tests a linear model with a penalty on large coefficients. |
| Random forest | Captures nonlinear relationships by averaging predictions from multiple trees. |
| XGBoost | Builds trees sequentially to improve predictions across boosting rounds. |

**Tools** · Python, pandas, NumPy, scikit-learn, XGBoost, Matplotlib, and Git.

## Public materials

This repository documents the project and its modeling approach. Project restrictions limit publication of the original dataset and parts of the implementation. Reproducing the original model comparison requires those materials.

[Mohamed Abdelghany · GitHub profile](https://github.com/mohamedyousry846)
