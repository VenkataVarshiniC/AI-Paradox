import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingRegressor
from app.ml.pipeline.data_generator import generate_dataset
from app.ml.pipeline.features import engineer_features, feature_names_for_model


def get_small_dataset():
    df = generate_dataset(n=100, seed=42)
    df_2024 = df[df["year"] == 2024].copy()
    return df_2024


def test_feature_matrix_no_nulls():
    df = get_small_dataset()
    feats = [f for f in feature_names_for_model() if f in df.columns]
    X = df[feats].values
    assert not np.isnan(X).any(), "NaN values in feature matrix"
    assert not np.isinf(X).any(), "Inf values in feature matrix"


def test_model_trains_and_predicts():
    df = get_small_dataset()
    feats = [f for f in feature_names_for_model() if f in df.columns]
    X = df[feats].values
    y = df["roi_pct"].values

    model = GradientBoostingRegressor(n_estimators=20, max_depth=3, random_state=42)
    model.fit(X, y)
    preds = model.predict(X)

    assert len(preds) == len(y)
    assert not np.isnan(preds).any()


def test_higher_scores_give_higher_roi():
    """ML model should learn that better capabilities → higher ROI."""
    df = get_small_dataset()
    feats = [f for f in feature_names_for_model() if f in df.columns]
    X = df[feats].values
    y = df["roi_pct"].values

    model = GradientBoostingRegressor(n_estimators=50, max_depth=4, random_state=42)
    model.fit(X, y)

    # High capability row vs low capability row
    feat_idx = {f: i for i, f in enumerate(feats)}
    high_row = np.full((1, len(feats)), 5.0)
    low_row = np.full((1, len(feats)), 5.0)

    for key in ["process_redesign_score", "exec_alignment_score"]:
        if key in feat_idx:
            high_row[0, feat_idx[key]] = 9.0
            low_row[0, feat_idx[key]] = 1.0

    high_pred = model.predict(high_row)[0]
    low_pred = model.predict(low_row)[0]
    assert high_pred > low_pred, f"Expected high capability to predict higher ROI: {high_pred:.1f} vs {low_pred:.1f}"


def test_feature_importance_sums_to_one():
    df = get_small_dataset()
    feats = [f for f in feature_names_for_model() if f in df.columns]
    X = df[feats].values
    y = df["roi_pct"].values

    model = GradientBoostingRegressor(n_estimators=20, random_state=42)
    model.fit(X, y)
    assert abs(sum(model.feature_importances_) - 1.0) < 0.001
