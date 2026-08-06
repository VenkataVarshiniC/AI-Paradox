from app.ml.pipeline.data_generator import generate_dataset


def test_dataset_shape():
    df = generate_dataset(n=50, seed=42)
    # 50 companies × 3 years = 150 rows
    assert len(df) == 150


def test_dataset_columns():
    df = generate_dataset(n=20, seed=1)
    required = ["company_id", "year", "industry", "roi_pct", "capability_tier",
                "process_redesign_score", "exec_alignment_score", "capability_composite"]
    for col in required:
        assert col in df.columns, f"Missing column: {col}"


def test_roi_range():
    df = generate_dataset(n=100, seed=7)
    assert df["roi_pct"].min() >= -55
    assert df["roi_pct"].max() <= 225


def test_tier_distribution():
    df = generate_dataset(n=500, seed=42)
    df_2024 = df[df["year"] == 2024]
    tier_counts = df_2024["capability_tier"].value_counts()
    # High Performer should be ~6%
    hp_pct = tier_counts.get("High Performer", 0) / len(df_2024) * 100
    assert 3 <= hp_pct <= 15, f"HP% {hp_pct:.1f}% out of expected range"


def test_scores_bounded():
    df = generate_dataset(n=50, seed=99)
    score_cols = ["process_redesign_score", "exec_alignment_score", "data_quality_score"]
    for col in score_cols:
        assert df[col].min() >= 0, f"{col} below 0"
        assert df[col].max() <= 10, f"{col} above 10"


def test_year_drift():
    """Companies should generally improve year over year."""
    df = generate_dataset(n=200, seed=42)
    avg_by_year = df.groupby("year")["capability_composite"].mean()
    assert avg_by_year[2024] >= avg_by_year[2022], "Expected capability to improve 2022→2024"


def test_multiple_industries():
    df = generate_dataset(n=200, seed=5)
    assert df["industry"].nunique() >= 8
