#!/usr/bin/env python3
"""Rebuild the RR/HAP postwar debt buckets from the public HAP key-columns file.

Run from any working directory:
    python code/replicate_rr.py

Inputs are kept in ../data; reproducible tables and a chart are written to ../output.
"""
from pathlib import Path
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "rr_keycolumns.csv"
OUT = ROOT / "output"
ORDER = ["0-30%", "30-60%", "60-90%", ">90%"]
PUBLISHED_RR_MEANS = [4.1, 2.8, 2.8, -0.1]


def load_and_validate(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path)
    required = {
        "country", "year", "debt_gdp_pct", "source_bucket",
        "gdp_growth_pct",
    }
    missing = required.difference(df.columns)
    if missing:
        raise ValueError(f"Missing required columns: {sorted(missing)}")

    df["year"] = pd.to_numeric(df["year"], errors="raise").astype(int)
    for col in ["debt_gdp_pct", "gdp_growth_pct"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    duplicates = int(df.duplicated(["country", "year"]).sum())
    if duplicates:
        raise ValueError(f"Found {duplicates} duplicate country-year rows")

    # Right-closed intervals mean 30 belongs to 0-30, 60 to 30-60,
    # 90 to 60-90, and only values strictly above 90 enter the top bucket.
    df["debt_bucket"] = pd.cut(
        df["debt_gdp_pct"],
        bins=[-np.inf, 30, 60, 90, np.inf],
        labels=ORDER,
        right=True,
        include_lowest=True,
    )
    source_map = {
        "0-30%": "0-30%",
        "30-60%": "30-60%",
        "60-90%": "60-90%",
        "Above 90%": ">90%",
    }
    df["source_bucket_normalized"] = df["source_bucket"].map(source_map)
    derived = df["debt_bucket"].astype("object")
    supplied = df["source_bucket_normalized"].astype("object")
    mismatch = (derived.fillna("MISSING") != supplied.fillna("MISSING"))
    if mismatch.any():
        examples = df.loc[
            mismatch,
            ["country", "year", "debt_gdp_pct", "source_bucket", "debt_bucket"],
        ].head(10)
        raise ValueError(
            "The workbook's bucket labels do not agree with thresholds.\n"
            + examples.to_string(index=False)
        )

    return df


def make_summaries(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    has_debt = df[df["debt_bucket"].notna()].copy()
    complete = has_debt[has_debt["gdp_growth_pct"].notna()].copy()

    pooled = complete.groupby("debt_bucket", observed=False).agg(
        complete_country_years=("gdp_growth_pct", "size"),
        countries=("country", "nunique"),
        mean_growth_pct=("gdp_growth_pct", "mean"),
        median_growth_pct=("gdp_growth_pct", "median"),
        sd_growth_pct=("gdp_growth_pct", "std"),
    ).reindex(ORDER)

    debt_counts = (
        has_debt.groupby("debt_bucket", observed=False)
        .size()
        .reindex(ORDER)
        .rename("debt_classified_rows")
    )
    pooled = debt_counts.to_frame().join(pooled).reset_index()
    pooled = pooled.rename(columns={"debt_bucket": "bucket"})

    country_means = (
        complete.groupby(["debt_bucket", "country"], observed=True)
        .agg(
            country_bucket_years=("gdp_growth_pct", "size"),
            country_mean_growth_pct=("gdp_growth_pct", "mean"),
        )
        .reset_index()
    )
    equal_country = (
        country_means.groupby("debt_bucket", observed=False)
        .agg(
            countries_in_equal_country_mean=("country", "nunique"),
            equal_country_mean_growth_pct=("country_mean_growth_pct", "mean"),
        )
        .reindex(ORDER)
        .reset_index()
        .rename(columns={"debt_bucket": "bucket"})
    )
    pooled = pooled.merge(equal_country, on="bucket", how="left")
    return pooled, country_means


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    df = load_and_validate(DATA)
    summary, country_means = make_summaries(df)

    checks = pd.DataFrame([{
        "rows": len(df),
        "countries": df["country"].nunique(),
        "first_year": int(df["year"].min()),
        "last_year": int(df["year"].max()),
        "missing_debt_ratio": int(df["debt_gdp_pct"].isna().sum()),
        "missing_growth": int(df["gdp_growth_pct"].isna().sum()),
        "complete_debt_growth_rows": int(
            df[["debt_gdp_pct", "gdp_growth_pct"]].notna().all(axis=1).sum()
        ),
        "duplicate_country_years": int(df.duplicated(["country", "year"]).sum()),
        "source_bucket_mismatches": 0,
    }])

    df.to_csv(OUT / "rr_cleaned_country_year.csv", index=False, na_rep="")
    summary.to_csv(OUT / "rr_bucket_summary.csv", index=False)
    country_means.to_csv(OUT / "rr_country_bucket_means.csv", index=False)
    checks.to_csv(OUT / "rr_data_checks.csv", index=False)

    # Leave-one-country-out check: useful for spotting high leverage in a small
    # country panel. This is descriptive sensitivity, not a significance test.
    complete = df.dropna(subset=["debt_bucket", "gdp_growth_pct"]).copy()
    loo_rows = []
    for bucket in ORDER:
        bucket_data = complete[complete["debt_bucket"].astype(str) == bucket]
        baseline_mean = bucket_data["gdp_growth_pct"].mean()
        for omitted in sorted(bucket_data["country"].unique()):
            remaining = bucket_data[bucket_data["country"] != omitted]
            loo_rows.append({
                "bucket": bucket,
                "country_omitted": omitted,
                "baseline_mean_pct": baseline_mean,
                "leave_one_out_mean_pct": remaining["gdp_growth_pct"].mean(),
                "remaining_country_years": len(remaining),
            })
    pd.DataFrame(loo_rows).to_csv(
        OUT / "rr_leave_one_country_out.csv", index=False
    )

    report = {
        "input": str(DATA.relative_to(ROOT)),
        "rows": int(len(df)),
        "countries": int(df["country"].nunique()),
        "years": [int(df["year"].min()), int(df["year"].max())],
        "missing_debt_ratio": int(df["debt_gdp_pct"].isna().sum()),
        "missing_growth": int(df["gdp_growth_pct"].isna().sum()),
        "complete_debt_growth_rows": int(
            df[["debt_gdp_pct", "gdp_growth_pct"]].notna().all(axis=1).sum()
        ),
        "bucket_summary": summary.round(4).to_dict(orient="records"),
        "note": (
            "The pooled mean weights every available country-year equally. "
            "The equal-country mean first averages within country and bucket, "
            "then gives each country one equal vote. Neither is a causal effect."
        ),
    }
    (OUT / "rr_run_summary.json").write_text(
        json.dumps(report, indent=2), encoding="utf-8"
    )

    # Published headline mean versus our transparent pooled country-year result.
    plot_data = summary.set_index("bucket").reindex(ORDER)
    x = np.arange(len(ORDER))
    width = 0.36
    fig, ax = plt.subplots(figsize=(9.2, 5.2))
    ax.bar(
        x - width / 2,
        PUBLISHED_RR_MEANS,
        width,
        label="RR published mean (2010)",
        color="#a8b3c3",
    )
    ax.bar(
        x + width / 2,
        plot_data["mean_growth_pct"],
        width,
        label="HAP public rows; pooled country-year mean",
        color="#196b75",
    )
    ax.axhline(0, color="#28333c", linewidth=0.8)
    ax.set_xticks(x, ["0–30%", "30–60%", "60–90%", ">90%"])
    ax.set_ylabel("Average annual real GDP growth (%)")
    ax.set_title("The 90% bucket: published result vs. transparent re-tabulation")
    ax.grid(axis="y", alpha=0.2)
    ax.legend(frameon=False, loc="best")
    fig.tight_layout()
    fig.savefig(OUT / "rr_published_vs_recomputed.png", dpi=180)
    plt.close(fig)

    print("RR/HAP country-year tabulation complete")
    print(f"Data: {len(df):,} rows; {df['country'].nunique()} countries; "
          f"{df['year'].min()}–{df['year'].max()}")
    print(f"Complete debt-growth rows: "
          f"{df[['debt_gdp_pct', 'gdp_growth_pct']].notna().all(axis=1).sum():,}")
    print(summary.to_string(index=False, float_format=lambda value: f"{value:.3f}"))
    print(f"Outputs: {OUT.relative_to(ROOT)}/")


if __name__ == "__main__":
    main()
