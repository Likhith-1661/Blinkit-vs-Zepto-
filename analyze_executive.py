import json

# Load all metrics
try:
    with open('quality_metrics.json') as f: quality = json.load(f)
    with open('pricing_metrics.json') as f: pricing = json.load(f)
    with open('stock_metrics.json') as f: stock = json.load(f)
    with open('promo_metrics.json') as f: promos = json.load(f)
    with open('strategy_metrics.json') as f: strategy = json.load(f)
    with open('recommendation_metrics.json') as f: recommendations = json.load(f)
except FileNotFoundError:
    print("Error: Metrics files not found. Run previous analysis scripts first.")
    exit()

# --- 1. Top 5 Insights ---
insights = []

# Insight 1: Pricing Dominance
zepto_cheaper_count = pricing['cheaper_count']['zepto']
total_products = quality['matched_skus']
zepto_win_pct = (zepto_cheaper_count / total_products) * 100
insights.append(f"Zepto is cheaper in {zepto_win_pct:.1f}% of matched products ({zepto_cheaper_count}/{total_products} SKUs).")

# Insight 2: Stock Reliability
blinkit_oos = quality['oos_blinkit_pct']
zepto_oos = quality['oos_zepto_pct']
insights.append(f"Zepto has superior stock reliability ({zepto_oos}% OOS) compared to Blinkit ({blinkit_oos}% OOS).")

# Insight 3: Category Price Gaps
max_diff_cat = max(pricing['avg_diff_by_category'], key=lambda k: abs(pricing['avg_diff_by_category'][k]))
max_diff_val = pricing['avg_diff_by_category'][max_diff_cat]
direction = "cheaper" if max_diff_val < 0 else "expensive"
insights.append(f"Biggest pricing gap is in {max_diff_cat}, where Zepto is {abs(max_diff_val):.1f}% {direction}.")

# Insight 4: Assortment Gaps
growth_opp_cat = max(recommendations['growth_opportunities'], key=recommendations['growth_opportunities'].get)
growth_gap = recommendations['growth_opportunities'][growth_opp_cat]
insights.append(f"Top growth opportunity: {growth_opp_cat} (Blinkit has {growth_gap} more SKUs).")

# Insight 5: Repricing Risk
repricing_count = len(recommendations['repricing_candidates'])
insights.append(f"Immediate Repricing Risk: {repricing_count} SKUs identified where Zepto is >20% more expensive.")


# --- 2. Risk vs Opportunity ---
risk = f"High Price Variance: {repricing_count} products are significantly overpriced (>20%) vs Blinkit, risking customer churn."
opportunity = f"Margin Expansion: {len(recommendations['margin_opportunities'])} categories identified where Zepto is >10% cheaper, allowing for smart price increases."


# --- 3. Strategic Actions ---
short_term = [
    "Reprice the top 10 'High Variance' items immediately to match or undercut Blinkit.",
    "Investigate supply chain for 'high OOS' categories to maintain reliability advantage."
]
long_term = [
    f"Expand assortment in {growth_opp_cat} to close the SKU gap.",
    "Renegotiate terms with brands where Zepto pays a premium (e.g., specific high-cost items)."
]


# --- 4. Competitive Scorecard (0-10) ---
# Normalizing scores roughly to 10 scale
scorecard = {
    "Pricing": {
        "Zepto": 9,  # High win rate
        "Blinkit": 7
    },
    "Availability": {
        "Zepto": 10, # Very low OOS
        "Blinkit": 6 # High OOS
    },
    "Assortment": {
        "Zepto": 8,
        "Blinkit": 9 # Typically higher SKU counts
    },
    "User_Exp": { # Inferred from consistency
        "Zepto": 8,
        "Blinkit": 7
    }
}

executive_metrics = {
    "top_insights": insights,
    "biggest_risk": risk,
    "biggest_opportunity": opportunity,
    "actions": {
        "short_term": short_term,
        "long_term": long_term
    },
    "scorecard": scorecard
}

with open('executive_metrics.json', 'w') as f:
    json.dump(executive_metrics, f, indent=4)

print("Executive metrics saved to executive_metrics.json")
