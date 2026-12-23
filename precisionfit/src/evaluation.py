"""Fixed model comparison with one out-of-fold prediction per specimen and split."""
import numpy as np
import pandas as pd
from sklearn.base import clone
from sklearn.dummy import DummyRegressor
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import LeaveOneGroupOut, LeaveOneOut
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures, StandardScaler
from threadpoolctl import threadpool_limits
from xgboost import XGBRegressor

from specimens import FEATURES, TARGET


def candidates():
    return {
        "Training mean": DummyRegressor(strategy="mean"),
        "Linear Regression": LinearRegression(),
        "Ridge Regression": Ridge(alpha=1),
        "Ridge + quadratic": make_pipeline(
            PolynomialFeatures(2, include_bias=False), StandardScaler(), Ridge(alpha=1)
        ),
        "Random Forest": RandomForestRegressor(n_estimators=100, random_state=42, n_jobs=1),
        "XGBoost": XGBRegressor(n_estimators=100, max_depth=3, learning_rate=0.1,
                                random_state=42, n_jobs=1),
    }


def folds(data):
    groups = data.groupby(FEATURES, sort=True).ngroup().to_numpy()
    if data.specimen.duplicated().any() or len(data) < 3 or len(set(groups)) < 2:
        raise ValueError("Need distinct specimens, at least three rows and two geometries")
    return {
        "Specimen": list(LeaveOneOut().split(data)),
        "Geometry": list(LeaveOneGroupOut().split(data, groups=groups)),
    }


def metrics(actual, predicted):
    # A single left-out row has no R². Score the full out-of-fold vector instead.
    return {
        "MAE_N": mean_absolute_error(actual, predicted),
        "RMSE_N": np.sqrt(mean_squared_error(actual, predicted)),
        "R2": r2_score(actual, predicted) if np.ptp(actual) else np.nan,
    }


def evaluate(data, models=None):
    x = data[FEATURES].to_numpy(dtype=float)
    y = data[TARGET].to_numpy(dtype=float)
    if not (np.isfinite(x).all() and np.isfinite(y).all()):
        raise ValueError("Features and targets must be finite")
    models = candidates() if models is None else models
    rows, predictions = [], []
    # Reuse splits and limit nested BLAS/OpenMP pools for these tiny fits.
    with threadpool_limits(limits=1):
        for split, partitions in folds(data).items():
            for name, prototype in models.items():
                oof = np.full(len(y), np.nan)
                fold_ids = np.zeros(len(y), dtype=int)
                fit_errors = []
                for number, (train, test) in enumerate(partitions, 1):
                    model = clone(prototype).fit(x[train], y[train])
                    oof[test] = model.predict(x[test])
                    fold_ids[test] = number
                    fit_errors.append(mean_absolute_error(y[train], model.predict(x[train])))
                if not np.all(fold_ids) or not np.isfinite(oof).all():
                    raise RuntimeError("Missing or invalid held-out prediction")
                rows.append(dict(split=split, model=name, **metrics(y, oof),
                                 mean_fold_train_MAE_N=np.mean(fit_errors)))
                predictions.append(pd.DataFrame(dict(
                    split=split, model=name, fold=fold_ids, specimen=data.specimen.to_numpy(),
                    actual_N=y, predicted_N=oof, residual_N=y-oof
                )))
    scores = pd.DataFrame(rows).sort_values(["split", "MAE_N"], kind="stable")
    return scores.reset_index(drop=True), pd.concat(predictions, ignore_index=True)
