import pandas as pd
import numpy as np
import json

# Load Data
z_df = pd.read_csv('data.csv')
b_df = pd.read_csv('sheet1.csv')

# --- Helper Functions (Reused) ---
def categorize_product(title):
    title = str(title).lower()
    if 'rice' in title or 'basmati' in title: return 'Rice & Grains'
    if 'atta' in title or 'flour' in title: return 'Atta & Flours'
    if 'oil' in title and 'hair' not in title: return 'Oil & Ghee'
    if 'dal' in title or 'pulse' in title: return 'Dals & Pulses'
    if 'spice' in title or 'masala' in title: return 'Spices'
    if 'tea' in title or 'coffee' in title: return 'Tea & Coffee'
    if 'biscuit' in title or 'cookie' in title: return 'Biscuits & Cookies'
    if 'chocolate' in title or 'candy' in title: return 'Chocolates & Candies'
    if 'chips' in title or 'snack' in title: return 'Snacks & Chips'
    if 'juice' in title or 'drink' in title: return 'Juices & Drinks'
    if 'detergent' in title: return 'Household'
    if 'soap' in title: return 'Bath & Body'
    return 'Others'

# Merge and Prep
merged = pd.merge(z_df, b_df, on='GID', suffixes=('_Z', '_B'), how='inner')
merged['Category'] = merged['Title_Z'].apply(categorize_product)
# Extract Brand
merged['Brand'] = merged['Title_Z'].astype(str).apply(lambda x: x.split()[0].title())

merged['Price_Z'] = pd.to_numeric(merged['rivalSellingPrice_Z'], errors='coerce')
merged['Price_B'] = pd.to_numeric(merged['rivalSellingPrice_B'], errors='coerce')
valid = merged.dropna(subset=['Price_Z', 'Price_B'])

# --- 1. Price Leader by Category ---
# Who has more "Wins" per category?
valid['Winner'] = np.where(valid['Price_Z'] < valid['Price_B'], 'Zepto', 
                           np.where(valid['Price_B'] < valid['Price_Z'], 'Blinkit', 'Tie'))

cat_wins = valid.groupby(['Category', 'Winner']).size().unstack(fill_value=0)
cat_wins['Leader'] = np.where(cat_wins['Zepto'] > cat_wins['Blinkit'], 'Zepto', 'Blinkit')
leader_board = cat_wins['Leader'].to_dict()

# --- 2. Brand Price Differences ---
# Avg % Diff per Brand (Min 5 items)
valid['Diff_Pct'] = ((valid['Price_Z'] - valid['Price_B']) / valid['Price_B']) * 100
brand_diff = valid.groupby('Brand')['Diff_Pct'].mean()
brand_counts = valid['Brand'].value_counts()
sig_brands = brand_diff[brand_counts > 5].sort_values()
# Top 5 Cheapest on Zepto vs Blinkit
brand_deltas = {
    'zepto_cheaper': sig_brands.head(5).to_dict(), # Negative values
    'blinkit_cheaper': sig_brands.tail(5).to_dict()  # Positive values
}

# --- 3. Active Price Competition ---
# Items with gap < 5% but not 0 (Fierce battleground)
valid['Abs_Diff'] = valid['Diff_Pct'].abs()
active_comp = valid[(valid['Abs_Diff'] > 0) & (valid['Abs_Diff'] < 5)]
active_comp_count = len(active_comp)
active_comp_examples = active_comp[['Title_Z', 'Price_Z', 'Price_B', 'Diff_Pct']].head(5).to_dict('records')

# --- 4. Strategic Position Radar ---
# Calculate normalized scores (0-100) for Radar Chart
# Pricing: % of Wins
total_matches = len(valid)
score_price_z = (len(valid[valid['Winner'] == 'Zepto']) / total_matches) * 100
score_price_b = (len(valid[valid['Winner'] == 'Blinkit']) / total_matches) * 100

# Availability: Reliability Score (From previous stock logic)
z_oos = z_df['rivalStockStatus'] != 'available'
b_oos = b_df['rivalStockStatus'] != 'available'
score_stock_z = 100 - (z_oos.mean() * 100)
score_stock_b = 100 - (b_oos.mean() * 100)

# Promotions: Discount Penetration
z_disc_pen = (pd.to_numeric(z_df['rivalDiscountPercent'], errors='coerce') > 0).mean() * 100
b_disc_pen = (pd.to_numeric(b_df['rivalDiscountPercent'], errors='coerce') > 0).mean() * 100

strategy_scores = {
    'zepto': {'Pricing': score_price_z, 'Availability': score_stock_z, 'Promotions': z_disc_pen},
    'blinkit': {'Pricing': score_price_b, 'Availability': score_stock_b, 'Promotions': b_disc_pen}
}

# --- 5. Aggression (Customer Acquisition) ---
# Deep Discounts (>40%) count
agg_z = len(z_df[pd.to_numeric(z_df['rivalDiscountPercent'], errors='coerce') > 40])
agg_b = len(b_df[pd.to_numeric(b_df['rivalDiscountPercent'], errors='coerce') > 40])

metrics = {
    'category_leaders': leader_board,
    'brand_price_deltas': brand_deltas,
    'active_competition': {
        'count': active_comp_count,
        'examples': active_comp_examples
    },
    'strategy_radar': strategy_scores,
    'acquisition_aggression': {'zepto_deep_disc_count': agg_z, 'blinkit_deep_disc_count': agg_b}
}

with open('strategy_metrics.json', 'w') as f:
    json.dump(metrics, f, indent=4)

print("Strategy metrics saved to strategy_metrics.json")
