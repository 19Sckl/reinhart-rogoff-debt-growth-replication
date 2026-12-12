#!/usr/bin/env python3
"""Wider, newer descriptive extension using World Bank WDI indicators.

Default: analyze the bundled snapshot offline.
Refresh from the World Bank API:
    python code/modern_wdi_extension.py --refresh --start 1970 --end 2024

Outputs go to ../output. WDI debt is NOT identical to the historical RR series.
"""
from pathlib import Path
import argparse
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import requests

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
OUT = ROOT / "output"
API = "https://api.worldbank.org/v2"
INDICATORS = {
    "GC.DOD.TOTL.GD.ZS": "debt_gdp_pct",
    "NY.GDP.MKTP.KD.ZG": "gdp_growth_pct",
}
BUCKETS = ["0-30%", "30-60%", "60-90%", ">90%"]


def get_json(url: str, params: dict) -> list:
    response = requests.get(url, params=params, timeout=90)
    response.raise_for_status()
    payload = response.json()
    if not isinstance(payload, list) or len(payload) < 2:
        raise RuntimeError(f"Unexpected World Bank API response from {response.url}")
    return payload


def fetch_all_pages(url: str, params: dict) -> tuple[dict, list]:
    first = get_json(url, {**params, "page": 1})
    metadata = first[0]
    rows = list(first[1] or [])
    pages = int(metadata.get("pages", 1))
    for page in range(2, pages + 1):
        next_page = get_json(url, {**params, "page": page})
        rows.extend(next_page[1] or [])
    return metadata, rows


def fetch_wdi(start_year: int, end_year: int) -> tuple[pd.DataFrame, dict]:
    """Fetch two WDI indicators and retain individual economies, not aggregates."""
    country_meta, country_rows = fetch_all_pages(
        f"{API}/country",
        {"format": "json", "per_page": 400},
    )
    geography = pd.DataFrame([
        {
            "iso3": row.get("id"),
            "region_id": row.get("region", {}).get("id"),
            "region": row.get("region", {}).get("value"),
        }
        for row in country_rows
    ])
    geography = geography.dropna(subset=["iso3"])
    geography = geography[geography["region_id"].ne("NA")]

    frames = []
    update_dates = []
    for indicator, column in INDICATORS.items():
        meta, rows = fetch_all_pages(
            f"{API}/country/all/indicator/{indicator}",
            {
                "format": "json",
                "date": f"{start_year}:{end_year}",
                "per_page": 20000,
            },
        )
        update_dates.append(meta.get("lastupdated", "unknown"))
        frames.append(pd.DataFrame([
            {
                "iso3": row.get("countryiso3code"),
                "country": row.get("country", {}).get("value"),
                "year": int(row["date"]),
                column: row.get("value"),
            }
            for row in rows
            if row.get("countryiso3code") and row.get("date")
        ]))

    merged = frames[0].merge(
        frames[1], on=["iso3", "country", "year"], how="outer", validate="one_to_one"
    )
    merged = merged.merge(geography, on="iso3", how="inner", validate="many_to_one")
    merged = merged.sort_values(["iso3", "year"]).reset_index(drop=True)
    info = {
        "source": "World Bank, World Development Indicators (WDI)",
        "retrieved_on": pd.Timestamp.now(tz="Asia/Kolkata").strftime("%Y-%m-%d"),
        "api_lastupdated": sorted(set(update_dates)),
        "start_year": start_year,
        "end_year": end_year,
        "indicators": INDICATORS,
        "debt_indicator_url": (
            "https://api.worldbank.org/v2/country/all/indicator/"
            "GC.DOD.TOTL.GD.ZS"
        ),
        "growth_indicator_url": (
            "https://api.worldbank.org/v2/country/all/indicator/"
            "NY.GDP.MKTP.KD.ZG"
        ),
        "country_aggregate_rule": "Keep economies with World Bank region_id other than NA.",
        "caution": (
            "WDI central-government debt is not identical to the historical RR series; "
            "coverage and definitions vary by country and year."
        ),
    }
    return merged, info


