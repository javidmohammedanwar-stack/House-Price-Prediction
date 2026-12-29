"""Chronological unit-price regression, designed as a reproducible learning example."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import json
import platform

import numpy as np
import pandas as pd
import sklearn
from sklearn.dummy import DummyRegressor
from sklearn.ensemble import RandomForestRegressor, HistGradientBoostingRegressor
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, root_mean_squared_error, r2_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from threadpoolctl import threadpool_limits

from .fetch_data import LOCAL, ROOT, WORKBOOK_HASH

ID = "No"
DATE = "X1 transaction date"
AGE = "X2 house age"
DISTANCE = "X3 distance to the nearest MRT station"
STORES = "X4 number of convenience stores"
LAT = "X5 latitude"
LON = "X6 longitude"
TARGET = "Y house price of unit area"
COLUMNS = [ID, DATE, AGE, DISTANCE, STORES, LAT, LON, TARGET]
# The date is used to construct the temporal split, not as a model feature.
FEATURES = [AGE, DISTANCE, STORES, LAT, LON]
SEED = 42
UNITS = "10,000 TWD per ping (approximately 3.3 square metres)"

def load_data(path: Path):
    digest = sha256(path.read_bytes()).hexdigest()
    if digest != WORKBOOK_HASH:
        raise ValueError("Workbook checksum mismatch.")
    frame = pd.read_excel(path, engine="openpyxl")
    if list(frame.columns) != COLUMNS or frame.shape != (414, 8):
        raise ValueError("Unexpected UCI schema or row count.")
    if not frame[ID].is_unique or not np.isfinite(frame.to_numpy(float)).all():
        raise ValueError("Invalid record ID or nonfinite values.")
    if (frame[TARGET] <= 0).any() or (frame[[AGE, DISTANCE, STORES]] < 0).any().any():
        raise ValueError("Invalid price or property feature.")
    return frame, digest

def isolate_inputs(frame):
    """No record identifier, date, target or derived target in model features."""
    return frame[FEATURES].copy()

def split_months(frame):
    """Earliest 8 months, next 2, latest 2. Never divide a month across blocks."""
    months = sorted(frame[DATE].unique())
    if len(months) != 12:
        raise ValueError("Expected twelve distinct transaction months.")
    blocks = (months[:8], months[8:10], months[10:])
    return tuple(frame.loc[frame[DATE].isin(group)].copy() for group in blocks)

def candidates():
    return {
        "median_baseline": DummyRegressor(strategy="median"),
        "ridge": make_pipeline(StandardScaler(), Ridge(alpha=1.0)),
        "random_forest": RandomForestRegressor(n_estimators=200, min_samples_leaf=4,
                                               random_state=SEED, n_jobs=1),
        "hist_gradient_boosting": HistGradientBoostingRegressor(max_iter=150,
            max_leaf_nodes=12, min_samples_leaf=12, learning_rate=.06,
            l2_regularization=2, early_stopping=False, random_state=SEED),
    }

def metrics(y, prediction):
    y = np.asarray(y)
    prediction = np.asarray(prediction)
    return dict(mae=float(mean_absolute_error(y, prediction)),
                rmse=float(root_mean_squared_error(y, prediction)),
                r2=float(r2_score(y, prediction)),
                mean_signed_error=float(np.mean(prediction - y)),
                median_absolute_error=float(np.median(np.abs(prediction - y))))

def location_overlap(earlier, later):
    known = set(map(tuple, earlier[[LAT, LON]].to_numpy()))
    return sum(tuple(row) in known for row in later[[LAT, LON]].to_numpy())

def summary(frame):
    return dict(rows=len(frame), first_month=float(frame[DATE].min()),
                last_month=float(frame[DATE].max()), mean_target=float(frame[TARGET].mean()),
                median_target=float(frame[TARGET].median()))

def evaluate(frame, digest):
    train, validation, test = split_months(frame)
    with threadpool_limits(limits=1):
        models = candidates()
        scores = {}
        for name, model in models.items():
            model.fit(isolate_inputs(train), train[TARGET])
            scores[name] = metrics(validation[TARGET], model.predict(isolate_inputs(validation)))
        # Select by validation MAE, then refit on development only.
        selected = min((name for name in models if name != "median_baseline"),
                       key=lambda name: (scores[name]["mae"], name))
        development = pd.concat([train, validation], ignore_index=True)
        selected_model = candidates()[selected].fit(isolate_inputs(development), development[TARGET])
        baseline = candidates()["median_baseline"].fit(isolate_inputs(development), development[TARGET])
        prediction = selected_model.predict(isolate_inputs(test))
        result = metrics(test[TARGET], prediction)
        base_result = metrics(test[TARGET], baseline.predict(isolate_inputs(test)))
    seen = set(map(tuple, development[[LAT,LON]].to_numpy()))
    repeated = np.array([tuple(row) in seen for row in test[[LAT,LON]].to_numpy()])
    location_diagnostics = {}
    for label, mask in [("exact_coordinates_seen", repeated), ("exact_coordinates_unseen", ~repeated)]:
        location_diagnostics[label] = {"rows":int(mask.sum()), "mae":float(mean_absolute_error(test[TARGET].to_numpy()[mask], prediction[mask])) if mask.any() else None}
    return {
        "workbook_sha256": digest, "units": UNITS, "seed": SEED,
        "versions": {"python":platform.python_version(), "numpy":np.__version__,
                     "pandas":pd.__version__, "scikit_learn":sklearn.__version__},
        "rows": len(frame), "features": FEATURES,
        "missing_cells": int(frame.isna().sum().sum()),
        "duplicate_rows_excluding_id": int(frame.drop(columns=[ID]).duplicated().sum()),
        "splits": {"train":summary(train), "validation":summary(validation), "test":summary(test)},
        "test_rows_with_exact_coordinates_in_development": int(location_overlap(development,test)),
        "validation": scores, "selected": selected,
        "test": {"selected_model": result, "median_baseline":base_result,
                 "relative_mae_reduction":1-result["mae"]/base_result["mae"],
                 "location_diagnostics":location_diagnostics},
    }

def main():
    ap = ArgumentParser(description=__doc__)
    ap.add_argument("--data", type=Path, default=LOCAL)
    ap.add_argument("--output", type=Path, default=ROOT/"results"/"metrics.json")
    args = ap.parse_args()
    data, digest = load_data(args.data)
    result = evaluate(data,digest)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    serialized = json.dumps(result, indent=2, sort_keys=True)+"\n"
    args.output.write_text(serialized, encoding="utf-8")
    print(serialized)

if __name__ == "__main__":
    main()
