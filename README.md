# FSN Data Quality Assessment Dashboard

A Streamlit dashboard comparing the 2022 and 2023 outputs from the two supplied FYP2 notebooks. The interface uses a pastel-green theme.

## Run locally

1. Install Python 3.9 or later.
2. Extract this ZIP file.
3. Open a terminal in the extracted folder.
4. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

5. Run the dashboard:

   ```bash
   streamlit run app.py
   ```

## Dashboard pages

- Overview: key dataset and final test-performance indicators.
- Dataset Profile: record counts and data-quality dimensions.
- Model Performance: final model metrics, configuration and reported improvement.
- Year Comparison: side-by-side 2022 and 2023 comparison, sequence findings and limitations.

## Important data note

The two source notebooks contain year-specific outputs. The dashboard uses the final summary figures and dataset profile figures visible in those notebook outputs. It does not claim to load the original row-level Excel datasets. Accuracy and timeliness are explicitly marked as not independently verified, consistent with the notebooks.