def load_snapshot(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path)
    required = {"iso3", "country", "year", "debt_gdp_pct", "gdp_growth_pct"}
    missing = required.difference(df.columns)
    if missing:
        raise ValueError(f"Snapshot lacks columns: {sorted(missing)}")
    df["year"] = pd.to_numeric(df["year"], errors="raise").astype(int)
    for col in ["debt_gdp_pct", "gdp_growth_pct"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    return df


def summarize(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    complete = df.dropna(subset=["debt_gdp_pct", "gdp_growth_pct"]).copy()
    complete["debt_bucket"] = pd.cut(
        complete["debt_gdp_pct"],
        [-np.inf, 30, 60, 90, np.inf],
        labels=BUCKETS,
        right=True,
        include_lowest=True,
    )
    pooled = complete.groupby("debt_bucket", observed=False).agg(
        country_years=("gdp_growth_pct", "size"),
        countries=("iso3", "nunique"),
        mean_growth_pct=("gdp_growth_pct", "mean"),
        median_growth_pct=("gdp_growth_pct", "median"),
        sd_growth_pct=("gdp_growth_pct", "std"),
    ).reindex(BUCKETS)
    country_means = (
        complete.groupby(["debt_bucket", "iso3"], observed=True)
        .agg(country_mean_growth_pct=("gdp_growth_pct", "mean"))
        .reset_index()
    )
    equal_country = (
        country_means.groupby("debt_bucket", observed=False)
        .agg(equal_country_mean_growth_pct=("country_mean_growth_pct", "mean"))
        .reindex(BUCKETS)
    )
    pooled = pooled.join(equal_country).reset_index().rename(
        columns={"debt_bucket": "bucket"}
    )

    coverage = df.groupby("year").apply(
        lambda rows: pd.Series({
            "economies_in_snapshot": rows["iso3"].nunique(),
            "nonmissing_debt": int(rows["debt_gdp_pct"].notna().sum()),
            "nonmissing_growth": int(rows["gdp_growth_pct"].notna().sum()),
            "complete_debt_growth": int(
                rows[["debt_gdp_pct", "gdp_growth_pct"]].notna().all(axis=1).sum()
            ),
        }),
        include_groups=False,
    ).reset_index()
    return pooled, coverage


def fit_panel_models(df: pd.DataFrame) -> pd.DataFrame:
    """Run descriptive two-way fixed-effects specifications with country clusters."""
    try:
        import statsmodels.formula.api as smf
    except ImportError as exc:
        raise RuntimeError(
            "Install statsmodels with: python -m pip install statsmodels"
        ) from exc

    panel = df.dropna(subset=["debt_gdp_pct", "gdp_growth_pct"]).copy()
    panel = panel.sort_values(["iso3", "year"])
    panel["debt_10pp"] = panel["debt_gdp_pct"] / 10.0
    panel["debt_above90"] = (panel["debt_gdp_pct"] > 90).astype(int)

    panel["previous_year"] = panel.groupby("iso3")["year"].shift(1)
    panel["lag_debt_gdp_pct"] = panel.groupby("iso3")["debt_gdp_pct"].shift(1)
    panel["lag_above90"] = panel.groupby("iso3")["debt_above90"].shift(1)
    # Only use a genuine t-1 value. Do not call a multi-year gap a one-year lag.
    consecutive = panel["year"].sub(panel["previous_year"]).eq(1)
    panel.loc[~consecutive, ["lag_debt_gdp_pct", "lag_above90"]] = np.nan
    panel["lag_debt_10pp"] = panel["lag_debt_gdp_pct"] / 10.0

    specifications = [
        (
            "current debt; country and year FE",
            "gdp_growth_pct ~ debt_10pp + C(iso3) + C(year)",
            panel,
            ["debt_10pp"],
        ),
        (
            "one-year lag + >90% indicator; country and year FE",
            "gdp_growth_pct ~ lag_debt_10pp + lag_above90 + C(iso3) + C(year)",
            panel.dropna(subset=["lag_debt_10pp", "lag_above90"]),
            ["lag_debt_10pp", "lag_above90"],
        ),
    ]
    rows = []
    for label, formula, sample, terms in specifications:
        if sample["iso3"].nunique() < 3 or len(sample) < 30:
            continue
        result = smf.ols(formula, data=sample).fit(
            cov_type="cluster",
            cov_kwds={"groups": sample["iso3"]},
        )
        for term in terms:
            ci_low, ci_high = result.conf_int().loc[term].tolist()
            rows.append({
                "specification": label,
                "term": term,
                "coefficient": result.params[term],
                "clustered_se_country": result.bse[term],
                "p_value": result.pvalues[term],
                "ci95_low": ci_low,
                "ci95_high": ci_high,
                "country_years": int(result.nobs),
                "countries": int(sample["iso3"].nunique()),
                "country_fixed_effects": True,
                "year_fixed_effects": True,
                "interpretation_warning": "Association only; not a causal estimate.",
            })
    return pd.DataFrame(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--refresh", action="store_true", help="Download fresh WDI data")
    parser.add_argument("--start", type=int, default=1970)
    parser.add_argument("--end", type=int, default=2024)
    parser.add_argument("--input", type=Path, default=None, help="Use another local CSV")
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    if args.input is not None:
        df = load_snapshot(args.input)
        info = {
            "source": "User-supplied local snapshot",
            "input": str(args.input),
            "retrieved_on": "not recorded by this script",
        }
    elif args.refresh:
        df, info = fetch_wdi(args.start, args.end)
        snapshot = DATA_DIR / f"wdi_snapshot_{args.start}_{args.end}.csv"
        df.to_csv(snapshot, index=False, float_format="%.12g", na_rep="")
        info["snapshot_file"] = str(snapshot.relative_to(ROOT))
        info_path = DATA_DIR / f"wdi_snapshot_{args.start}_{args.end}_metadata.json"
        info_path.write_text(json.dumps(info, indent=2), encoding="utf-8")
    else:
        snapshot = DATA_DIR / "wdi_snapshot_1970_2024.csv"
        if not snapshot.exists():
            df, info = fetch_wdi(args.start, args.end)
            snapshot = DATA_DIR / f"wdi_snapshot_{args.start}_{args.end}.csv"
            df.to_csv(snapshot, index=False, float_format="%.12g", na_rep="")
            info["snapshot_file"] = str(snapshot.relative_to(ROOT))
            info_path = DATA_DIR / f"wdi_snapshot_{args.start}_{args.end}_metadata.json"
            info_path.write_text(json.dumps(info, indent=2), encoding="utf-8")
        else:
            df = load_snapshot(snapshot)
            info_path = DATA_DIR / "wdi_snapshot_1970_2024_metadata.json"
            info = json.loads(info_path.read_text(encoding="utf-8")) if info_path.exists() else {
                "source": "World Bank WDI", "snapshot_file": str(snapshot.relative_to(ROOT))
            }

    summary, coverage = summarize(df)
    complete = df.dropna(subset=["debt_gdp_pct", "gdp_growth_pct"])
    summary.to_csv(OUT / "wdi_bucket_summary.csv", index=False)
    coverage.to_csv(OUT / "wdi_coverage_by_year.csv", index=False)
    df.to_csv(OUT / "wdi_panel_input_used.csv", index=False, float_format="%.12g", na_rep="")

    fig, ax = plt.subplots(figsize=(9.2, 5.2))
    bars = ax.bar(
        summary["bucket"].astype(str),
        summary["mean_growth_pct"],
        color=["#b9c5cf", "#8799a6", "#397984", "#c67b42"],
    )
    ax.axhline(0, color="#28333c", linewidth=0.8)
    ax.set_ylabel("Average annual GDP growth (%)")
    ax.set_xlabel("Central-government debt / GDP bucket")
    ax.set_title(
        "World Bank WDI snapshot: descriptive averages, "
        f"{int(df['year'].min())}–{int(df['year'].max())}"
    )
    ax.grid(axis="y", alpha=0.2)
    for bar, row in zip(bars, summary.itertuples()):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + (0.08 if bar.get_height() >= 0 else -0.28),
            f"n={row.country_years}",
            ha="center",
            va="bottom" if bar.get_height() >= 0 else "top",
            fontsize=8,
        )
    fig.tight_layout()
    fig.savefig(OUT / "wdi_debt_bucket_means.png", dpi=180)
    plt.close(fig)

    models = fit_panel_models(df)
    models.to_csv(OUT / "wdi_twfe_associations.csv", index=False)
    summary_meta = {
        **info,
        "rows_in_snapshot": int(len(df)),
        "economies_in_snapshot": int(df["iso3"].nunique()),
        "complete_debt_growth_country_years": int(len(complete)),
        "countries_with_complete_observations": int(complete["iso3"].nunique()),
        "missing_debt": int(df["debt_gdp_pct"].isna().sum()),
        "missing_growth": int(df["gdp_growth_pct"].isna().sum()),
        "bucket_results": summary.round(4).to_dict(orient="records"),
        "model_note": (
            "Two-way fixed-effects specifications with country-clustered standard errors "
            "are descriptive associations, not causal estimates."
        ),
    }
    (OUT / "wdi_run_summary.json").write_text(
        json.dumps(summary_meta, indent=2), encoding="utf-8"
    )

    print("World Bank WDI extension complete")
    print(f"Snapshot: {len(df):,} country-year rows; "
          f"{df['iso3'].nunique()} economies")
    print(f"Complete debt-growth observations: {len(complete):,} across "
          f"{complete['iso3'].nunique()} economies")
    print(summary.to_string(index=False, float_format=lambda value: f"{value:.3f}"))
    print("\nFixed-effects estimates are associations, not causal effects.")
    if not models.empty:
        print(models[["specification", "term", "coefficient", "clustered_se_country",
                      "p_value", "country_years", "countries"]].to_string(
                          index=False, float_format=lambda value: f"{value:.4g}"
                      ))
    print(f"Outputs: {OUT.relative_to(ROOT)}/")


if __name__ == "__main__":
    main()
