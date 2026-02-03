import json
import pandas as pd
import os

# Create output directory
OUTPUT_DIR = 'PowerBI_Datasets'
os.makedirs(OUTPUT_DIR, exist_ok=True)

def load_json(filename):
    try:
        with open(filename, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"Warning: {filename} not found.")
        return {}

# Load all metrics
quality = load_json('quality_metrics.json')
pricing = load_json('pricing_metrics.json')
stock = load_json('stock_metrics.json')
promos = load_json('promo_metrics.json')
strategy = load_json('strategy_metrics.json')
recommendations = load_json('recommendation_metrics.json')
executive = load_json('executive_metrics.json')
# Load raw data for product list if needed, but we can rely on metrics for now

print("Transforming data for Power BI...")

# --- 1. Table_Executive (High Level KPIs) ---
# Flatten singular values into a one-row table
exec_data = {
    'Total_Zepto_SKUs': [quality.get('total_zepto', 0)],
    'Total_Blinkit_SKUs': [quality.get('total_blinkit', 0)],
    'Direct_Matches': [quality.get('matched_skus', 0)],
    'Zepto_OOS_Rate': [quality.get('oos_zepto_pct', 0)],
    'Blinkit_OOS_Rate': [quality.get('oos_blinkit_pct', 0)],
    'Zepto_Cheaper_Count': [pricing.get('cheaper_count', {}).get('zepto', 0)],
    'Blinkit_Cheaper_Count': [pricing.get('cheaper_count', {}).get('blinkit', 0)],
    'Exact_Match_Count': [pricing.get('cheaper_count', {}).get('tie', 0)],
    'Biggest_Risk_Text': [executive.get('biggest_risk', '')],
    'Biggest_Opp_Text': [executive.get('biggest_opportunity', '')]
}
df_exec = pd.DataFrame(exec_data)
df_exec.to_csv(f'{OUTPUT_DIR}/Table_Executive_KPIs.csv', index=False)

# --- 2. Fact_Category_Performance (Pricing & Stock by Category) ---
# Combine pricing diffs and OOS data if possible, or keep separate
# Pricing Diffs
cat_diffs = pricing.get('avg_diff_by_category', {})
df_cat_price = pd.DataFrame(list(cat_diffs.items()), columns=['Category', 'Avg_Price_Diff_Pct'])
df_cat_price.to_csv(f'{OUTPUT_DIR}/Fact_Category_Pricing.csv', index=False)

# Margin Opportunities (Categories)
margin_opps = recommendations.get('margin_opportunities', {})
df_margin = pd.DataFrame(list(margin_opps.items()), columns=['Category', 'Zepto_Cheaper_By_Pct'])
df_margin.to_csv(f'{OUTPUT_DIR}/Fact_Margin_Opportunities.csv', index=False)


# --- 3. Fact_Products_Variance (High Variance Items) ---
bad_products = pricing.get('high_variance_products', [])
df_var = pd.DataFrame(bad_products)
if not df_var.empty:
    df_var.columns = ['Product_Name', 'Zepto_Price', 'Blinkit_Price', 'Price_Diff_Pct']
    df_var.to_csv(f'{OUTPUT_DIR}/Fact_High_Variance_Products.csv', index=False)


# --- 4. Fact_Recommendations (Action Items) ---
# Repricing
repricing = recommendations.get('repricing_candidates', [])
df_rep = pd.DataFrame(repricing)
if not df_rep.empty:
    df_rep.rename(columns={'Title_Z': 'Product', 'Price_Z': 'Zepto_Price', 'Price_B': 'Blinkit_Price'}, inplace=True)
    df_rep['Type'] = 'Repricing Alert'
    df_rep.to_csv(f'{OUTPUT_DIR}/Fact_Rec_Repricing.csv', index=False)

# Delisting
delist = recommendations.get('delist_candidates', [])
df_delist = pd.DataFrame(delist)
if not df_delist.empty:
    df_delist.rename(columns={'Title_Z': 'Product', 'Price_Z': 'Zepto_Price', 'Price_B': 'Blinkit_Price'}, inplace=True)
    df_delist['Type'] = 'Delist Candidate'
    df_delist.to_csv(f'{OUTPUT_DIR}/Fact_Rec_Delist.csv', index=False)

# Growth (Category Gaps)
growth = recommendations.get('growth_opportunities', {})
df_growth = pd.DataFrame(list(growth.items()), columns=['Category', 'Missing_SKU_Count'])
df_growth.to_csv(f'{OUTPUT_DIR}/Fact_Rec_Growth.csv', index=False)


# --- 5. Fact_Strategy_Scorecard ---
scorecard = executive.get('scorecard', {})
# Transpose for easier charting: Category | Zepto_Score | Blinkit_Score
rows = []
for metric, scores in scorecard.items():
    rows.append({
        'Metric': metric,
        'Zepto_Score': scores.get('Zepto', 0),
        'Blinkit_Score': scores.get('Blinkit', 0)
    })
df_score = pd.DataFrame(rows)
df_score.to_csv(f'{OUTPUT_DIR}/Fact_Strategy_Scorecard.csv', index=False)


# --- 6. Table_Executive_Insights (Text Lists) ---
insights = executive.get('top_insights', [])
df_insights = pd.DataFrame(insights, columns=['Insight_Text'])
df_insights.to_csv(f'{OUTPUT_DIR}/Table_Executive_Insights.csv', index=False)

actions_st = executive.get('actions', {}).get('short_term', [])
df_st = pd.DataFrame(actions_st, columns=['Action_Item'])
df_st['Type'] = 'Short Term'

actions_lt = executive.get('actions', {}).get('long_term', [])
df_lt = pd.DataFrame(actions_lt, columns=['Action_Item'])
df_lt['Type'] = 'Long Term'

df_actions = pd.concat([df_st, df_lt])
df_actions.to_csv(f'{OUTPUT_DIR}/Table_Executive_Actions.csv', index=False)


print(f"Successfully created {len(os.listdir(OUTPUT_DIR))} CSV files in '{OUTPUT_DIR}'")
print("Ready for Power BI import.")
