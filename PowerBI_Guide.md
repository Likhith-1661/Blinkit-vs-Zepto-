# Power BI Implementation Guide

This guide explains how to import your generated data and create the "Zepto vs Blinkit" Executive Dashboard in Power BI Desktop.

## Phase 1: Import Data
1.  Open **Power BI Desktop**.
2.  Click **Get Data** -> **Text/CSV**.
3.  Navigate to the `PowerBI_Datasets` folder in your project directory.
4.  Import all **10 CSV files** found there (e.g., `Table_Executive_KPIs.csv`, `Fact_Category_Pricing.csv`, etc.).
5.  Click **Load** for each.

## Phase 2: The Executive Summary Tab (Page 1)
Create a new page named **"Executive Summary"**.

### 1. Top KPIs (Card Visuals)
*   **Total Zepto SKUs**: Drag `Total_Zepto_SKUs` from `Table_Executive_KPIs`.
*   **Zepto OOS Rate**: Drag `Zepto_OOS_Rate` (Format as %).
*   **Zepto Cheaper Count**: Drag `Zepto_Cheaper_Count`.

### 2. Strategic Insights (Multi-row Card)
*   Select the **Multi-row Card** visual.
*   Drag `Insight_Text` from `Table_Executive_Insights`.

### 3. Strategy Scorecard (Radar Chart or Bar Chart)
*(Note: Radar Chart requires a custom visual import. Use Clustered Bar Chart if unavailable)*
*   **Axis**: `Metric` from `Fact_Strategy_Scorecard`.
*   **Values**: `Zepto_Score` and `Blinkit_Score`.

### 4. Risk & Opportunity (Text Box)
*   Create a text box/card showing `Biggest_Risk_Text` and `Biggest_Opp_Text` from `Table_Executive_KPIs`.

### 5. Action Items (Table)
*   Create a **Table** visual.
*   Columns: `Type` and `Action_Item` from `Table_Executive_Actions`.

## Phase 3: Recommendations Tab (Page 2)
Create a new page named **"Actionable Recommendations"**.

### 1. Repricing Alerts (Table)
*   Visual: **Table**.
*   Data: `Fact_Rec_Repricing`.
*   Columns: `Product`, `Zepto_Price`, `Blinkit_Price`.
*   **Conditional Formatting**: Highlight `Zepto_Price` in Red.

### 2. Margin Opportunities (Bar Chart)
*   Visual: **Clustered Bar Chart**.
*   Data: `Fact_Margin_Opportunities`.
*   Axis: `Category`.
*   Values: `Zepto_Cheaper_By_Pct`.

### 3. Growth Opportunities (Tree Map or Bar Chart)
*   Visual: **Tree Map**.
*   Data: `Fact_Rec_Growth`.
*   Group: `Category`.
*   Values: `Missing_SKU_Count`.

## Phase 4: Data Refresh
To update the dashboard with new data in the future:
1.  Run the Python analysis scripts (`analyze_*.py`).
2.  Run `python3 prepare_powerbi_data.py`.
3.  Click **Refresh** in Power BI.
