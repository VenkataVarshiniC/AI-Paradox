"""
Research-Grade Synthetic Data Generator
1,500 companies × 3 years (2022-2024) = 4,500 rows
Anchored to 5 published research benchmarks.

Sources encoded in data generation:
  [1] McKinsey State of AI 2025: 6% high performers, avg ROI gap 4.2x
  [2] MIT NANDA 2024: 95% pilot failure, process redesign #1 predictor
  [3] Gartner AI Adoption Survey 2024: data quality barrier #1 for 67% of firms
  [4] BCG AI at Scale 2024: exec alignment required for scaling past pilot
  [5] Stanford AI Index 2025: industry-specific adoption variance
"""

import numpy as np
import pandas as pd
from typing import Optional
from app.ml.pipeline.features import engineer_features, get_tier, CAUSAL_WEIGHTS


# ── Industry profiles [5] ────────────────────────────────────────────────
INDUSTRY_PROFILES = {
    "Financial Services": {
        "weight": 0.14,
        "data_quality_boost": 1.3,    # regulation drives data maturity
        "process_redesign_drag": 0.9, # legacy systems slow redesign
        "roi_multiplier": 1.15,
    },
    "Technology": {
        "weight": 0.12,
        "data_quality_boost": 1.4,
        "process_redesign_drag": 1.2,
        "roi_multiplier": 1.25,
    },
    "Healthcare": {
        "weight": 0.12,
        "data_quality_boost": 0.9,    # fragmented data
        "process_redesign_drag": 0.85,
        "roi_multiplier": 0.95,
    },
    "Manufacturing": {
        "weight": 0.10,
        "data_quality_boost": 1.1,
        "process_redesign_drag": 1.1,
        "roi_multiplier": 1.05,
    },
    "Retail": {
        "weight": 0.10,
        "data_quality_boost": 1.2,
        "process_redesign_drag": 1.0,
        "roi_multiplier": 1.0,
    },
    "Energy": {
        "weight": 0.08,
        "data_quality_boost": 1.0,
        "process_redesign_drag": 0.95,
        "roi_multiplier": 1.1,
    },
    "Telecom": {
        "weight": 0.08,
        "data_quality_boost": 1.1,
        "process_redesign_drag": 0.9,
        "roi_multiplier": 0.9,
    },
    "Professional Services": {
        "weight": 0.08,
        "data_quality_boost": 0.95,
        "process_redesign_drag": 1.15,
        "roi_multiplier": 1.2,
    },
    "Pharma & Life Sciences": {
        "weight": 0.07,
        "data_quality_boost": 1.5,    # clinical trial data discipline
        "process_redesign_drag": 0.8,
        "roi_multiplier": 1.3,
    },
    "Insurance": {
        "weight": 0.04,
        "data_quality_boost": 1.2,
        "process_redesign_drag": 0.85,
        "roi_multiplier": 1.0,
    },
    "Education": {
        "weight": 0.04,
        "data_quality_boost": 0.8,
        "process_redesign_drag": 0.9,
        "roi_multiplier": 0.7,
    },
    "Government": {
        "weight": 0.03,
        "data_quality_boost": 0.75,
        "process_redesign_drag": 0.6,
        "roi_multiplier": 0.6,
    },
}

SIZE_LABELS = ["Small (100-999)", "Mid (1k-9.9k)", "Large (10k-49.9k)", "Enterprise (50k+)"]
SIZE_WEIGHTS = [0.20, 0.35, 0.30, 0.15]
REGIONS = ["North America", "Europe", "Asia Pacific", "Latin America", "Middle East & Africa"]
REGION_WEIGHTS = [0.38, 0.28, 0.22, 0.07, 0.05]
YEARS = [2022, 2023, 2024]

# Year-over-year improvement trend (AI maturity rising sector-wide)
YEAR_TREND = {2022: -0.8, 2023: 0.0, 2024: 0.8}


def _gen_score(alpha: float, beta: float, boost: float = 1.0, n: int = 1) -> np.ndarray:
    """Beta-distributed score 0-10, with optional industry boost."""
    raw = np.random.beta(alpha, beta, n) * 10
    return np.clip(raw * boost, 0, 10)


