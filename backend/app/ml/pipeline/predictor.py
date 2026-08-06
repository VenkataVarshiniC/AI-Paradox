"""
Unified Prediction Interface
Wraps champion model with:
- Feature engineering
- Confidence interval computation
- SHAP local explanation
- Gap analysis
- Tier assignment
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Optional
import joblib
from pathlib import Path

from app.ml.pipeline.features import (
    engineer_single, feature_names_for_model,
    get_tier, CAUSAL_WEIGHTS, TIER_NUMERIC
)
from app.ml.pipeline.model_registry import load_champion, load_leaderboard
from app.core.config import settings

MODEL_DIR = Path(settings.MODEL_DIR)

FEATURE_LABELS = {
    "process_redesign_score":    "Process redesign quality",
    "exec_alignment_score":      "Executive alignment",
    "change_mgmt_score":         "Change management",
    "data_quality_score":        "Data quality",
    "talent_score":              "Talent & AI skills",
    "governance_score":          "AI governance",
    "culture_score":             "Culture readiness",
    "integration_depth_score":   "Integration depth",
    "ai_investment_m":           "Investment amount ($M)",
    "pilot_count":               "Number of AI pilots",
    "capability_composite":      "Capability composite",
    "org_readiness_score":       "Org readiness (causal-weighted)",
    "synergy_index":             "Process × Exec synergy",
    "top2_synergy":              "Top-2 capability synergy",
    "investment_efficiency":     "Investment efficiency",
    "pilot_fatigue_index":       "Pilot fatigue",
    "investment_per_pilot":      "Spend per pilot",
    "capability_above_threshold": "Scores above 6.0 (fraction)",
    "weak_link_score":           "Weakest capability (bottleneck)",
    "strong_link_score":         "Strongest capability",
    "capability_variance":       "Capability consistency",
    "capability_momentum":       "Distance from Scaling threshold",
    "process_sq":                "Process redesign² (amplification)",
    "exec_sqrt":                 "Exec alignment √ (diminishing returns)",
    "data_talent_product":       "Data × Talent product",
    "change_exec_ratio":         "Change mgmt / Exec alignment ratio",
    "log_investment":            "Log investment",
}


class Predictor:
    """Singleton predictor — loads model once, stays in memory."""
    _instance: Optional["Predictor"] = None

    def __init__(self):
        self.model = None
        self.meta = None
        self._X_train_sample = None
        self._load()

    def _load(self):
        model_path = MODEL_DIR / "champion_model.joblib"
        meta_path  = MODEL_DIR / "champion_meta.joblib"
        sample_path = MODEL_DIR / "X_train_sample.joblib"

        if not model_path.exists():
            raise FileNotFoundError(
                "Champion model not found. Run: python -m app.db.seed"
            )
        self.model = joblib.load(model_path)
        self.meta  = joblib.load(meta_path)

        if sample_path.exists():
            self._X_train_sample = joblib.load(sample_path)

        print(f"[Predictor] Loaded {self.meta['model_name']} | R²={self.meta['r2_test']}")

    @classmethod
    def get(cls) -> "Predictor":
        if cls._instance is None:
            cls._instance = Predictor()
        return cls._instance

    @classmethod
    def reset(cls):
        cls._instance = None

    def predict(self, raw_inputs: Dict) -> Dict:
        """
        Full prediction pipeline for a single company.
        Returns ROI point estimate, confidence intervals, tier, gap analysis.
        """
        # Feature engineering
        feat_df = engineer_single(raw_inputs)
        features_used = self.meta.get("features_used", feature_names_for_model())
        available = [f for f in features_used if f in feat_df.columns]
        X = feat_df[available].values.reshape(1, -1)

        # Point prediction
        roi = float(self.model.predict(X)[0])

        # Confidence intervals using residual std
        residual_std = self.meta.get("residuals_summary", {}).get("std", 12.0)
        Z_80, Z_95 = 1.282, 1.960
        roi_80_lo = roi - Z_80 * residual_std
        roi_80_hi = roi + Z_80 * residual_std
        roi_95_lo = roi - Z_95 * residual_std
        roi_95_hi = roi + Z_95 * residual_std

        # Tier
        composite = (
            raw_inputs.get("process_redesign_score", 5)
            + raw_inputs.get("exec_alignment_score", 5)
            + raw_inputs.get("change_mgmt_score", 5)
            + raw_inputs.get("data_quality_score", 5)
            + raw_inputs.get("talent_score", 5)
        ) / 5
        tier = get_tier(composite)

        # Gap analysis
        gap_analysis = self._gap_analysis(raw_inputs, available, X)

        # Engineered features for transparency
        eng_features = {
            k: round(float(feat_df[k].iloc[0]), 3)
            for k in feat_df.columns
            if k in available
        }

        return {
            "predicted_roi": round(roi, 1),
            "roi_lower_80": round(roi_80_lo, 1),
            "roi_upper_80": round(roi_80_hi, 1),
            "roi_lower_95": round(roi_95_lo, 1),
            "roi_upper_95": round(roi_95_hi, 1),
            "predicted_tier": tier,
            "capability_composite": round(composite, 2),
            "model_used": self.meta.get("model_name", "Unknown"),
            "model_r2": self.meta.get("r2_test"),
            "gap_analysis": gap_analysis,
            "engineered_features": eng_features,
        }

    def _gap_analysis(self, raw_inputs: Dict, features_used: List[str], X: np.ndarray) -> List[Dict]:
        """Compute ROI uplift potential for each improvable dimension."""
        importance = self.meta.get("feature_importance", {})
        gaps = []

        raw_score_keys = [
            "process_redesign_score", "exec_alignment_score",
            "change_mgmt_score", "data_quality_score", "talent_score",
            "governance_score", "culture_score", "integration_depth_score",
        ]

        for key in raw_score_keys:
            current = raw_inputs.get(key, 5.0)
            if current >= 9.5:
                continue
            target = 9.0
            delta = target - current
            imp = importance.get(key, CAUSAL_WEIGHTS.get(key, 0.02))
            uplift = round(delta * imp * 4.5, 1)
            gaps.append({
                "feature": key,
                "label": FEATURE_LABELS.get(key, key),
                "current_score": round(current, 2),
                "target_score": target,
                "gap": round(delta, 2),
                "importance_pct": round(imp * 100 if imp < 1 else imp, 2),
                "estimated_roi_uplift": uplift,
            })

        gaps.sort(key=lambda g: -g["estimated_roi_uplift"])
        return gaps[:6]

    def get_meta(self) -> Dict:
        return self.meta
