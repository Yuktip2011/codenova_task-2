"""
Data Quality Audit & Cleaning Pipeline
======================================
Audits the raw public Customer Personality Analysis dataset
(data/raw/marketing_campaign.csv), cleans it without modifying the raw file,
exports statistical profiles and before/after comparison metrics, and generates
Markdown and PDF Data Quality Audit Reports.
"""

from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
import missingno as msno
from scipy import stats
from fpdf import FPDF


BASE_DIR = Path(__file__).resolve().parent.parent
RAW_PATH = BASE_DIR / "data" / "raw" / "marketing_campaign.csv"
CLEANED_PATH = BASE_DIR / "data" / "cleaned" / "cleaned_marketing_campaign.csv"
REPORTS_DIR = BASE_DIR / "reports"


def detect_iqr_outliers(df: pd.DataFrame, cols: list[str]) -> dict[str, dict]:
    """Return IQR bounds and outlier counts for each specified numerical column."""
    results = {}
    for col in cols:
        series = df[col].dropna()
        q1 = series.quantile(0.25)
        q3 = series.quantile(0.75)
        iqr = q3 - q1
        lower = q1 - 1.5 * iqr
        upper = q3 + 1.5 * iqr
        mask = (df[col] < lower) | (df[col] > upper)
        results[col] = {
            "q1": float(q1),
            "q3": float(q3),
            "iqr": float(iqr),
            "lower": float(lower),
            "upper": float(upper),
            "count": int(mask.sum()),
        }
    return results


def build_profile(df: pd.DataFrame) -> pd.DataFrame:
    """Create a statistical profile combining describe() with missing-value stats."""
    profile = df.describe(include="all").transpose()
    profile["missing_count"] = df.isnull().sum()
    profile["missing_pct"] = (df.isnull().mean() * 100).round(2)
    profile["dtype"] = df.dtypes.astype(str)
    profile.index.name = "column"
    return profile


def save_visualizations(raw_df: pd.DataFrame, clean_df: pd.DataFrame) -> None:
    """Save missing-value and outlier diagnostic charts into reports/."""
    # 1. Missingness matrix before cleaning
    fig = msno.matrix(raw_df, figsize=(12, 5), sparkline=False)
    fig.figure.suptitle("Missing Values Matrix (Before Cleaning)", fontsize=14, y=1.02)
    fig.figure.savefig(REPORTS_DIR / "missing_values_before.png", bbox_inches="tight", dpi=150)
    plt.close(fig.figure)

    # 2. Income & Year_Birth boxplots before vs after
    fig, axes = plt.subplots(2, 2, figsize=(12, 8))
    sns.boxplot(x=raw_df["Income"], ax=axes[0, 0], color="#e74c3c")
    axes[0, 0].set_title("Income (Before Cleaning)")
    sns.boxplot(x=clean_df["income"], ax=axes[0, 1], color="#2ecc71")
    axes[0, 1].set_title("Income (After Cleaning)")

    sns.boxplot(x=raw_df["Year_Birth"], ax=axes[1, 0], color="#e74c3c")
    axes[1, 0].set_title("Year_Birth (Before Cleaning)")
    sns.boxplot(x=clean_df["year_birth"], ax=axes[1, 1], color="#2ecc71")
    axes[1, 1].set_title("Year_Birth (After Cleaning)")

    plt.tight_layout()
    fig.savefig(REPORTS_DIR / "outliers_before_after.png", bbox_inches="tight", dpi=150)
    plt.close(fig)


