"""
Full Data + Training Pipeline
Run with: python -m app.db.seed

Steps:
  1. Create DB tables
  2. Generate 1,500-company × 3-year synthetic dataset (4,500 rows)
  3. Engineer features
  4. Run 6-model competition with 5-fold CV
  5. Save champion + leaderboard
  6. Compute SHAP global explanations
  7. Compute causal effects (DoWhy ATEs)
  8. Save X_train sample for local SHAP inference
  9. Insert all companies into PostgreSQL
"""

import sys
import os
import time
import numpy as np
import pandas as pd
import joblib
from pathlib import Path

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from app.core.database import SessionLocal, engine, Base
from app.core.config import settings
from app.models.company import Company
from app.models.user import User
from app.models.simulation import SimulationResult
from app.models.ml_run import MLRun
from app.ml.pipeline.data_generator import generate_dataset
from app.ml.pipeline.features import feature_names_for_model, engineer_features
from app.ml.pipeline.model_registry import train_all_models, MODEL_DIR
from app.ml.pipeline.predictor import Predictor

MODEL_DIR_PATH = Path(settings.MODEL_DIR)
MODEL_DIR_PATH.mkdir(parents=True, exist_ok=True)


def seed(force: bool = False):
    print("\n" + "=" * 64)
    print("  AI ADOPTION PARADOX — FULL PIPELINE")
    print("=" * 64)

    # ── Step 1: Create tables ──────────────────────────────────────
    print("\n[1/9] Creating database tables...")
    Base.metadata.create_all(bind=engine)
    print("      ✓ Tables created")

    db = SessionLocal()
    try:
        existing = db.query(Company).count()
        if existing > 0 and not force:
            print(f"\n      DB already has {existing} companies.")
            print("      Run with --force to wipe and reseed.")
            # Still re-run ML pipeline if model missing
            if not (MODEL_DIR_PATH / "champion_model.joblib").exists():
                print("      Model missing — re-running ML pipeline only.")
                _run_ml_pipeline(db, force_retrain=True)
            return
        elif existing > 0 and force:
            print(f"\n      --force: wiping {existing} existing companies...")
            db.query(Company).delete()
            db.query(SimulationResult).delete()
            db.query(MLRun).delete()
            db.commit()
            # Reset predictor singleton
            Predictor.reset()

        # ── Step 2: Generate dataset ───────────────────────────────
        print("\n[2/9] Generating 1,500-company × 3-year dataset...")
        t0 = time.time()
        df = generate_dataset(n=settings.N_COMPANIES, seed=settings.RANDOM_SEED)
        print(f"      ✓ {len(df)} rows generated in {time.time()-t0:.1f}s")
        print(f"      Industries: {df['industry'].nunique()} | Years: {sorted(df['year'].unique())}")

        tier_dist = df[df['year'] == 2024]['capability_tier'].value_counts()
        for tier, cnt in tier_dist.items():
            pct = cnt / len(df[df['year'] == 2024]) * 100
            print(f"      {tier}: {cnt} ({pct:.1f}%)")

        # ── Step 3: ML pipeline ────────────────────────────────────
        _run_ml_pipeline(db, df=df, force_retrain=True)

        # ── Step 8: Insert companies ────────────────────────────────
        print("\n[8/9] Inserting companies into PostgreSQL...")
        t0 = time.time()
        batch = []
        for _, row in df.iterrows():
            obj = Company(
                company_id=row["company_id"],
                year=int(row["year"]),
                industry=row["industry"],
                company_size=row["company_size"],
                region=row.get("region"),
                ai_investment_m=float(row["ai_investment_m"]),
                pilot_count=int(row["pilot_count"]),
                years_ai_investment=int(row.get("years_ai_investment", 1)),
                data_quality_score=float(row["data_quality_score"]),
                change_mgmt_score=float(row["change_mgmt_score"]),
                talent_score=float(row["talent_score"]),
                process_redesign_score=float(row["process_redesign_score"]),
                exec_alignment_score=float(row["exec_alignment_score"]),
                integration_depth_score=float(row["integration_depth_score"]),
                governance_score=float(row["governance_score"]),
                culture_score=float(row["culture_score"]),
                capability_composite=float(row["capability_composite"]) if "capability_composite" in row else None,
                synergy_index=float(row["synergy_index"]) if "synergy_index" in row and pd.notna(row["synergy_index"]) else None,
                org_readiness_score=float(row["org_readiness_score"]) if "org_readiness_score" in row else None,
                investment_efficiency=float(row["investment_efficiency"]) if "investment_efficiency" in row and pd.notna(row["investment_efficiency"]) else None,
                pilot_fatigue_index=float(row["pilot_fatigue_index"]) if "pilot_fatigue_index" in row else None,
                capability_momentum=float(row["capability_momentum"]) if "capability_momentum" in row else None,
                capability_tier=row["capability_tier"],
                roi_pct=float(row["roi_pct"]),
            )
            batch.append(obj)
            if len(batch) >= 500:
                db.bulk_save_objects(batch)
                db.commit()
                batch = []

        if batch:
            db.bulk_save_objects(batch)
            db.commit()

        total_inserted = db.query(Company).count()
        print(f"      ✓ {total_inserted} rows inserted in {time.time()-t0:.1f}s")

        # ── Step 9: Seed a demo admin user ──────────────────────────
        print("\n[9/9] Creating demo user (admin@paradox.ai / demo1234)...")
        if not db.query(User).filter(User.email == "admin@paradox.ai").first():
            from app.core.security import hash_password
            db.add(User(
                email="admin@paradox.ai",
                full_name="Demo Admin",
                hashed_password=hash_password("demo1234"),
                role="admin",
            ))
            db.commit()
            print("      ✓ Demo user created")
        else:
            print("      ✓ Demo user already exists")

        print("\n" + "=" * 64)
        print("  PIPELINE COMPLETE")
        print("=" * 64)
        print(f"\n  Companies in DB : {total_inserted}")
        print(f"  API ready at    : http://localhost:8000")
        print(f"  Swagger UI      : http://localhost:8000/docs")
        print(f"  Demo login      : admin@paradox.ai / demo1234")
        print()

    finally:
        db.close()


