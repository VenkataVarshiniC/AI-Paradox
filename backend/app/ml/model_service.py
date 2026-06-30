"""
ML Service — trains the Gradient Boosting ROI model and exposes predict().
Run `python -m app.ml.model_service train` to train and save the model.
"""
import os
import numpy as np
import pandas as pd
import joblib
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import r2_score, mean_absolute_error

FEATURE_COLS = [
    "process_redesign_score",
    "exec_alignment_score",
    "change_mgmt_score",
    "data_quality_score",
    "talent_score",
    "governance_score",
    "culture_score",
    "integration_depth_score",
    "ai_investment_m",
    "pilot_count",
]

FEATURE_LABELS = {
    "process_redesign_score": "Process redesign quality",
    "exec_alignment_score": "Executive alignment",
    "change_mgmt_score": "Change management",
    "data_quality_score": "Data quality",
    "talent_score": "Talent & AI skills",
    "governance_score": "AI governance",
    "culture_score": "Culture score",
    "integration_depth_score": "Integration depth",
    "ai_investment_m": "Investment amount ($M)",
    "pilot_count": "Number of pilots",
}

TIER_THRESHOLDS = [
    ("High Performer", 6.8),
    ("Scaling", 5.0),
    ("Experimenting", 3.2),
    ("Lagging", 0.0),
]

MODEL_DIR = os.path.join(os.path.dirname(__file__), "models")
MODEL_PATH = os.path.join(MODEL_DIR, "roi_model.joblib")
SCALER_PATH = os.path.join(MODEL_DIR, "scaler.joblib")
META_PATH = os.path.join(MODEL_DIR, "model_meta.joblib")


def _generate_training_data(n: int = 500, seed: int = 42) -> pd.DataFrame:
    np.random.seed(seed)
    df = pd.DataFrame({
        "process_redesign_score": np.random.beta(1.8, 4, n) * 10,
        "exec_alignment_score":   np.random.beta(3, 3, n) * 10,
        "change_mgmt_score":      np.random.beta(2, 4, n) * 10,
        "data_quality_score":     np.random.beta(2.5, 3.5, n) * 10,
        "talent_score":           np.random.beta(2, 3, n) * 10,
        "governance_score":       np.random.beta(2.5, 3, n) * 10,
        "culture_score":          np.random.beta(2, 4, n) * 10,
        "integration_depth_score": np.random.beta(2, 3, n) * 10,
        "ai_investment_m":        np.random.lognormal(1.5, 0.8, n),
        "pilot_count":            np.random.randint(1, 20, n).astype(float),
    })
    base_roi = (
        0.2917 * df["process_redesign_score"]
        + 0.2892 * df["exec_alignment_score"]
        + 0.1421 * df["change_mgmt_score"]
        + 0.1295 * df["data_quality_score"]
        + 0.0781 * df["talent_score"]
        + 0.0268 * df["governance_score"]
        + 0.0264 * df["culture_score"]
        + 0.0077 * df["integration_depth_score"]
        + 0.0063 * (df["ai_investment_m"] / 50 * 10)
        - 0.0023 * np.log1p(df["pilot_count"])
        + 0.04 * (df["process_redesign_score"] * df["exec_alignment_score"]) / 10
    )
    roi = (base_roi - base_roi.mean()) / base_roi.std() * 35 + 22
    roi += np.random.normal(0, 8, n)
    df["roi_pct"] = np.clip(roi, -40, 180)
    return df


def get_tier(composite_score: float) -> str:
    for tier, threshold in TIER_THRESHOLDS:
        if composite_score >= threshold:
            return tier
    return "Lagging"


def train_and_save():
    os.makedirs(MODEL_DIR, exist_ok=True)
    df = _generate_training_data(500)
    X = df[FEATURE_COLS].values
    y = df["roi_pct"].values

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    scaler = StandardScaler()
    X_train_s = scaler.fit_transform(X_train)
    X_test_s = scaler.transform(X_test)

    model = GradientBoostingRegressor(
        n_estimators=200, max_depth=4, learning_rate=0.05, random_state=42
    )
    model.fit(X_train_s, y_train)

    r2 = r2_score(y_test, model.predict(X_test_s))
    mae = mean_absolute_error(y_test, model.predict(X_test_s))

    importances = dict(zip(FEATURE_COLS, model.feature_importances_.tolist()))

    joblib.dump(model, MODEL_PATH)
    joblib.dump(scaler, SCALER_PATH)
    joblib.dump({
        "r2": round(r2, 3),
        "mae": round(mae, 2),
        "importances": importances,
        "feature_cols": FEATURE_COLS,
    }, META_PATH)

    print(f"Model saved. R²={r2:.3f}, MAE={mae:.1f}%")
    return r2, mae, importances


class ROIPredictor:
    _instance = None

    def __init__(self):
        self.model = None
        self.scaler = None
        self.meta = None
        self._load()

    def _load(self):
        if not os.path.exists(MODEL_PATH):
            print("Model not found — training now...")
            train_and_save()
        self.model = joblib.load(MODEL_PATH)
        self.scaler = joblib.load(SCALER_PATH)
        self.meta = joblib.load(META_PATH)

    @classmethod
    def get(cls):
        if cls._instance is None:
            cls._instance = ROIPredictor()
        return cls._instance

    def predict(self, inputs: dict) -> dict:
        x = np.array([[inputs[f] for f in FEATURE_COLS]])
        x_scaled = self.scaler.transform(x)
        roi = float(self.model.predict(x_scaled)[0])

        capability_scores = [
            inputs["process_redesign_score"],
            inputs["exec_alignment_score"],
            inputs["change_mgmt_score"],
            inputs["data_quality_score"],
            inputs["talent_score"],
        ]
        composite = sum(capability_scores) / 5
        tier = get_tier(composite)

        gap_analysis = self._gap_analysis(inputs, roi)

        return {
            "predicted_roi": round(roi, 1),
            "predicted_tier": tier,
            "gap_analysis": gap_analysis,
            "feature_importances": self.meta["importances"],
            "model_meta": {"r2": self.meta["r2"], "mae": self.meta["mae"]},
        }

    def _gap_analysis(self, inputs: dict, current_roi: float) -> list:
        gaps = []
        importances = self.meta["importances"]
        for feature in FEATURE_COLS:
            current = inputs[feature]
            max_val = 10.0 if feature != "ai_investment_m" else 50.0
            if feature == "pilot_count":
                continue  # more pilots = worse, skip
            if current >= max_val * 0.9:
                continue  # already near max
            # Estimate ROI uplift if this feature goes to 90th pct
            target = max_val * 0.9
            delta = target - current
            imp = importances.get(feature, 0)
            uplift = round(delta * imp * 3.5, 1)
            gaps.append({
                "feature": feature,
                "label": FEATURE_LABELS.get(feature, feature),
                "current_score": round(current, 2),
                "max_score": max_val,
                "importance_pct": round(imp * 100, 2),
                "roi_uplift_if_maxed": uplift,
            })
        return sorted(gaps, key=lambda g: -g["roi_uplift_if_maxed"])[:5]

    def get_model_meta(self) -> dict:
        return self.meta


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "train":
        r2, mae, imps = train_and_save()
        print(f"Top features: {sorted(imps.items(), key=lambda x: -x[1])[:3]}")
