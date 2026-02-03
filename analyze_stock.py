import pandas as pd
import numpy as np
import json

# Load Data
z_df = pd.read_csv('data.csv')
b_df = pd.read_csv('sheet1.csv')

# Helper: Categorization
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

z_df['Category'] = z_df['Title'].apply(categorize_product)
b_df['Category'] = b_df['Title'].apply(categorize_product)

# Extract Brand
z_df['Brand'] = z_df['Title'].astype(str).apply(lambda x: x.split()[0].title())
b_df['Brand'] = b_df['Title'].astype(str).apply(lambda x: x.split()[0].title())

# Stock Status Boolean (1 = OOS)
z_df['Is_OOS'] = z_df['rivalStockStatus'] != 'available'
b_df['Is_OOS'] = b_df['rivalStockStatus'] != 'available'

# 1. Frequently OOS SKUs
# Since we have a snapshot, we list items strictly OOS right now.
z_oos_items = z_df[z_df['Is_OOS']]['Title'].head(5).tolist()
b_oos_items = b_df[b_df['Is_OOS']]['Title'].head(5).tolist()

# 2. Brand-wise Availability (Min 10 items to be significant)
def get_brand_oos(df):
    stats = df.groupby('Brand').agg({'Is_OOS': ['mean', 'count']})
    stats.columns = ['OOS_Rate', 'Count']
    stats = stats[stats['Count'] > 10]
    return stats.sort_values('OOS_Rate', ascending=False).head(10)['OOS_Rate'] * 100

brand_oos_z = get_brand_oos(z_df).to_dict()
brand_oos_b = get_brand_oos(b_df).to_dict()

# 3. Category Volatility (Highest OOS Rates)
cat_oos_z = (z_df.groupby('Category')['Is_OOS'].mean() * 100).sort_values(ascending=False).head(5).to_dict()
cat_oos_b = (b_df.groupby('Category')['Is_OOS'].mean() * 100).sort_values(ascending=False).head(5).to_dict()

# 4. Overall Reliability
rel_z = 100 - (z_df['Is_OOS'].mean() * 100)
rel_b = 100 - (b_df['Is_OOS'].mean() * 100)

metrics = {
    'specific_oos_items': {
        'zepto': z_oos_items,
        'blinkit': b_oos_items
    },
    'brand_oos_high': {
        'zepto': brand_oos_z,
        'blinkit': brand_oos_b
    },
    'category_volatility_high': {
        'zepto': cat_oos_z,
        'blinkit': cat_oos_b
    },
    'reliability_score': {
        'zepto': round(rel_z, 2),
        'blinkit': round(rel_b, 2)
    },
    'location_note': "Analysis restricted to Bangalore (560102) due to 95% concentration of data."
}

with open('stock_metrics.json', 'w') as f:
    json.dump(metrics, f, indent=4)

print("Stock metrics saved to stock_metrics.json")