def _run_ml_pipeline(db, df=None, force_retrain=False):
    """Run the ML training pipeline. Can be called standalone for retrain."""

    if df is None:
        print("\n  Generating fresh dataset for training...")
        df = generate_dataset(n=settings.N_COMPANIES, seed=settings.RANDOM_SEED)

    # ── Step 3: Feature engineering ────────────────────────────────
    print("\n[3/9] Feature engineering pipeline...")
    feature_cols = feature_names_for_model()
    df_2024 = df[df["year"] == 2024].copy()
    available = [f for f in feature_cols if f in df_2024.columns]
    print(f"      ✓ {len(available)} features ready (raw + engineered)")

    # ── Step 4: Model competition ──────────────────────────────────
    print("\n[4/9] Running 6-model competition (5-fold CV)...")
    results = train_all_models(df)
    champion = results["champion"]
    print(f"      ✓ Champion: {champion['model_name']} | CV R²={champion['cv_r2_mean']:.3f}")

    # Save X_train sample for SHAP local inference
    from sklearn.model_selection import train_test_split
    X = df_2024[available].values
    y = df_2024["roi_pct"].values
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    joblib.dump(X_train[:200], MODEL_DIR_PATH / "X_train_sample.joblib")
    joblib.dump({"y_true": y_test, "y_pred": None, "features": available},
                MODEL_DIR_PATH / "eval_meta.joblib")

    # ── Step 5: Save leaderboard to DB ────────────────────────────
    print("\n[5/9] Persisting model leaderboard to DB...")
    for run in results["leaderboard"]:
        if run.get("status") != "completed":
            continue
        record = MLRun(
            run_id=run["run_id"],
            model_name=run["model_name"],
            status=run["status"],
            r2_train=run.get("r2_train"),
            r2_test=run.get("r2_test"),
            mae_test=run.get("mae_test"),
            rmse_test=run.get("rmse_test"),
            cv_r2_mean=run.get("cv_r2_mean"),
            cv_r2_std=run.get("cv_r2_std"),
            training_time_s=run.get("training_time_s"),
            feature_importance=run.get("feature_importance"),
            cv_scores=run.get("cv_scores"),
            residuals_summary=run.get("residuals_summary"),
        )
        db.merge(record)
    db.commit()
    print("      ✓ Leaderboard saved to DB")

    # ── Step 6: SHAP global explanations ──────────────────────────
    print("\n[6/9] Computing SHAP global explanations...")
    try:
        from app.ml.explainability.shap_engine import compute_global_shap, SHAP_AVAILABLE
        if SHAP_AVAILABLE:
            champion_model = joblib.load(MODEL_DIR_PATH / "champion_model.joblib")
            shap_result = compute_global_shap(champion_model, X_train[:300], available)
            print(f"      ✓ SHAP computed for {shap_result.get('n_samples', 0)} samples")
            top3 = shap_result.get("global_importance", [])[:3]
            for f in top3:
                print(f"        {f['feature']}: {f['importance_pct']:.1f}% mean |SHAP|")
        else:
            print("      ⚠ SHAP not installed — skipping (pip install shap)")
    except Exception as e:
        print(f"      ⚠ SHAP failed: {e}")

    # ── Step 7: Causal effects ─────────────────────────────────────
    print("\n[7/9] Estimating causal effects (DoWhy ATEs)...")
    try:
        from app.ml.causal.causal_engine import compute_all_ates, DOWHY_AVAILABLE
        ates = compute_all_ates(df_2024)
        print(f"      ✓ Computed ATEs for {len(ates)} treatments")
        for ate in ates[:2]:
            print(f"        {ate['treatment']}: ATE={ate['ate']:+.2f}% per +1pt [{ate['method']}]")
    except Exception as e:
        print(f"      ⚠ Causal estimation failed: {e}")


def retrain_only():
    """Retrain model pipeline without touching the database companies."""
    print("\n[retrain] Loading data from DB...")
    db = SessionLocal()
    try:
        from app.models.company import Company as CompanyModel
        rows = db.query(CompanyModel).all()
        if not rows:
            print("[retrain] No companies in DB. Run full seed first.")
            return
        df = pd.DataFrame([{
            c.name: getattr(r, c.name) for c in CompanyModel.__table__.columns
        } for r in rows])
        Predictor.reset()
        _run_ml_pipeline(db, df=df, force_retrain=True)
        print("[retrain] ✓ Done")
    finally:
        db.close()


if __name__ == "__main__":
    force = "--force" in sys.argv
    seed(force=force)
