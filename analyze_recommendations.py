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

# Helper: Brand Extraction
def get_brand(title):
    return str(title).split()[0].title()

z_df['Brand'] = z_df['Title'].apply(get_brand)
b_df['Brand'] = b_df['Title'].apply(get_brand)

# Merge
z_df['Price'] = pd.to_numeric(z_df['rivalSellingPrice'], errors='coerce')
b_df['Price'] = pd.to_numeric(b_df['rivalSellingPrice'], errors='coerce')

merged = pd.merge(
    z_df[['GID', 'Title', 'Price', 'Brand', 'Category', 'rivalStockStatus']], 
    b_df[['GID', 'Title', 'Price', 'Brand', 'Category', 'rivalStockStatus']], 
    on='GID', suffixes=('_Z', '_B')
)
valid = merged.dropna(subset=['Price_Z', 'Price_B'])

# 1. Repricing Candidates (Zepto > 1.2 * Blinkit)
valid['Price_Ratio'] = valid['Price_Z'] / valid['Price_B']
repricing = valid[valid['Price_Ratio'] > 1.2].sort_values('Price_Ratio', ascending=False).head(10)
repricing_list = repricing[['Title_Z', 'Price_Z', 'Price_B']].to_dict('records')

# 2. Margin Improvement (Zepto < 0.9 * Blinkit)
# Categories where we are consistently cheaper
valid['Z_Cheaper_Pct'] = (valid['Price_B'] - valid['Price_Z']) / valid['Price_Z'] * 100
margin_cats = valid[valid['Z_Cheaper_Pct'] > 10].groupby('Category_Z')['Z_Cheaper_Pct'].mean().sort_values(ascending=False).head(5).to_dict()

# 3. Deprioritize/Delist (Price Disadvantage > 50%)
delist = valid[valid['Price_Ratio'] > 1.5].sort_values('Price_Ratio', ascending=False).head(10)
delist_list = delist[['Title_Z', 'Price_Z', 'Price_B']].to_dict('records')

# 4. Brand Negotiation (Brands where Zepto Avg Price > Blinkit Avg Price by 10%+)
# We need to act on brands where we are systematically more expensive
brand_stats = valid.groupby('Brand_Z').agg({'Price_Z': 'mean', 'Price_B': 'mean', 'GID': 'count'})
brand_stats = brand_stats[brand_stats['GID'] > 5] # Min 5 SKUs
brand_stats['Price_Ratio'] = brand_stats['Price_Z'] / brand_stats['Price_B']
negotiate = brand_stats[brand_stats['Price_Ratio'] > 1.1].sort_values('Price_Ratio', ascending=False).head(10)
negotiate_list = negotiate[['Price_Ratio']].to_dict()['Price_Ratio']

# 5. Growth Opportunities (Category Gaps)
# Categories where Blinkit has significantly more SKUs (Unmatched)
# We need to count total SKUs per category in original DFs
cat_counts_z = z_df['Category'].value_counts()
cat_counts_b = b_df['Category'].value_counts()
growth_df = pd.DataFrame({'Zepto_Count': cat_counts_z, 'Blinkit_Count': cat_counts_b}).fillna(0)
growth_df['Gap'] = growth_df['Blinkit_Count'] - growth_df['Zepto_Count']
growth_opps = growth_df[growth_df['Gap'] > 0].sort_values('Gap', ascending=False).head(5)['Gap'].to_dict()

metrics = {
    'repricing_candidates': repricing_list,
    'margin_opportunities': margin_cats,
    'delist_candidates': delist_list,
    'brand_negotiation': negotiate_list,
    'growth_opportunities': growth_opps
}

with open('recommendation_metrics.json', 'w') as f:
    json.dump(metrics, f, indent=4)

print("Recommendation metrics saved to recommendation_metrics.json")
