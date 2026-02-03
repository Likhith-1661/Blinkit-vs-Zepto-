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

# Clean Discount
z_df['Discount'] = pd.to_numeric(z_df['rivalDiscountPercent'], errors='coerce').fillna(0)
b_df['Discount'] = pd.to_numeric(b_df['rivalDiscountPercent'], errors='coerce').fillna(0)

# 1. Brands with Highest Promo Visibility
# Metric: Avg Discount % per Brand (min 5 products)
def get_top_promo_brands(df):
    brand_stats = df.groupby('Brand').agg({'Discount': 'mean', 'GID': 'count'})
    brand_stats = brand_stats[brand_stats['GID'] > 5] # Only significant brands
    return brand_stats.sort_values('Discount', ascending=False).head(10)['Discount'].to_dict()

top_brands_z = get_top_promo_brands(z_df)
top_brands_b = get_top_promo_brands(b_df)

# 2. Private Label Share (Proxy using SKU Count)
# PL Keywords: Zepto, Blinkit, Whole Farm, Popular Essentials, Relish
pl_keywords = ['zepto', 'blinkit', 'whole farm', 'popular essential', 'relish']

def is_pl(title, brand):
    txt = (str(title) + " " + str(brand)).lower()
    return any(k in txt for k in pl_keywords)

z_df['Is_PL'] = z_df.apply(lambda x: is_pl(x['Title'], x['Brand']), axis=1)
b_df['Is_PL'] = b_df.apply(lambda x: is_pl(x['Title'], x['Brand']), axis=1)

pl_share_z = (z_df['Is_PL'].sum() / len(z_df)) * 100
pl_share_b = (b_df['Is_PL'].sum() / len(b_df)) * 100

# 3. High Discount + Potential High Demand
# Proxy: High Discount (>20%) AND Out of Stock (Implies cleared out)
# Or just High Discount items
top_discounted_items = z_df[z_df['Discount'] > 30].sort_values('Discount', ascending=False).head(5)[['Title', 'Discount', 'rivalStockStatus']]
# Rename logic for output
top_discounted_items['Demand_Signal'] = top_discounted_items['rivalStockStatus'].apply(lambda x: 'High (OOS)' if x != 'available' else 'Moderate (Available)')
high_demand_list = top_discounted_items[['Title', 'Discount', 'Demand_Signal']].to_dict('records')

# 4. Most Promotion Driven Categories
# Avg Discount by Category
cat_promo_z = z_df.groupby('Category')['Discount'].mean().sort_values(ascending=False).head(5).to_dict()

# Prepare Metrics
metrics = {
    'top_promo_brands': {
        'zepto': top_brands_z,
        'blinkit': top_brands_b
    },
    'private_label_share': {
        'zepto': round(pl_share_z, 2),
        'blinkit': round(pl_share_b, 2)
    },
    'high_pot_items': high_demand_list,
    'top_promo_categories': cat_promo_z
}

with open('promo_metrics.json', 'w') as f:
    json.dump(metrics, f, indent=4)

print("Promo metrics saved to promo_metrics.json")