def generate_markdown_report(metrics: dict, iqr_before: dict, iqr_after: dict) -> str:
    """Format the Data Quality Audit Report in Markdown."""
    comp_rows = "\n".join(
        f"| {row['Metric']} | {row['Before Cleaning']} | {row['After Cleaning']} |"
        for row in metrics["comparison_rows"]
    )
    return f"""# Data Quality Audit Report

## 1. Introduction
This report documents a complete data quality audit, cleaning workflow, and before-and-after evaluation performed on a public customer dataset. The objective is to identify and resolve missing values, duplicate records, formatting inconsistencies, invalid entries, and erroneous outliers while preserving the original raw dataset untouched.

## 2. Dataset Information
- **Dataset Name:** Customer Personality Analysis (`marketing_campaign.csv`)
- **Source:** Public Customer Personality Analysis dataset (originally published by iFood / Kaggle, retrieved from public repository)
- **Raw File:** `data/raw/marketing_campaign.csv` (semicolon-delimited `;`, UTF-8 with BOM)
- **Cleaned File:** `data/cleaned/cleaned_marketing_campaign.csv` (standard comma-delimited `,`, UTF-8)
- **Raw Dimensions:** {metrics['raw_rows']} rows × {metrics['raw_cols']} columns
- **Cleaned Dimensions:** {metrics['clean_rows']} rows × {metrics['clean_cols']} columns

## 3. Data Quality Issues Identified

### 3.1 Missing Values
- **`Income`:** {metrics['raw_missing_income']} missing values ({metrics['raw_missing_income_pct']}% of raw records). All other 28 columns had 0 missing values.

### 3.2 Duplicate Records
- **Exact full-row duplicates:** {metrics['raw_exact_dups']}
- **Duplicate customer profiles (identical across all 28 attributes excluding `ID`):** {metrics['raw_profile_dups']}

### 3.3 Incorrect Formatting
- File used semicolon (`;`) delimiters instead of standard comma (`,`) separators.
- Column names used mixed casing (`Year_Birth`, `Dt_Customer`, `MntWines`) rather than standardized `snake_case`.
- `Dt_Customer` was stored as raw text (`object`) rather than a validated date type.

### 3.4 Invalid Entries
- **`Year_Birth`:** {metrics['invalid_birth_years']} records contained implausible birth years before 1925 (`1893`, `1899`, `1900`), representing customers over 110 years old during a 2012–2014 campaign.
- **`Marital_Status`:** {metrics['invalid_marital']} records contained non-standard or invalid labels: `'Alone'` (3), `'Absurd'` (2), and `'YOLO'` (2).
- **`Income`:** {metrics['invalid_income_extreme']} record contained an extreme erroneous value of `666,666.0` (over 12× the median income and 4× the next highest income of `162,397.0`), with Z-score {metrics['income_max_zscore']:.2f}.

### 3.5 Outliers (IQR Method)
Using the Interquartile Range rule (`Lower = Q1 - 1.5 × IQR`, `Upper = Q3 + 1.5 × IQR`):
- **`Income`:** {iqr_before['Income']['count']} IQR outliers detected before cleaning (upper bound `{iqr_before['Income']['upper']:.2f}`); {iqr_after['income']['count']} legitimate high-income outliers retained after removing the `666,666.0` error.
- **`Year_Birth`:** {iqr_before['Year_Birth']['count']} IQR outliers detected before cleaning (`< 1925`); {iqr_after['year_birth']['count']} after cleaning.
- **Spending & Purchase Columns (`MntWines`, `MntMeatProducts`, etc.):** IQR flags high-spending customers; these represent genuine high-value customer segments and were retained.

## 4. Cleaning Methodology
1. **Standardize Column Names:** Converted all 29 column names to lowercase `snake_case`.
2. **Clean Text Formatting:** Stripped leading/trailing whitespace across all string columns and parsed `dt_customer` to standardized `YYYY-MM-DD` dates.
3. **Remove Duplicate Records:** Removed {metrics['raw_exact_dups']} exact duplicates and {metrics['raw_profile_dups']} duplicate customer profiles (keeping the first occurrence).
4. **Handle Missing Values:** Imputed the {metrics['raw_missing_income']} missing `income` values using the **median** (`{metrics['income_median']:.2f}`), chosen over the mean because median is robust against skewed high-income values.
5. **Handle Invalid Values & Outliers:**
   - Removed {metrics['invalid_birth_years']} records with `year_birth < 1925`.
   - Removed {metrics['invalid_income_extreme']} record with erroneous `income == 666,666.0`.
   - Standardized `marital_status`: mapped `'Alone'` → `'Single'` and `'Absurd'` / `'YOLO'` → `'Other'`.
   - Retained legitimate high-spending outliers in purchase/spend columns to preserve real customer behavior.

## 5. Before-and-After Comparison

| Metric | Before Cleaning | After Cleaning |
| :--- | ---: | ---: |
{comp_rows}

## 6. Results
- **Completeness:** Missing values reduced from {metrics['raw_missing_total']} to 0 (100% complete).
- **Uniqueness:** Duplicate customer profiles reduced from {metrics['raw_profile_dups']} to 0.
- **Validity:** Invalid birth years, erroneous `666,666.0` income, and non-standard marital status labels reduced from {metrics['raw_invalid_total']} to 0.
- **Consistency:** Standardized comma-separated CSV schema, `snake_case` headers, and ISO `YYYY-MM-DD` dates.
- **Final Dataset:** {metrics['clean_rows']} rows × {metrics['clean_cols']} columns saved to `data/cleaned/cleaned_marketing_campaign.csv`.

## 7. Conclusion
The automated cleaning pipeline in `src/clean_data.py` significantly improved the reliability, consistency, and analytical readiness of the Customer Personality Analysis dataset. By separating erroneous entries from legitimate high-value customer outliers and documenting every transformation, the dataset is now reproducible and ready for downstream segmentation or predictive modeling while keeping `data/raw/marketing_campaign.csv` completely intact.
"""


