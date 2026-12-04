# Data Quality Audit Report

## 1. Introduction
This report documents a complete data quality audit, cleaning workflow, and before-and-after evaluation performed on a public customer dataset. The objective is to identify and resolve missing values, duplicate records, formatting inconsistencies, invalid entries, and erroneous outliers while preserving the original raw dataset untouched.

## 2. Dataset Information
- **Dataset Name:** Customer Personality Analysis (`marketing_campaign.csv`)
- **Source:** Public Customer Personality Analysis dataset (originally published by iFood / Kaggle, retrieved from public repository)
- **Raw File:** `data/raw/marketing_campaign.csv` (semicolon-delimited `;`, UTF-8 with BOM)
- **Cleaned File:** `data/cleaned/cleaned_marketing_campaign.csv` (standard comma-delimited `,`, UTF-8)
- **Raw Dimensions:** 2240 rows × 29 columns
- **Cleaned Dimensions:** 2053 rows × 29 columns

## 3. Data Quality Issues Identified

### 3.1 Missing Values
- **`Income`:** 24 missing values (1.07% of raw records). All other 28 columns had 0 missing values.

### 3.2 Duplicate Records
- **Exact full-row duplicates:** 0
- **Duplicate customer profiles (identical across all 28 attributes excluding `ID`):** 182

### 3.3 Incorrect Formatting
- File used semicolon (`;`) delimiters instead of standard comma (`,`) separators.
- Column names used mixed casing (`Year_Birth`, `Dt_Customer`, `MntWines`) rather than standardized `snake_case`.
- `Dt_Customer` was stored as raw text (`object`) rather than a validated date type.

### 3.4 Invalid Entries
- **`Year_Birth`:** 3 records contained implausible birth years before 1925 (`1893`, `1899`, `1900`), representing customers over 110 years old during a 2012–2014 campaign.
- **`Marital_Status`:** 7 records contained non-standard or invalid labels: `'Alone'` (3), `'Absurd'` (2), and `'YOLO'` (2).
- **`Income`:** 1 record contained an extreme erroneous value of `666,666.0` (over 12× the median income and 4× the next highest income of `162,397.0`), with Z-score 24.41.

### 3.5 Outliers (IQR Method)
Using the Interquartile Range rule (`Lower = Q1 - 1.5 × IQR`, `Upper = Q3 + 1.5 × IQR`):
- **`Income`:** 8 IQR outliers detected before cleaning (upper bound `118350.50`); 7 legitimate high-income outliers retained after removing the `666,666.0` error.
- **`Year_Birth`:** 3 IQR outliers detected before cleaning (`< 1925`); 0 after cleaning.
- **Spending & Purchase Columns (`MntWines`, `MntMeatProducts`, etc.):** IQR flags high-spending customers; these represent genuine high-value customer segments and were retained.

## 4. Cleaning Methodology
1. **Standardize Column Names:** Converted all 29 column names to lowercase `snake_case`.
2. **Clean Text Formatting:** Stripped leading/trailing whitespace across all string columns and parsed `dt_customer` to standardized `YYYY-MM-DD` dates.
3. **Remove Duplicate Records:** Removed 0 exact duplicates and 182 duplicate customer profiles (keeping the first occurrence).
4. **Handle Missing Values:** Imputed the 24 missing `income` values using the **median** (`51529.00`), chosen over the mean because median is robust against skewed high-income values.
5. **Handle Invalid Values & Outliers:**
   - Removed 3 records with `year_birth < 1925`.
   - Removed 1 record with erroneous `income == 666,666.0`.
   - Standardized `marital_status`: mapped `'Alone'` → `'Single'` and `'Absurd'` / `'YOLO'` → `'Other'`.
   - Retained legitimate high-spending outliers in purchase/spend columns to preserve real customer behavior.

## 5. Before-and-After Comparison

| Metric | Before Cleaning | After Cleaning |
| :--- | ---: | ---: |
| Total Rows | 2240 | 2053 |
| Columns | 29 | 29 |
| Missing Values | 24 | 0 |
| Exact Duplicate Rows | 0 | 0 |
| Duplicate Customer Profiles | 182 | 0 |
| Invalid Values | 11 | 0 |
| Income IQR Outliers | 8 | 7 |
| Year_Birth IQR Outliers | 3 | 0 |

## 6. Results
- **Completeness:** Missing values reduced from 24 to 0 (100% complete).
- **Uniqueness:** Duplicate customer profiles reduced from 182 to 0.
- **Validity:** Invalid birth years, erroneous `666,666.0` income, and non-standard marital status labels reduced from 11 to 0.
- **Consistency:** Standardized comma-separated CSV schema, `snake_case` headers, and ISO `YYYY-MM-DD` dates.
- **Final Dataset:** 2053 rows × 29 columns saved to `data/cleaned/cleaned_marketing_campaign.csv`.

## 7. Conclusion
The automated cleaning pipeline in `src/clean_data.py` significantly improved the reliability, consistency, and analytical readiness of the Customer Personality Analysis dataset. By separating erroneous entries from legitimate high-value customer outliers and documenting every transformation, the dataset is now reproducible and ready for downstream segmentation or predictive modeling while keeping `data/raw/marketing_campaign.csv` completely intact.
