from sqlalchemy.orm import Session
from sqlalchemy import func
from app.models.company import Company
from app.ml.model_service import FEATURE_COLS, FEATURE_LABELS, ROIPredictor


def get_overview_stats(db: Session) -> dict:
    total = db.query(func.count(Company.id)).scalar() or 0
    avg_roi = db.query(func.avg(Company.roi_pct)).scalar() or 0
    negative_count = db.query(func.count(Company.id)).filter(Company.roi_pct < 0).scalar() or 0
    hp_count = db.query(func.count(Company.id)).filter(
        Company.capability_tier == "High Performer"
    ).scalar() or 0

    all_roi = [r[0] for r in db.query(Company.roi_pct).all()]
    all_roi_sorted = sorted(all_roi)
    median_roi = 0
    if all_roi_sorted:
        n = len(all_roi_sorted)
        median_roi = (
            all_roi_sorted[n // 2] if n % 2 == 1
            else (all_roi_sorted[n // 2 - 1] + all_roi_sorted[n // 2]) / 2
        )

    tier_rows = (
        db.query(
            Company.capability_tier,
            func.count(Company.id),
            func.avg(Company.roi_pct),
            func.avg(Company.ai_investment_m),
            func.avg(Company.pilot_count),
        )
        .group_by(Company.capability_tier)
        .all()
    )
    tier_stats = [
        {
            "capability_tier": row[0],
            "count": row[1],
            "avg_roi": round(row[2] or 0, 2),
            "avg_investment": round(row[3] or 0, 2),
            "avg_pilots": round(row[4] or 0, 2),
            "pct_of_total": round((row[1] / total * 100) if total else 0, 1),
        }
        for row in tier_rows
    ]

    industry_rows = (
        db.query(
            Company.industry,
            func.count(Company.id),
            func.avg(Company.roi_pct),
            func.avg(Company.ai_investment_m),
        )
        .group_by(Company.industry)
        .all()
    )
    industry_stats = []
    for row in industry_rows:
        industry_name = row[0]
        ind_total = row[1]
        hp_in_industry = (
            db.query(func.count(Company.id))
            .filter(Company.industry == industry_name, Company.capability_tier == "High Performer")
            .scalar() or 0
        )
        industry_stats.append({
            "industry": industry_name,
            "count": ind_total,
            "avg_roi": round(row[2] or 0, 2),
            "avg_investment": round(row[3] or 0, 2),
            "high_performer_pct": round((hp_in_industry / ind_total * 100) if ind_total else 0, 1),
        })

    predictor = ROIPredictor.get()
    meta = predictor.get_model_meta()
    feature_importance = [
        {
            "feature": f,
            "label": FEATURE_LABELS.get(f, f),
            "importance": round(meta["importances"].get(f, 0) * 100, 2),
        }
        for f in FEATURE_COLS
    ]
    feature_importance.sort(key=lambda x: -x["importance"])

    return {
        "total_companies": total,
        "high_performer_pct": round((hp_count / total * 100) if total else 0, 1),
        "avg_roi": round(avg_roi, 1),
        "median_roi": round(median_roi, 1),
        "negative_roi_pct": round((negative_count / total * 100) if total else 0, 1),
        "model_r2": meta["r2"],
        "model_mae": meta["mae"],
        "tier_stats": tier_stats,
        "industry_stats": industry_stats,
        "feature_importance": feature_importance,
    }


def get_scatter_data(db: Session, x_axis: str, y_axis: str = "roi_pct") -> dict:
    valid_cols = {c.key for c in Company.__table__.columns}
    if x_axis not in valid_cols:
        x_axis = "ai_investment_m"

    rows = db.query(
        Company.company_id, Company.industry, Company.capability_tier,
        getattr(Company, x_axis), Company.roi_pct
    ).all()

    points = [
        {
            "company_id": r[0],
            "industry": r[1],
            "tier": r[2],
            "x": r[3],
            "y": r[4],
            "roi_pct": r[4],
        }
        for r in rows
    ]
    return {"x_axis": x_axis, "y_axis": "roi_pct", "points": points}