def generate_pdf_report(md_text: str, pdf_path: Path) -> None:
    """Render a clean PDF version of the Data Quality Audit Report using fpdf2."""
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()
    pdf.set_margins(15, 15, 15)

    for raw_line in md_text.splitlines():
        line = (
            raw_line.replace("×", "x")
            .replace("–", "-")
            .replace("→", "->")
            .replace("`", "")
            .replace("**", "")
        )
        pdf.set_x(pdf.l_margin)
        w = pdf.epw
        if line.startswith("# "):
            pdf.set_font("Helvetica", "B", 16)
            pdf.multi_cell(w, 9, line[2:].strip())
            pdf.ln(2)
        elif line.startswith("## "):
            pdf.ln(3)
            pdf.set_font("Helvetica", "B", 13)
            pdf.multi_cell(w, 8, line[3:].strip())
            pdf.ln(1)
        elif line.startswith("### "):
            pdf.ln(2)
            pdf.set_font("Helvetica", "B", 11)
            pdf.multi_cell(w, 7, line[4:].strip())
        elif line.startswith("|") and not line.startswith("| :---"):
            pdf.set_font("Courier", "", 9)
            pdf.multi_cell(w, 5.5, line.strip())
        elif line.startswith("| :---"):
            continue
        elif line.strip() == "":
            pdf.ln(2)
        else:
            pdf.set_font("Helvetica", "", 10)
            pdf.multi_cell(w, 5.5, line.strip())

    pdf.output(str(pdf_path))


