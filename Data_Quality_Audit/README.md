# Data Quality Audit

An end-to-end, reproducible Python data quality audit and cleaning pipeline applied to the public **Customer Personality Analysis** dataset (`marketing_campaign.csv`).

## Project Structure

```text
Data_Quality_Audit/
├── data/
│   ├── raw/
│   │   └── marketing_campaign.csv           # Original untouched public dataset
│   └── cleaned/
│       └── cleaned_marketing_campaign.csv   # Cleaned, standardized dataset
├── src/
│   └── clean_data.py                        # Automated audit, cleaning & reporting script
├── reports/
│   ├── before_profile.csv                   # Statistical profile before cleaning
│   ├── after_profile.csv                    # Statistical profile after cleaning
│   ├── comparison.csv                       # Before-and-after quality metrics
│   ├── missing_values_before.png            # Missingness visualization
│   ├── outliers_before_after.png            # Outlier boxplots before vs after
│   ├── Data_Quality_Audit_Report.md         # Markdown audit report
│   └── Data_Quality_Audit_Report.pdf        # PDF audit report
├── requirements.txt                         # Pinned Python dependencies
└── README.md
```

## Setup & Execution

```powershell
# 1. Create and activate virtual environment
python -m venv venv
venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the audit and cleaning pipeline
python src/clean_data.py
```

## Key Results

| Metric | Before Cleaning | After Cleaning |
| :--- | ---: | ---: |
| Total Rows | 2,240 | 2,053 |
| Columns | 29 | 29 |
| Missing Values | 24 | 0 |
| Duplicate Customer Profiles | 182 | 0 |
| Invalid Values | 11 | 0 |
| Income IQR Outliers | 8 | 7 |
| Year_Birth IQR Outliers | 3 | 0 |
