import json
import os

# Paths (Assuming current directory)
METRICS_DIR = "."
TEMPLATE_FILE = "dashboard_template.html"
OUTPUT_FILE = "dashboard_final.html"

def load_json(filename):
    with open(os.path.join(METRICS_DIR, filename), 'r') as f:
        return json.load(f)

def run():
    print("Loading metrics...")
    try:
        pricing = load_json('pricing_metrics.json')
        stock = load_json('stock_metrics.json')
        promos = load_json('promo_metrics.json')
        strategy = load_json('strategy_metrics.json')
        quality = load_json('quality_metrics.json')
        recommendations = load_json('recommendation_metrics.json')
        executive = load_json('executive_metrics.json')
    except FileNotFoundError as e:
        print(f"Error loading metrics: {e}")
        print("Please run analyze_*.py scripts first.")
        return

    print("Reading template...")
    with open(TEMPLATE_FILE, 'r') as f:
        template = f.read()

    # --- Prepare Data for Injection ---
    
    # 1. Quality & Coverage
    total_zepto = quality['total_zepto']
    total_blinkit = quality['total_blinkit']
    direct_matches = quality['matched_skus']
    z_oos_rate = quality['oos_zepto_pct']
    b_oos_rate = quality['oos_blinkit_pct']
    inconsistencies = sum(quality['inconsistencies'].values())
    
    # 2. Pricing
    z_cheaper = pricing['cheaper_count']['zepto']
    b_cheaper = pricing['cheaper_count']['blinkit']
    exact_match = pricing['cheaper_count']['tie']
    
    # 3. Promos
    z_pl_share = promos['private_label_share']['zepto']
    b_pl_share = promos['private_label_share']['blinkit']
    
    # 4. Stock Reliability
    z_reliability = stock['reliability_score']['zepto']
    b_reliability = stock['reliability_score']['blinkit']
    
    # 5. Aggression
    z_aggression = strategy['acquisition_aggression']['zepto_deep_disc_count']
    b_aggression = strategy['acquisition_aggression']['blinkit_deep_disc_count']
    war_zone_count = strategy['active_competition']['count']

    # --- Replacements ---
    html = template
    
    # Simple String Replacements
    replacements = {
        '{{TOTAL_ZEPTO}}': f"{total_zepto:,}",
        '{{TOTAL_BLINKIT}}': f"{total_blinkit:,}",
        '{{DIRECT_MATCHES}}': f"{direct_matches:,}",
        '{{Z_OOS_RATE}}': f"{z_oos_rate}",
        '{{B_OOS_RATE}}': f"{b_oos_rate}",
        '{{INCONSISTENCIES}}': f"{inconsistencies}",
        '{{Z_CHEAPER}}': f"{z_cheaper}",
        '{{B_CHEAPER}}': f"{b_cheaper}",
        '{{EXACT_MATCH}}': f"{exact_match}",
        '{{Z_PL_SHARE}}': f"{z_pl_share}",
        '{{B_PL_SHARE}}': f"{b_pl_share}",
        '{{Z_RELIABILITY}}': f"{z_reliability}",
        '{{B_RELIABILITY}}': f"{b_reliability}",
        '{{Z_AGGRESSION}}': f"{z_aggression}",
        '{{B_AGGRESSION}}': f"{b_aggression}",
        '{{WAR_ZONE_COUNT}}': f"{war_zone_count}"
    }

    for key, val in replacements.items():
        html = html.replace(key, val)

    json_replacements = {
        '"{{PRICE_DIFF_DATA}}"': json.dumps(pricing['avg_diff_by_category']),
        '"{{DISC_PEN_DATA}}"': json.dumps([pricing['discount_penetration']['zepto'], pricing['discount_penetration']['blinkit']]),
        '"{{BUNDLING_Z}}"': json.dumps(pricing['bundling_split']['zepto']),
        '"{{BUNDLING_B}}"': json.dumps(pricing['bundling_split']['blinkit']),
        '"{{VAR_DATA}}"': json.dumps(pricing['high_variance_products']),
        '"{{PROMO_Z}}"': json.dumps(promos['top_promo_brands']['zepto']),
        '"{{PROMO_C}}"': json.dumps(promos['top_promo_categories']),
        '"{{HIGH_POT_DATA}}"': json.dumps(promos['high_pot_items']),
        '"{{OOS_B}}"': json.dumps(stock['brand_oos_high']['blinkit']),
        '"{{CAT_OOS}}"': json.dumps(stock['category_volatility_high']['blinkit']),
        '"{{OOS_Z_LIST}}"': json.dumps(stock['specific_oos_items']['zepto']),
        '"{{OOS_B_LIST}}"': json.dumps(stock['specific_oos_items']['blinkit']),
        '"{{STRAT_DATA}}"': json.dumps(strategy['strategy_radar']),
        '"{{LEADER_DATA}}"': json.dumps(strategy['category_leaders']),
        '"{{WAR_DATA}}"': json.dumps(strategy['active_competition']['examples']),
        # Recommendation Metrics
        '"{{REPRICING_DATA}}"': json.dumps(recommendations['repricing_candidates']),
        '"{{MARGIN_DATA}}"': json.dumps(recommendations['margin_opportunities']),
        '"{{DELIST_DATA}}"': json.dumps(recommendations['delist_candidates']),
        '"{{NEGOT_DATA}}"': json.dumps(recommendations['brand_negotiation']),
        '"{{GROWTH_DATA}}"': json.dumps(recommendations['growth_opportunities']),
        # New Executive Metrics
        '"{{TOP_INSIGHTS}}"': json.dumps(executive['top_insights']),
        '"{{BIG_RISK}}"': json.dumps(executive['biggest_risk']),
        '"{{BIG_OPP}}"': json.dumps(executive['biggest_opportunity']),
        '"{{ST_ACTIONS}}"': json.dumps(executive['actions']['short_term']),
        '"{{LT_ACTIONS}}"': json.dumps(executive['actions']['long_term']),
        '"{{SCORECARD}}"': json.dumps(executive['scorecard']),
    }

    # Also handle spaced versions just in case text editor inserted them
    json_replacements.update({
        '"{{ PRICE_DIFF_DATA }}"': json.dumps(pricing['avg_diff_by_category']),
        '"{{ DISC_PEN_DATA }}"': json.dumps([pricing['discount_penetration']['zepto'], pricing['discount_penetration']['blinkit']]),
        '"{{ BUNDLING_Z }}"': json.dumps(pricing['bundling_split']['zepto']),
        '"{{ BUNDLING_B }}"': json.dumps(pricing['bundling_split']['blinkit']),
        '"{{ VAR_DATA }}"': json.dumps(pricing['high_variance_products']),
        '"{{ PROMO_Z }}"': json.dumps(promos['top_promo_brands']['zepto']),
        '"{{ PROMO_C }}"': json.dumps(promos['top_promo_categories']),
        '"{{ HIGH_POT_DATA }}"': json.dumps(promos['high_pot_items']),
        '"{{ OOS_B }}"': json.dumps(stock['brand_oos_high']['blinkit']),
        '"{{ CAT_OOS }}"': json.dumps(stock['category_volatility_high']['blinkit']),
        '"{{ OOS_Z_LIST }}"': json.dumps(stock['specific_oos_items']['zepto']),
        '"{{ OOS_B_LIST }}"': json.dumps(stock['specific_oos_items']['blinkit']),
        '"{{ STRAT_DATA }}"': json.dumps(strategy['strategy_radar']),
        '"{{ LEADER_DATA }}"': json.dumps(strategy['category_leaders']),
        '"{{ WAR_DATA }}"': json.dumps(strategy['active_competition']['examples'])
    })

    for key, val in json_replacements.items():
        html = html.replace(key, val)
        
    print("Writing output...")
    with open(OUTPUT_FILE, 'w') as f:
        f.write(html)
    
    print(f"Comparison Dashboard generated at {OUTPUT_FILE}")

if __name__ == "__main__":
    run()