def main() -> None:
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    CLEANED_PATH.parent.mkdir(parents=True, exist_ok=True)

    # 1. Load original dataset (never modify RAW_PATH)
    df_raw = pd.read_csv(RAW_PATH, sep=";")
    print("Original Dataset (first 5 rows):")
    print(df_raw.head())
    print("\nDataset Information:")
    print(df_raw.info())
    print("\nDataset Shape:", df_raw.shape)

    # 2. Identify missing values
    missing_counts = df_raw.isnull().sum()
    missing_pct = (df_raw.isnull().mean() * 100).round(2)
    print("\nMissing Values (non-zero):")
    print(missing_counts[missing_counts > 0])
    print("\nMissing Value Percentage (non-zero):")
    print(missing_pct[missing_pct > 0])

    # 3. Identify duplicate records
    exact_dups = int(df_raw.duplicated().sum())
    profile_dups = int(df_raw.drop(columns=["ID"]).duplicated().sum())
    print(f"\nExact Duplicate Records: {exact_dups}")
    print(f"Duplicate Customer Profiles (excluding ID): {profile_dups}")

    # 4. Identify invalid entries & formatting
    invalid_birth_years = int((df_raw["Year_Birth"] < 1925).sum())
    invalid_marital_labels = {"Alone", "Absurd", "YOLO"}
    invalid_marital = int(df_raw["Marital_Status"].isin(invalid_marital_labels).sum())
    invalid_income_extreme = int((df_raw["Income"] == 666666).sum())
    income_zscores = np.abs(stats.zscore(df_raw["Income"].dropna()))
    income_max_zscore = float(income_zscores.max())

    # 5. Detect outliers using IQR before cleaning
    raw_num_cols = df_raw.select_dtypes(include=np.number).columns.tolist()
    iqr_before = detect_iqr_outliers(df_raw, raw_num_cols)
    print("\nIQR Outliers (Before Cleaning):")
    for col in ["Year_Birth", "Income", "MntWines", "MntMeatProducts"]:
        print(f"  {col}: {iqr_before[col]['count']}")

    # Save before_profile.csv
    before_profile = build_profile(df_raw)
    before_profile.to_csv(REPORTS_DIR / "before_profile.csv")

    # 6. Clean the dataset
    df = df_raw.copy()

    # Standardize column names
    df.columns = (
        df.columns.str.strip().str.lower().str.replace(" ", "_", regex=False)
    )

    # Clean text formatting
    for col in df.select_dtypes(include=["object", "string"]).columns:
        df[col] = df[col].astype(str).str.strip()

    # Parse date column
    df["dt_customer"] = pd.to_datetime(df["dt_customer"], format="%Y-%m-%d").dt.strftime("%Y-%m-%d")

    # Handle invalid values & standardize categories before profile deduplication
    df = df[df["year_birth"] >= 1925]
    df = df[df["income"] != 666666]
    df["marital_status"] = df["marital_status"].replace(
        {"Alone": "Single", "Absurd": "Other", "YOLO": "Other"}
    )

    # Remove duplicate records (exact + duplicate customer profiles excluding id)
    df = df.drop_duplicates()
    profile_cols = [c for c in df.columns if c != "id"]
    df = df.drop_duplicates(subset=profile_cols, keep="first")

    # Handle missing values (median imputation for numerical columns)
    income_median = float(df["income"].median())
    for col in df.select_dtypes(include=np.number).columns:
        if df[col].isnull().any():
            df[col] = df[col].fillna(df[col].median())

    for col in df.select_dtypes(include=["object", "string"]).columns:
        if df[col].isnull().any():
            df[col] = df[col].fillna(df[col].mode()[0])

    # 7. Save cleaned dataset
    df.to_csv(CLEANED_PATH, index=False)
    print(f"\nCleaned Dataset Saved Successfully to {CLEANED_PATH}!")
    print("Cleaned Shape:", df.shape)

    # 8. After-cleaning profiling & comparison
    clean_num_cols = df.select_dtypes(include=np.number).columns.tolist()
    iqr_after = detect_iqr_outliers(df, clean_num_cols)

    after_profile = build_profile(df)
    after_profile.to_csv(REPORTS_DIR / "after_profile.csv")

    raw_invalid_total = invalid_birth_years + invalid_marital + invalid_income_extreme
    clean_invalid_total = int(
        (df["year_birth"] < 1925).sum()
        + df["marital_status"].isin(invalid_marital_labels).sum()
        + (df["income"] == 666666).sum()
    )

    comparison_rows = [
        {"Metric": "Total Rows", "Before Cleaning": len(df_raw), "After Cleaning": len(df)},
        {"Metric": "Columns", "Before Cleaning": df_raw.shape[1], "After Cleaning": df.shape[1]},
        {"Metric": "Missing Values", "Before Cleaning": int(df_raw.isnull().sum().sum()), "After Cleaning": int(df.isnull().sum().sum())},
        {"Metric": "Exact Duplicate Rows", "Before Cleaning": exact_dups, "After Cleaning": int(df.duplicated().sum())},
        {"Metric": "Duplicate Customer Profiles", "Before Cleaning": profile_dups, "After Cleaning": int(df.drop(columns=["id"]).duplicated().sum())},
        {"Metric": "Invalid Values", "Before Cleaning": raw_invalid_total, "After Cleaning": clean_invalid_total},
        {"Metric": "Income IQR Outliers", "Before Cleaning": iqr_before["Income"]["count"], "After Cleaning": iqr_after["income"]["count"]},
        {"Metric": "Year_Birth IQR Outliers", "Before Cleaning": iqr_before["Year_Birth"]["count"], "After Cleaning": iqr_after["year_birth"]["count"]},
    ]
    comparison_df = pd.DataFrame(comparison_rows)
    comparison_df.to_csv(REPORTS_DIR / "comparison.csv", index=False)
    print("\nBefore-and-After Comparison:")
    print(comparison_df.to_string(index=False))

    # 9. Save diagnostic charts & reports
    save_visualizations(df_raw, df)

    metrics = {
        "raw_rows": len(df_raw),
        "raw_cols": df_raw.shape[1],
        "clean_rows": len(df),
        "clean_cols": df.shape[1],
        "raw_missing_total": int(df_raw.isnull().sum().sum()),
        "raw_missing_income": int(df_raw["Income"].isnull().sum()),
        "raw_missing_income_pct": float(missing_pct["Income"]),
        "raw_exact_dups": exact_dups,
        "raw_profile_dups": profile_dups,
        "invalid_birth_years": invalid_birth_years,
        "invalid_marital": invalid_marital,
        "invalid_income_extreme": invalid_income_extreme,
        "raw_invalid_total": raw_invalid_total,
        "income_max_zscore": income_max_zscore,
        "income_median": income_median,
        "comparison_rows": comparison_rows,
    }

    md_report = generate_markdown_report(metrics, iqr_before, iqr_after)
    md_path = REPORTS_DIR / "Data_Quality_Audit_Report.md"
    md_path.write_text(md_report, encoding="utf-8")

    pdf_path = REPORTS_DIR / "Data_Quality_Audit_Report.pdf"
    generate_pdf_report(md_report, pdf_path)
    print(f"\nAudit reports saved to {md_path} and {pdf_path}")


if __name__ == "__main__":
    main()
