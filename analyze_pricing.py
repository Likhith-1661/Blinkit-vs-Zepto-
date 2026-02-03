import pandas as pd
import numpy as np
import json

# Load Data
z_df = pd.read_csv('data.csv')
b_df = pd.read_csv('sheet1.csv')

# Helper: Categorization (Reuse)
def categorize_product(title):
    title = str(title).lower()
    if 'rice' in title or 'basmati' in title: return 'Rice & Grains'
    if 'atta' in title or 'flour' in title: return 'Atta & Flours'
    if 'oil' in title and 'hair' not in title: return 'Oil & Ghee'
    if 'dal' in title or 'pulse' in title: return 'Dals & Pulses'
    if 'spice' in title or 'masala' in title or 'salt' in title or 'sugar' in title: return 'Spices, Salt & Sugar'
    if 'tea' in title or 'coffee' in title: return 'Tea & Coffee'
    if 'biscuit' in title or 'cookie' in title: return 'Biscuits & Cookies'
    if 'chocolate' in title or 'candy' in title: return 'Chocolates & Candies'
    if 'chips' in title or 'snack' in title: return 'Snacks & Chips'
    if 'juice' in title or 'drink' in title: return 'Juices & Drinks'
    if 'soap' in title or 'body wash' in title: return 'Bath & Body'
    if 'shampoo' in title or 'hair' in title: return 'Hair Care'
    if 'face' in title or 'cream' in title: return 'Skin & Face Care'
    if 'diaper' in title or 'baby' in title: return 'Baby Care'
    if 'detergent' in title or 'cleaner' in title: return 'Household Care'
    return 'Others'

# Merge for comparison
merged = pd.merge(
    z_df, b_df, on='GID', suffixes=('_Z', '_B'), how='inner'
)
merged['Category'] = merged['Title_Z'].apply(categorize_product)

# Clean Prices
merged['Price_Z'] = pd.to_numeric(merged['rivalSellingPrice_Z'], errors='coerce')
merged['Price_B'] = pd.to_numeric(merged['rivalSellingPrice_B'], errors='coerce')
merged['MRP_Z'] = pd.to_numeric(merged['rivalMRP_Z'], errors='coerce')

# Filter valid prices
valid_prices = merged.dropna(subset=['Price_Z', 'Price_B'])

# 1. Cheaper Platform (Identity SKUs)
valid_prices['Price_Diff_Val'] = valid_prices['Price_Z'] - valid_prices['Price_B']
zepto_cheaper = valid_prices[valid_prices['Price_Diff_Val'] < 0]
blinkit_cheaper = valid_prices[valid_prices['Price_Diff_Val'] > 0]
ties = valid_prices[valid_prices['Price_Diff_Val'] == 0]

# 2. Avg Price Difference % by Category
# Formula: (Z - B) / B * 100
valid_prices['Price_Diff_Pct'] = (valid_prices['Price_Diff_Val'] / valid_prices['Price_B']) * 100
avg_diff_cat = valid_prices.groupby('Category')['Price_Diff_Pct'].mean().sort_values().to_dict()

# 3. Highest Price Variance
high_var = valid_prices.assign(Abs_Diff=lambda x: x['Price_Diff_Pct'].abs()).sort_values('Abs_Diff', ascending=False).head(10)
high_var_list = high_var[['Title_Z', 'Price_Z', 'Price_B', 'Price_Diff_Pct']].to_dict('records')

# 4. Discount Frequency (Prevalence)
# Count items with Discount > 0
z_df['Has_Discount'] = pd.to_numeric(z_df['rivalDiscountPercent'], errors='coerce') > 0
b_df['Has_Discount'] = pd.to_numeric(b_df['rivalDiscountPercent'], errors='coerce') > 0

disc_pen_z = (z_df['Has_Discount'].sum() / len(z_df)) * 100
disc_pen_b = (b_df['Has_Discount'].sum() / len(b_df)) * 100

# 5. Flat vs Combo (Bundling)
# Check 'Bundling' column
# 'Pack of 1' vs others
bundling_z = z_df['Bundling'].value_counts(normalize=True) * 100
bundling_b = b_df['Bundling'].value_counts(normalize=True) * 100

z_flat_pct = bundling_z.get('Pack Of 1', 100) # Default to 100 if only pack of 1 exists
z_combo_pct = 100 - z_flat_pct

b_flat_pct = bundling_b.get('Pack Of 1', 100)
b_combo_pct = 100 - b_flat_pct

metrics = {
    'cheaper_count': {
        'zepto': len(zepto_cheaper),
        'blinkit': len(blinkit_cheaper),
        'tie': len(ties)
    },
    'avg_diff_by_category': avg_diff_cat,
    'high_variance_products': high_var_list,
    'discount_penetration': {
        'zepto': round(disc_pen_z, 2),
        'blinkit': round(disc_pen_b, 2)
    },
    'bundling_split': {
        'zepto': {'flat': round(z_flat_pct, 2), 'combo': round(z_combo_pct, 2)},
        'blinkit': {'flat': round(b_flat_pct, 2), 'combo': round(b_combo_pct, 2)}
    }
}

with open('pricing_metrics.json', 'w') as f:
    json.dump(metrics, f, indent=4)

print("Pricing metrics saved to pricing_metrics.json")
