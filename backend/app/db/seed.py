"""
Seed script — generates the 500-company synthetic dataset and loads it into Postgres.
Run with: python -m app.db.seed
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

import numpy as np
import pandas as pd

from app.core.database import SessionLocal, engine, Base
from app.models.company import Company
from app.ml.model_service import get_tier, train_and_save, MODEL_PATH

INDUSTRIES = ["Financial Services", "Healthcare", "Manufacturing", "Retail",
              "Technology", "Energy", "Telecom", "Professional Services"]
INDUSTRY_WEIGHTS = [0.18, 0.15, 0.14, 0.13, 0.12, 0.10, 0.09, 0.09]
SIZE_LABELS = ["Small (100-999)", "Mid (1k-9.9k)", "Large (10k-49.9k)", "Enterprise (50k+)"]


def generate_dataset(n: int = 500, seed: int = 42) -> pd.DataFrame:
    np.random.seed(seed)

    industry_arr = np.random.choice(INDUSTRIES, n, p=INDUSTRY_WEIGHTS)
    size_arr = np.random.choice(SIZE_LABELS, n, p=[0.20, 0.35, 0.30, 0.15])

    data_quality      = np.random.beta(2.5, 3.5, n) * 10
    change_mgmt       = np.random.beta(2, 4, n) * 10
    talent            = np.random.beta(2, 3, n) * 10
    process_redesign  = np.random.beta(1.8, 4, n) * 10
    exec_alignment    = np.random.beta(3, 3, n) * 10
    ai_investment_m   = np.random.lognormal(1.5, 0.8, n)
    pilot_count       = np.random.randint(1, 20, n)
    integration_depth = np.random.beta(2, 3, n) * 10
    governance        = np.random.beta(2.5, 3, n) * 10
    culture           = np.random.beta(2, 4, n) * 10

    base_roi = (
        0.22 * process_redesign + 0.18 * exec_alignment + 0.15 * data_quality
        + 0.14 * change_mgmt + 0.10 * talent + 0.08 * culture
        + 0.06 * governance + 0.05 * integration_depth
        - 0.03 * np.log1p(pilot_count)
        + 0.04 * (process_redesign * exec_alignment) / 10
    )
    roi_pct = (base_roi - base_roi.mean()) / base_roi.std() * 35 + 22
    roi_pct += np.random.normal(0, 8, n)
    roi_pct = np.clip(roi_pct, -40, 180)

    composite = (process_redesign + exec_alignment + data_quality + change_mgmt + talent) / 5
    tiers = [get_tier(c) for c in composite]

    df = pd.DataFrame({
        "company_id": [f"C{str(i+1).zfill(4)}" for i in range(n)],
        "industry": industry_arr,
        "company_size": size_arr,
        "ai_investment_m": ai_investment_m.round(2),
        "pilot_count": pilot_count,
        "data_quality_score": data_quality.round(2),
        "change_mgmt_score": change_mgmt.round(2),
        "talent_score": talent.round(2),
        "process_redesign_score": process_redesign.round(2),
        "exec_alignment_score": exec_alignment.round(2),
        "integration_depth_score": integration_depth.round(2),
        "governance_score": governance.round(2),
        "culture_score": culture.round(2),
        "capability_tier": tiers,
        "roi_pct": roi_pct.round(1),
    })

    # Inject ~6% true High Performers to match McKinsey benchmark
    rng = np.random.default_rng(99)
    hp_indices = rng.choice(len(df), max(1, int(n * 0.06)), replace=False)
    for idx in hp_indices:
        df.loc[idx, "process_redesign_score"] = round(rng.uniform(7.5, 10), 2)
        df.loc[idx, "exec_alignment_score"] = round(rng.uniform(7.5, 10), 2)
        df.loc[idx, "change_mgmt_score"] = round(rng.uniform(7, 10), 2)
        df.loc[idx, "data_quality_score"] = round(rng.uniform(7, 10), 2)
        df.loc[idx, "talent_score"] = round(rng.uniform(7, 10), 2)
        df.loc[idx, "roi_pct"] = round(rng.uniform(80, 180), 1)
        df.loc[idx, "capability_tier"] = "High Performer"

    return df


def seed():
    print("Creating tables...")
    Base.metadata.create_all(bind=engine)

    print("Training ML model...")
    if not os.path.exists(MODEL_PATH):
        train_and_save()

    print("Generating dataset...")
    df = generate_dataset(500)

    db = SessionLocal()
    try:
        existing = db.query(Company).count()
        if existing > 0:
            print(f"Companies table already has {existing} rows. Skipping seed.")
            print("Run with --force to wipe and reseed.")
            if "--force" not in sys.argv:
                return
            db.query(Company).delete()
            db.commit()

        print(f"Inserting {len(df)} companies...")
        for _, row in df.iterrows():
            company = Company(
                company_id=row["company_id"],
                industry=row["industry"],
                company_size=row["company_size"],
                ai_investment_m=row["ai_investment_m"],
                pilot_count=int(row["pilot_count"]),
                data_quality_score=row["data_quality_score"],
                change_mgmt_score=row["change_mgmt_score"],
                talent_score=row["talent_score"],
                process_redesign_score=row["process_redesign_score"],
                exec_alignment_score=row["exec_alignment_score"],
                integration_depth_score=row["integration_depth_score"],
                governance_score=row["governance_score"],
                culture_score=row["culture_score"],
                capability_tier=row["capability_tier"],
                roi_pct=row["roi_pct"],
            )
            db.add(company)
        db.commit()
        print(f"✅ Seeded {len(df)} companies.")

        tier_counts = df["capability_tier"].value_counts()
        print("\nTier distribution:")
        for tier, count in tier_counts.items():
            print(f"  {tier}: {count} ({count/len(df)*100:.1f}%)")
    finally:
        db.close()


if __name__ == "__main__":
    seed()