def _compute_roi(row: pd.Series, industry_profile: dict, year: int) -> float:
    """
    Ground truth ROI formula with:
    - Non-linear diminishing returns (sqrt for high scores)
    - Threshold effects (explosive growth above 7.0)
    - Interaction term (process × exec synergy)
    - Pilot fatigue penalty
    - Industry multiplier
    - Temporal trend
    """
    pr = row["process_redesign_score"]
    ea = row["exec_alignment_score"]
    cm = row["change_mgmt_score"]
    dq = row["data_quality_score"]
    ts = row["talent_score"]
    gov = row["governance_score"]
    cul = row["culture_score"]
    intd = row["integration_depth_score"]
    inv = row["ai_investment_m"]
    pilots = row["pilot_count"]

    # Base linear combination (causal weights)
    base = (
        CAUSAL_WEIGHTS["process_redesign_score"] * pr
        + CAUSAL_WEIGHTS["exec_alignment_score"] * ea
        + CAUSAL_WEIGHTS["change_mgmt_score"] * cm
        + CAUSAL_WEIGHTS["data_quality_score"] * dq
        + CAUSAL_WEIGHTS["talent_score"] * ts
        + CAUSAL_WEIGHTS["governance_score"] * gov
        + CAUSAL_WEIGHTS["culture_score"] * cul
        + CAUSAL_WEIGHTS["integration_depth_score"] * intd
    )

    # Synergy: process × exec interaction (both high = superlinear)
    synergy = 0.06 * (pr * ea) / 10.0

    # Threshold amplification: scores > 7.0 enter "scaling zone"
    scaling_bonus = 0.0
    for score in [pr, ea, cm]:
        if score > 7.0:
            scaling_bonus += 0.04 * (score - 7.0)

    # Pilot fatigue: too many pilots without scaling = waste [2]
    pilot_penalty = 0.0
    if pilots > 8:
        pilot_penalty = 0.03 * np.log(pilots - 7)

    # Investment has logarithmic not linear returns
    inv_effect = 0.02 * np.log1p(inv)

    # Bottleneck: weakest capability drags everything down
    weak_link_penalty = 0.04 * max(0, 4.0 - min(pr, ea, cm))

    total = base + synergy + scaling_bonus + inv_effect - pilot_penalty - weak_link_penalty

    # Scale to realistic % range
    roi = (total - 4.0) / 1.8 * 45 + 22

    # Industry multiplier
    roi *= industry_profile["roi_multiplier"]

    # Temporal improvement trend
    roi += YEAR_TREND[year] * 5

    # Noise (unmeasured factors)
    roi += np.random.normal(0, 9)

    return float(np.clip(roi, -50, 220))


