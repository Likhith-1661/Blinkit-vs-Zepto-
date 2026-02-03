# Zepto vs Blinkit: Comprehensive Analytics Project

This repository contains the analysis codebase, dashboard generation scripts, and Power BI assets for the comparative analysis of Zepto vs Blinkit.

## 📂 Project Structure

### 📊 Power BI Assets (For Windows)
*   **`Zepto_vs_Blinkit_PowerBI_Ready.zip`**: **[IMPORTANT]** This is the master package you need for Windows. It contains:
    *   10 Clean CSV Datasets (Ready for Import).
    *   `READ_ME_FIRST_Guide.md`: Step-by-step instructions to build the dashboard.
*   `PowerBI_Datasets/`: The unzipped folder containing the CSVs.
*   `prepare_powerbi_data.py`: Script to regenerate these CSVs from the raw metrics.

### 🌐 HTML Dashboard (Browser-based)
*   **`dashboard_final.html`**: The fully interactive, single-file dashboard. Open in any browser.
*   `dashboard_template.html`: The HTML structure used by the generator.
*   `generate_final_dashboard.py`: Python script that merges metrics into the template.

### 🐍 Python Analysis (Backend)
Scripts that process `data.csv` (Zepto) and `sheet1.csv` (Blinkit) to produce JSON metrics:
1.  `analyze_quality.py`: Data cleaning and coverage checks.
2.  `analyze_pricing.py`: Price matching and variance analysis.
3.  `analyze_promos.py`: Discount and offer strategy analysis.
4.  `analyze_stock.py`: Availability and OOS tracking.
5.  `analyze_strategy.py`: Market positioning radar scores.
6.  `analyze_recommendations.py`: Actionable business insights.
7.  `analyze_executive.py`: High-level summary and scorecard.

### 📄 Reports
*   `Executive_Report.md`: High-level written summary.
*   `Executive_Summary.pdf` (If generated): PDF export of insights.

## 🚀 How to Run (Linux/Mac)
1.  Ensure Python 3 is installed.
2.  Install dependencies: `pip install pandas numpy`
3.  Run the full pipeline:
    ```bash
    # Run all analysis scripts
    python3 analyze_quality.py
    python3 analyze_pricing.py
    python3 analyze_stock.py
    python3 analyze_promos.py
    python3 analyze_strategy.py
    python3 analyze_recommendations.py
    python3 analyze_executive.py
    
    # Generate Dashboard
    python3 generate_final_dashboard.py
    ```

## 💻 How to Move to Windows (Power BI)
1.  Copy **`Zepto_vs_Blinkit_PowerBI_Ready.zip`** to your Windows machine.
2.  Unzip it.
3.  Open Power BI Desktop.
4.  Follow the included guide to import the CSVs and visualize the data.
