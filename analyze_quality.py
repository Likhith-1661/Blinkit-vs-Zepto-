import pandas as pd
import numpy as np
import json

# Load Data
try:
    z_df = pd.read_csv('data.csv')
    b_df = pd.read_csv('sheet1.csv')
except FileNotFoundError:
    print("Error: Files not found")
    exit()

# Metric 1: Total SKUs
total_zepto = len(z_df)
total_blinkit = len(b_df)

# Helper: Categorization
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
    if 'chips' in title or 'snack' in title or 'namkeen' in title: return 'Snacks & Chips'
    if 'juice' in title or 'drink' in title or 'soda' in title: return 'Juices & Drinks'
    if 'soap' in title or 'body wash' in title: return 'Bath & Body'
    if 'shampoo' in title or 'hair' in title: return 'Hair Care'
    if 'face' in title or 'cream' in title: return 'Skin & Face Care'
    if 'diaper' in title or 'baby' in title: return 'Baby Care'
    if 'detergent' in title or 'cleaner' in title: return 'Household Care'
    return 'Others'

z_df['Category'] = z_df['Title'].apply(categorize_product)
b_df['Category'] = b_df['Title'].apply(categorize_product)

# Metric 2: Category Commonality
cats_z = set(z_df['Category'].unique())
cats_b = set(b_df['Category'].unique())
common_cats = list(cats_z.intersection(cats_b))
missing_in_z = list(cats_b - cats_z)
missing_in_b = list(cats_z - cats_b)

# Metric 3: Out of Stock %
oos_z_count = z_df[z_df['rivalStockStatus'] != 'available'].shape[0]
oos_b_count = b_df[b_df['rivalStockStatus'] != 'available'].shape[0]
oos_z_pct = (oos_z_count / total_zepto) * 100
oos_b_pct = (oos_b_count / total_blinkit) * 100

# Metric 4: Inconsistencies (Matched by GID)
merged = pd.merge(
    z_df[['GID', 'Title', 'UoMQty', 'rivalSellingPrice', 'rivalStockStatus', 'Category']], 
    b_df[['GID', 'Title', 'UoMQty', 'rivalSellingPrice', 'rivalStockStatus', 'Category']], 
    on='GID', 
    suffixes=('_Z', '_B'),
    how='inner'
)

# Price Inconsistency (>0 difference)
merged['Price_Diff'] = abs(merged['rivalSellingPrice_Z'] - merged['rivalSellingPrice_B'])
inconsistent_price = merged[merged['Price_Diff'] > 0].shape[0]

# Quantity Inconsistency
merged['Qty_Mismatch'] = merged['UoMQty_Z'] != merged['UoMQty_B']
inconsistent_qty = merged[merged['Qty_Mismatch']].shape[0]

# Brand Inconsistency (Heuristic: First word of Title)
merged['Brand_Z'] = merged['Title_Z'].str.split().str[0].str.lower()
merged['Brand_B'] = merged['Title_B'].str.split().str[0].str.lower()
merged['Brand_Mismatch'] = merged['Brand_Z'] != merged['Brand_B']
inconsistent_brand = merged[merged['Brand_Mismatch']].shape[0]

# Metric 5: Unreliable Data (Missing Values)
# Define "Unreliable" as rows with missing Price or missing Stock status
unreliable_z = z_df[z_df['rivalSellingPrice'].isna() | z_df['rivalStockStatus'].isna()].shape[0]
unreliable_b = b_df[b_df['rivalSellingPrice'].isna() | b_df['rivalStockStatus'].isna()].shape[0]

# Identify Categories with most unreliable data (using combined count)
z_unrel_cat = z_df[z_df['rivalSellingPrice'].isna()].groupby('Category').size().sort_values(ascending=False).head(5)
b_unrel_cat = b_df[b_df['rivalSellingPrice'].isna()].groupby('Category').size().sort_values(ascending=False).head(5)

# Prepare JSON output
metrics = {
    'total_zepto': int(total_zepto),
    'total_blinkit': int(total_blinkit),
    'common_categories': common_cats,
    'missing_in_zepto': missing_in_z,
    'missing_in_blinkit': missing_in_b,
    'oos_zepto_pct': round(oos_z_pct, 2),
    'oos_blinkit_pct': round(oos_b_pct, 2),
    'matched_skus': len(merged),
    'inconsistencies': {
        'price': int(inconsistent_price),
        'quantity': int(inconsistent_qty),
        'brand': int(inconsistent_brand)
    },
    'unreliable_count': {
        'zepto': int(unreliable_z),
        'blinkit': int(unreliable_b)
    },
    'unreliable_categories_zepto': z_unrel_cat.to_dict(),
    'unreliable_categories_blinkit': b_unrel_cat.to_dict()
}

with open('quality_metrics.json', 'w') as f:
    json.dump(metrics, f, indent=4)

print("Quality metrics saved to quality_metrics.json")
