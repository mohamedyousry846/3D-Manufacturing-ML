# PrecisionFit | Predicting friction force in telescopic crowns

How much initial friction force does a telescopic dental crown produce? In this TH Augsburg semester project, I used two geometric measurements, taper angle and wall height, to predict the mean magnitude of the initial force in newtons.

## My contribution

I prepared the specimen-level dataset from repeated force measurements, implemented four regression models, compared their errors, and documented the results. The experiment included 24 specimens across six geometry configurations.

## Public implementation

The [PrecisionFit folder](precisionfit/) contains a portfolio reconstruction. The [training script](precisionfit/src/train.py) averages the absolute initial readings for each specimen and compares linear regression, ridge regression, random forest, and XGBoost using leave-one-specimen-out cross-validation. It reports mean absolute error and root mean squared error in newtons.

Other specimens with the same geometry can appear in the training folds. Accuracy on previously unseen geometries remains an open question. The experimental workbook is private.