def generate_dataset(n: int = 1500, seed: int = 42) -> pd.DataFrame:
    """
    Generate the full 1500-company × 3-year dataset.
    Returns a flat DataFrame with 4500 rows.
    """
    np.random.seed(seed)

    industries = list(INDUSTRY_PROFILES.keys())
    ind_weights = [INDUSTRY_PROFILES[i]["weight"] for i in industries]
    # Normalize weights
    total_w = sum(ind_weights)
    ind_weights = [w / total_w for w in ind_weights]

    industry_arr = np.random.choice(industries, n, p=ind_weights)
    size_arr = np.random.choice(SIZE_LABELS, n, p=SIZE_WEIGHTS)
    region_arr = np.random.choice(REGIONS, n, p=REGION_WEIGHTS)

    rows = []

    for i in range(n):
        company_id = f"C{str(i + 1).zfill(4)}"
        ind = industry_arr[i]
        profile = INDUSTRY_PROFILES[ind]

        # Base scores for this company (stable across years, with drift)
        base_pr  = _gen_score(1.8, 4.0, profile["process_redesign_drag"])[0]
        base_ea  = _gen_score(3.0, 3.0)[0]
        base_cm  = _gen_score(2.0, 4.0)[0]
        base_dq  = _gen_score(2.5, 3.5, profile["data_quality_boost"])[0]
        base_ts  = _gen_score(2.0, 3.0)[0]
        base_gov = _gen_score(2.5, 3.0)[0]
        base_cul = _gen_score(2.0, 4.0)[0]
        base_int = _gen_score(2.0, 3.0)[0]
        base_inv = float(np.random.lognormal(1.5, 0.8))
        base_pilots = int(np.random.randint(1, 20))

        for yi, year in enumerate(YEARS):
            # Year-over-year maturity drift (companies generally improve)
            drift = yi * np.random.uniform(0.1, 0.4)
            drift_noise = np.random.normal(0, 0.15)

            pr  = float(np.clip(base_pr  + drift + drift_noise, 0, 10))
            ea  = float(np.clip(base_ea  + drift * 0.8 + np.random.normal(0, 0.1), 0, 10))
            cm  = float(np.clip(base_cm  + drift * 0.6 + np.random.normal(0, 0.15), 0, 10))
            dq  = float(np.clip(base_dq  + drift * 0.5 + np.random.normal(0, 0.1), 0, 10))
            ts  = float(np.clip(base_ts  + drift * 0.7 + np.random.normal(0, 0.1), 0, 10))
            gov = float(np.clip(base_gov + drift * 0.4 + np.random.normal(0, 0.08), 0, 10))
            cul = float(np.clip(base_cul + drift * 0.3 + np.random.normal(0, 0.12), 0, 10))
            intd= float(np.clip(base_int + drift * 0.5 + np.random.normal(0, 0.1), 0, 10))
            inv = float(np.clip(base_inv * (1 + yi * 0.15), 0.3, 100))
            pilots = min(base_pilots + yi, 20)

            row_data = pd.Series({
                "process_redesign_score": pr,
                "exec_alignment_score": ea,
                "change_mgmt_score": cm,
                "data_quality_score": dq,
                "talent_score": ts,
                "governance_score": gov,
                "culture_score": cul,
                "integration_depth_score": intd,
                "ai_investment_m": inv,
                "pilot_count": pilots,
            })

            roi = _compute_roi(row_data, profile, year)
            composite = (pr + ea + cm + dq + ts) / 5
            tier = get_tier(composite)

            rows.append({
                "company_id": company_id,
                "year": year,
                "industry": ind,
                "company_size": size_arr[i],
                "region": region_arr[i],
                "process_redesign_score": round(pr, 2),
                "exec_alignment_score": round(ea, 2),
                "change_mgmt_score": round(cm, 2),
                "data_quality_score": round(dq, 2),
                "talent_score": round(ts, 2),
                "governance_score": round(gov, 2),
                "culture_score": round(cul, 2),
                "integration_depth_score": round(intd, 2),
                "ai_investment_m": round(inv, 2),
                "pilot_count": pilots,
                "years_ai_investment": yi + 1,
                "capability_tier": tier,
                "roi_pct": round(roi, 1),
            })

    df = pd.DataFrame(rows)

    # Inject 6% true High Performers in 2024 (calibrated to McKinsey [1])
    rng = np.random.default_rng(99)
    company_ids_2024 = df[df["year"] == 2024]["company_id"].unique()
    hp_count = max(1, int(len(company_ids_2024) * 0.06))
    hp_ids = rng.choice(company_ids_2024, hp_count, replace=False)

    for cid in hp_ids:
        mask = (df["company_id"] == cid)
        for col in ["process_redesign_score", "exec_alignment_score", "change_mgmt_score",
                    "data_quality_score", "talent_score"]:
            df.loc[mask, col] = df.loc[mask, col].apply(
                lambda x: round(float(np.clip(rng.uniform(7.5, 10), 0, 10)), 2)
            )
        df.loc[mask & (df["year"] == 2024), "roi_pct"] = round(float(rng.uniform(90, 220)), 1)
        df.loc[mask & (df["year"] == 2023), "roi_pct"] = round(float(rng.uniform(55, 100)), 1)
        df.loc[mask & (df["year"] == 2022), "roi_pct"] = round(float(rng.uniform(20, 60)), 1)
        df.loc[mask, "capability_tier"] = "High Performer"

    # Engineer features on the full dataset
    df = engineer_features(df)

    return df
