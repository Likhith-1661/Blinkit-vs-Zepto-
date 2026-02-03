# Deep Dive: Analytics Workflow & Methodology

This document provides a step-by-step breakdown of how data is transformed from raw CSVs into strategic insights for each of the 7 dashboard sections.

---

## 🏗️ Core Foundation: The "Matched SKU" Engine
Before any analysis occurs, we align the datasets. 
*   **Merge Key**: We use a Global ID (GID) or Title-matching algorithm to perform an **Inner Join** between Zepto and Blinkit data.
*   **Pandas Logic**: `pd.merge(zepto_df, blinkit_df, on='GID', suffixes=('_Z', '_B'))`.
*   **Result**: This ensures we are comparing "Apples to Apples" (exact same product on both platforms).

---

## 📊 Section 1: Data Quality & Coverage
**Goal**: Measure the scale and accuracy of the data.
*   **Workflow**:
    1.  **Count Allocation**: Pandas `len()` and `.count()` on original IDs.
    2.  **OOS Calculation**: Filter rows where `Stock_Status` is "Out of Stock".
        *   `oos_rate = (filtered_df.count() / total_count) * 100`
    3.  **Inconsistency Check**: Cross-check metadata (like weights or brand names) to find errors.
*   **Tech Hint**: Uses `.isna()` and `.value_counts()` to identify gaps in data entry.

---

## 💰 Section 2: Price & Discount Analysis
**Goal**: Determine which platform is cheaper.
*   **Workflow**:
    1.  **Delta Calculation**: Create a new column `Price_Diff = Price_Z - Price_B`.
    2.  **Percentage Variance**: `(Price_Diff / Price_B) * 100`.
    3.  **Aggregation**: Group by Category to find where Zepto wins or loses.
        *   `df.groupby('Category')['Price_Diff_Pct'].mean()`
*   **Logic**: Items are flagged as "Cheaper" only if the price difference > 0.1 to avoid rounding errors.

---

## 🎁 Section 3: Promotion & Offer Strategy
**Goal**: Identify which brand or category is heavily subsidized.
*   **Workflow**:
    1.  **Discount Depth**: Calculate `MRP - Sale_Price`.
    2.  **Penetration**: Count items where `Discount_Pct > 20%`.
    3.  **Private Label Analysis**: Filter for house brands (e.g., Zepto's "Farmley" vs Blinkit's "Harvest").
*   **Logic**: Uses `.sort_values()` on discount depth to surface "Lead Magnets."

---

## 📦 Section 4: Stock & Availability
**Goal**: Track supply chain performance.
*   **Workflow**:
    1.  **Volatility Index**: Track how many times a category's OOS rate spikes.
    2.  **Brand OOS**: Identifying brands that are consistently unavailable on one platform but present on the other.
*   **Logic**: Uses `.query('Stock_Z == "In Stock" and Stock_B == "Out of Stock"')` to find competitive advantages.

---

## 🎯 Section 5: Strategic Market Position
**Goal**: Generate the Radar Scorecard (0-100).
*   **Workflow**:
    1.  **Normalization**: Custom logic to convert OOS rates and Price Win rates into a standard 0-100 scale.
    2.  **Composite Index**: Weighted average of Pricing, Availability, and Promotion Intensity.
*   **Logic**: A high Pricing score means Zepto is consistently cheaper; a high Availability score means Zepto has lower OOS rates than Blinkit.

---

## ⚠️ Section 6: Actionable Recommendations
**Goal**: Threshold-based decision making.
*   **Workflow**:
    1.  **Repricing Alert**: Flag items where `Price_Ratio > 1.2` (Zepto is 20%+ more expensive).
    2.  **Margin Expansion**: Flag categories where Zepto is 15%+ cheaper (room to increase prices slightly).
    3.  **Growth Gap**: Compare total SKU counts per category to find where Blinkit has more "assortment breadth."
*   **Logic**: Strict conditional filtering: `df[df['Price_Ratio'] > 1.2]`.

---

## 🎓 Section 7: Executive Summary
**Goal**: High-level synthesis.
*   **Workflow**:
    1.  **Metric Aggregation**: Pull the "Final Answer" from all 6 previous scripts.
    2.  **Insight Generation**: String formatting to create human-readable takeaways.
        *   *e.g., "Zepto is cheaper in X% of products..."*
    3.  **Radar Mapping**: Finalizing the competitive scores for the Radar Chart.
*   **Logic**: Prioritizes the "Biggest Risk" and "Biggest Opportunity" based on the highest variance items found in Section 6.

---

## 💡 How to Explain This to Management
> "We used a **Modular Pipeline** approach. Instead of one giant script, we broke the analysis into 7 specialized 'Extractors.' This ensures that if the supply chain data changes (Stock), we can update Section 4 without affecting the Pricing analysis in Section 2. Everything is unified by a **Global ID**, allowing for a complete 360-degree view of the competition."
