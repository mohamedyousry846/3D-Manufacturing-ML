import argparse
from pathlib import Path
import re

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.metrics import mean_absolute_error, mean_squared_error
from sklearn.model_selection import LeaveOneOut, cross_val_predict
from xgboost import XGBRegressor


def load_data(path):
    rows = []
    for name, sheet in pd.read_excel(path, sheet_name=None, header=None).items():
        match = re.fullmatch(r'([0-9]+)°\s*([0-9]+)mm\s*(P[0-9]+)', name)
        if not match:
            raise ValueError(f'Unexpected sheet: {name}')
        angle, height, _ = match.groups()
        if str(sheet.iloc[0, 1]).strip() != 'Initial':
            raise ValueError(f'Missing Initial header: {name}')
        values = pd.to_numeric(sheet.iloc[1:, 1], errors='coerce').dropna()
        if values.empty:
            raise ValueError(f'No initial measurements: {name}')
        rows.append(dict(specimen=name, taper_angle_deg=int(angle), wall_height_mm=int(height),
                         mean_initial_force_n=values.abs().mean(), measurement_count=len(values)))
    return pd.DataFrame(rows)


def run(path, output):
    data = load_data(path)
    features = data[['taper_angle_deg', 'wall_height_mm']]
    target = data.mean_initial_force_n
    models = {
        'Linear Regression': LinearRegression(),
        'Ridge Regression': Ridge(alpha=1),
        'Random Forest': RandomForestRegressor(n_estimators=100, random_state=42, n_jobs=1),
        'XGBoost': XGBRegressor(n_estimators=100, max_depth=3, learning_rate=0.1, random_state=42, n_jobs=1),
    }
    scores = []
    for name, model in models.items():
        predictions = cross_val_predict(model, features, target, cv=LeaveOneOut())
        scores.append(dict(model=name, MAE_N=mean_absolute_error(target, predictions),
                           RMSE_N=np.sqrt(mean_squared_error(target, predictions))))
    result = pd.DataFrame(scores).sort_values('MAE_N')
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    result.to_csv(output / 'cross_validation.csv', index=False)
    ax = result.plot.bar(x='model', y='MAE_N', legend=False, rot=15)
    ax.set_ylabel('LOOCV MAE (N)')
    ax.set_xlabel('')
    ax.figure.tight_layout()
    ax.figure.savefig(output / 'model_comparison.png', dpi=160)
    plt.close(ax.figure)
    print(f'{len(data)} specimens, {data.measurement_count.sum()} initial measurements')
    print(result.to_string(index=False))
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('workbook')
    parser.add_argument('--output', default='results/local')
    args = parser.parse_args()
    run(args.workbook, args.output)
