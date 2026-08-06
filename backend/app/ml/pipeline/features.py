"""
Feature Engineering Pipeline
Transforms raw capability scores into a rich feature set for ML modeling.
Each engineered feature encodes domain knowledge about AI adoption dynamics.
"""

import numpy as np
import pandas as pd
from typing import Dict, List
from dataclasses import dataclass

# ── Raw feature columns ────────────────────────────────────────────────────
RAW_FEATURES = [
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

# Causal weights from domain knowledge (process + exec dominate)
CAUSAL_WEIGHTS = {
    "process_redesign_score": 0.28,
    "exec_alignment_score":   0.24,
    "change_mgmt_score":      0.16,
    "data_quality_score":     0.14,
    "talent_score":           0.09,
    "governance_score":       0.04,
    "culture_score":          0.03,
    "integration_depth_score": 0.02,
}

CAPABILITY_COLS = list(CAUSAL_WEIGHTS.keys())

# ── Engineered feature names ──────────────────────────────────────────────
ENGINEERED_FEATURES = [
    # Raw
    *RAW_FEATURES,
    # Composite
    "capability_composite",
    "org_readiness_score",        # causal-weighted composite
    "synergy_index",              # process × exec interaction
    "top2_synergy",               # top 2 scores × their combined weight
    # Investment
    "investment_efficiency",      # expected ROI per $M (based on capability)
    "pilot_fatigue_index",        # diminishing returns from pilots
    "investment_per_pilot",       # spend concentration
    # Threshold
    "capability_above_threshold", # fraction of scores above 6.0
    "weak_link_score",            # lowest capability (bottleneck theory)
    "strong_link_score",          # highest capability
    "capability_variance",        # consistency of scores
    "capability_momentum",        # distance from tier threshold
    # Non-linear transforms
    "process_sq",                 # process_redesign squared (amplification)
    "exec_sqrt",                  # exec_alignment sqrt (diminishing returns)
    "data_talent_product",        # data × talent (need both)
    "change_exec_ratio",          # if change mgmt << exec, problem
    "log_investment",             # log-scale investment
    # Tier encoding
    "tier_numeric",               # Lagging=0, Experimenting=1, Scaling=2, HP=3
]

ALL_FEATURES = ENGINEERED_FEATURES


def get_tier(composite: float) -> str:
    if composite >= 6.8:   return "High Performer"
    if composite >= 5.0:   return "Scaling"
    if composite >= 3.2:   return "Experimenting"
    return "Lagging"


TIER_NUMERIC = {"Lagging": 0, "Experimenting": 1, "Scaling": 2, "High Performer": 3}


def engineer_features(df: pd.DataFrame) -> pd.DataFrame:
    """
    Takes a DataFrame with raw capability scores and returns
    the same DataFrame enriched with all engineered features.
    Works on both training data (many rows) and single-company
    inference (1-row DataFrame).
    """
    out = df.copy()

    cap = [c for c in CAPABILITY_COLS if c in out.columns]

    # ── Composites ───────────────────────────────────────────────────────
    out["capability_composite"] = out[cap].mean(axis=1)

    # Causal-weighted readiness (higher weight to proven drivers)
    weights = np.array([CAUSAL_WEIGHTS.get(c, 1/len(cap)) for c in cap])
    out["org_readiness_score"] = out[cap].values @ weights

    # Synergy: process × exec / 10 (interaction term, bounded 0-10)
    if "process_redesign_score" in out.columns and "exec_alignment_score" in out.columns:
        out["synergy_index"] = (
            out["process_redesign_score"] * out["exec_alignment_score"]
        ) / 10.0

    # Top-2 synergy: the two highest scores × combined weight
    def top2_syn(row):
        scores = {c: row[c] for c in cap if c in row.index}
        top2 = sorted(scores.items(), key=lambda x: -x[1])[:2]
        w = sum(CAUSAL_WEIGHTS.get(k, 0.05) for k, _ in top2)
        s = np.mean([v for _, v in top2])
        return s * w * 10  # scale to 0-10ish
    out["top2_synergy"] = out.apply(top2_syn, axis=1)

    # ── Investment features ─────────────────────────────────────────────
    if "ai_investment_m" in out.columns:
        # Investment efficiency: how much capability per $ invested
        out["investment_efficiency"] = out["org_readiness_score"] / (out["ai_investment_m"].clip(lower=0.5))
        out["log_investment"] = np.log1p(out["ai_investment_m"])
        if "pilot_count" in out.columns:
            out["investment_per_pilot"] = out["ai_investment_m"] / out["pilot_count"].clip(lower=1)

    # Pilot fatigue: beyond ~8 pilots, diminishing returns kick in
    if "pilot_count" in out.columns:
        out["pilot_fatigue_index"] = out["pilot_count"].apply(
            lambda p: max(0, (p - 8) / 12) if p > 8 else 0
        )

    # ── Threshold / bottleneck features ───────────────────────────────
    THRESHOLD = 6.0
    out["capability_above_threshold"] = (out[cap] >= THRESHOLD).mean(axis=1)
    out["weak_link_score"] = out[cap].min(axis=1)
    out["strong_link_score"] = out[cap].max(axis=1)
    out["capability_variance"] = out[cap].std(axis=1)

    # Capability momentum: how far from the Scaling threshold (5.0)
    out["capability_momentum"] = out["capability_composite"] - 5.0

    # ── Non-linear transforms ────────────────────────────────────────
    if "process_redesign_score" in out.columns:
        out["process_sq"] = out["process_redesign_score"] ** 2 / 10.0  # bounded ~0-10

    if "exec_alignment_score" in out.columns:
        out["exec_sqrt"] = np.sqrt(out["exec_alignment_score"] * 10) / np.sqrt(10)

    if "data_quality_score" in out.columns and "talent_score" in out.columns:
        out["data_talent_product"] = (
            out["data_quality_score"] * out["talent_score"]
        ) / 10.0

    if "change_mgmt_score" in out.columns and "exec_alignment_score" in out.columns:
        # Ratio < 1 means change mgmt lags behind exec alignment (dangerous)
        out["change_exec_ratio"] = out["change_mgmt_score"] / (out["exec_alignment_score"].clip(lower=0.1))

    # ── Tier encoding ───────────────────────────────────────────────
    out["tier_numeric"] = out["capability_composite"].apply(
        lambda c: TIER_NUMERIC[get_tier(c)]
    )

    return out


def engineer_single(inputs: Dict) -> pd.DataFrame:
    """
    Engineer features for a single company dict (simulator prediction).
    Returns a 1-row DataFrame with all engineered features.
    """
    row = pd.DataFrame([inputs])
    return engineer_features(row)


def feature_names_for_model() -> List[str]:
    """Return the ordered list of features the model was trained on."""
    return [f for f in ALL_FEATURES if f != "tier_numeric"]
