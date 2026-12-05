# Data Quality Audit & Cleaning Pipeline

### An End-to-End Python Project for Data Quality Analysis and Automated Data Cleaning

## Project Overview

This project implements an automated Data Quality Audit and Cleaning Pipeline using Python. It analyzes a public Customer Personality Analysis dataset, identifies data quality issues, applies cleaning and standardization techniques, and generates detailed audit reports.

The pipeline ensures reproducibility while preserving the original raw dataset.

## Project Objectives

- Identify missing values and invalid records.
- Detect duplicate customer profiles.
- Analyze statistical outliers using the IQR method.
- Clean and standardize dataset entries.
- Generate before-and-after statistical comparisons.
- Produce automated Markdown and PDF audit reports.

## Key Features

1. Missing Value Detection
2. Duplicate Record Identification
3. Statistical Outlier Detection
4. Data Cleaning and Standardization
5. Before-and-After Data Comparison
6. Automated Report Generation
7. Data Quality Visualization

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Core programming |
| Pandas | Data manipulation |
| NumPy | Numerical operations |
| Matplotlib | Data visualization |
| Seaborn | Statistical visualization |
| Missingno | Missing value analysis |
| SciPy | Statistical analysis |
| FP​​DF | PDF report generation |

## Dataset Information

**Dataset:** Customer Personality Analysis

**File:** marketing_campaign.csv

**Original Dimensions:** 2,240 rows × 29 columns

**Cleaned Dimensions:** 2,053 rows × 29 columns

## Data Quality Results

| Metric | Before | After |
|---|---:|---:|
| Total Rows | 2240 | 2053 |
| Columns | 29 | 29 |
| Missing Values | 24 | 0 |
| Exact Duplicate Rows | 0 | 0 |
| Duplicate Customer Profiles | 182 | 0 |
| Invalid Values | 11 | 0 |

## Project Structure

```text
Data_Quality_Audit/
│
├── data/
│   ├── raw/
│   └── cleaned/
│
├── reports/
│   ├── before_profile.csv
│   ├── after_profile.csv
│   ├── comparison.csv
│   ├── Data_Quality_Audit_Report.md
│   ├── Data_Quality_Audit_Report.pdf
│   ├── missing_values_before.png
│   └── outliers_before_after.png
│
├── src/
│   └── clean_data.py
│
├── requirements.txt
└── README.md
```

## Installation & Execution

### 1. Clone the Repository

```bash
git clone https://github.com/Yuktip2011/codenova_task-2.git
```

### 2. Navigate to Project Folder

```bash
cd codenova_task-2/Data_Quality_Audit
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the Cleaning Pipeline

```bash
python src/clean_data.py
```

## Generated Outputs

- Cleaned CSV dataset
- Before-and-after statistical profiles
- Data quality comparison report
- Missing value visualization
- Outlier visualization
- Automated PDF audit report
- Markdown documentation

## Conclusion

This project demonstrates practical data preprocessing, statistical analysis, data quality assessment, and automated reporting using Python.

The pipeline is designed to make data cleaning reproducible, transparent, and easy to understand.

## Author

**Yukti Patil**

B.Tech – Artificial Intelligence and Data Science

GitHub: Yuktip2011