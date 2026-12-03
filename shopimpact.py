"""
ShopImpact — Conscious Shopping Dashboard
Year 1 Python Programming Summative Assessment

A Streamlit web application for tracking personal purchase footprints,
calculating estimated CO2 impacts, exploring circular alternatives,
and earning eco badges powered by real Python Turtle graphics.
"""

import os
import json
import uuid
import math
from datetime import datetime, date
import csv
import io
import hashlib
import re

# Streamlit is needed only for the interface; pure logic can be tested independently.
try:
    import streamlit as st
except ModuleNotFoundError as exc:
    if exc.name != "streamlit":
        raise
    st = None
import matplotlib
matplotlib.use("Agg")  # Non-interactive backend for headless web servers
import matplotlib.pyplot as plt

# ---------------------------------------------------------------------------
# 1. CONSTANTS, CATEGORY MULTIPLIERS & GREENER ALTERNATIVES
# ---------------------------------------------------------------------------

# Multiplier unit definition as per assessment requirements:
# estimated CO2 impact (kg CO2e) = price (INR) * category_multiplier
MULTIPLIER_UNIT = "kg CO₂e per INR (₹)"

# Category multipliers: educational illustrative assumptions (kg CO2e / INR)
# Clearly labeled in-app as educational estimates, not certified LCA footprints.
CATEGORY_MULTIPLIERS = {
    "Electronics": 0.025,
    "Leather footwear": 0.020,
    "New clothing": 0.015,
    "Reusable household items": 0.005,
    "Second-hand clothing": 0.002,
}

# Educational category guidance and circular greener alternatives
GREENER_ALTERNATIVES = {
    "Leather footwear": [
        {
            "action": "Repair & Resole",
            "summary": "Visit a local cobbler to resole or condition leather rather than replacing shoes.",
            "impact_note": 'Repair can extend the useful life of footwear.'
        },
        {
            "action": "Buy Durable Construction",
            "summary": "Prioritize stitched welts (e.g. Goodyear welted) that can be repaired multiple times.",
            "impact_note": 'Repairable construction can reduce premature disposal.'
        },
        {
            "action": "Second-Hand & Vintage",
            "summary": "Explore certified pre-owned or vintage leather footwear.",
            "impact_note": 'Pre-owned footwear can avoid demand for new production.'
        }
    ],
    "New clothing": [
        {
            "action": "Thrift & Pre-Loved First",
            "summary": "Check thrift platforms, second-hand shops, and community clothing swaps first.",
            "impact_note": 'Second-hand clothing can reduce demand for new textiles.'
        },
        {
            "action": "Mend, Darn & Upcycle",
            "summary": "Stitch small tears, re-attach buttons, or customize faded clothes with natural dye.",
            "impact_note": 'Keeping clothing in use can reduce replacement needs.'
        },
        {
            "action": "Choose Timeless Natural Fibres",
            "summary": "Select durable linen, organic cotton, or hemp over microplastic-shedding synthetic polyester.",
            "impact_note": 'Choose durable fibres appropriate to your needs.'
        }
    ],
    "Second-hand clothing": [
        {
            "action": "Circularity in Action!",
            "summary": "You have made an exemplary circular choice by keeping existing textiles in active circulation.",
            "impact_note": 'Reuse keeps existing textiles in circulation.'
        },
        {
            "action": "Gentle Garment Care",
            "summary": "Wash at 30°C and air-dry to preserve seams and elasticity for years to come.",
            "impact_note": 'Gentle washing and air drying can reduce energy use.'
        },
        {
            "action": "Community Swap & Donate",
            "summary": "When finished with the garment, pass it on through local donation or clothing swaps.",
            "impact_note": 'Donation and swaps can keep usable clothing in circulation.'
        }
    ],
    "Electronics": [
        {
            "action": "Repair & Battery Refresh",
            "summary": "Replace the battery or damaged screen through authorized repair technicians before replacing devices.",
            "impact_note": 'Repair can extend a device’s useful life.'
        },
        {
            "action": "Certified Refurbished Tech",
            "summary": "Choose tested, certified refurbished laptops, tablets, or phones with warranty.",
            "impact_note": 'Refurbished devices can reduce demand for new materials.'
        },
        {
            "action": "Responsible E-Waste Recycling",
            "summary": "When equipment is truly unrepairable, hand it over to certified e-waste recyclers.",
            "impact_note": 'Responsible recycling can recover useful materials.'
        }
    ],
    "Reusable household items": [
        {
            "action": "Daily Habit Building",
            "summary": "Consistently carry your reusable flask, stainless steel lunchbox, and cloth grocery bags.",
            "impact_note": 'Repeated use is important to the benefits of reusable items.'
        },
        {
            "action": "Repurpose Household Containers",
            "summary": "Rinse and reuse glass jars for pantry storage and clean scraps as reusable dusters.",
            "impact_note": 'Repurposing containers can avoid unnecessary purchases.'
        },
        {
            "action": "Care for Durability",
            "summary": "Wash silicone seals and check fittings so reusables last for many years of repeated use.",
            "impact_note": 'Care helps reusable products last longer.'
        }
    ]
}

# Rotating educational conscious shopping tips
ROTATING_TIPS = [
    "Tip: Consider using what you already own before buying something new.",
    "Tip: Choose durable clothing and repair it when possible.",
    "Tip: Compare refurbished options before replacing electronics.",
    "Tip: Explore second-hand shops and community swaps.",
    "Tip: Wait before making a non-essential purchase.",
    "Tip: Carry and regularly reuse your own water bottle."
]

# Standard color palettes (Earthy Green, Soft Beige, Warm Slate)
PALETTES = {
    "earthy": {
        "primary": "#2D5A27",
        "secondary": "#5B7A54",
        "accent": "#C29D38",
        "bg_soft": "#FAF8F2",
        "card_bg": "#FFFFFF",
        "border": "#E5E0D3",
        "text": "#1E2D1E",
        "text_muted": "#5C6E5B",
        "chart_colors": ["#2D5A27", "#5B7A54", "#8FAF82", "#C29D38", "#4A7C59"]
    },
    "contrast": {
        "primary": "#0B3C11",
        "secondary": "#000000",
        "accent": "#B8860B",
        "bg_soft": "#FFFFFF",
        "card_bg": "#FFFFFF",
        "border": "#000000",
        "text": "#000000",
        "text_muted": "#222222",
        "chart_colors": ["#000000", "#1B5E20", "#0D47A1", "#B71C1C", "#E65100"]
    }
}


# ---------------------------------------------------------------------------
# 2. VALIDATION & CALCULATION FUNCTIONS
# ---------------------------------------------------------------------------

def validate_purchase_input(product, brand, price_raw, purchase_date):
    """
    Validates user input fields for a purchase entry.
    
    Rules:
    - Product name cannot be blank or whitespace only.
    - Brand cannot be blank or whitespace only.
    - Price must be a positive number (reject strings, <= 0, and extreme values).
    - Purchase date must be a valid date object not in the distant future (> 30 days).
    
    Returns (cleaned_data_dict, error_message).
    """
    # 1. Product Name Validation
    if not isinstance(product, str) or not product.strip() or len(product.strip()) > 200:
        return None, "Product name must contain 1–200 characters."
    clean_product = str(product).strip()

    # 2. Brand Validation (Compulsory requirement: reject empty or whitespace-only)
    if not isinstance(brand, str) or not brand.strip() or len(brand.strip()) > 200:
        return None, "Brand must contain 1–200 characters; use Generic/Unbranded if needed."
    clean_brand = str(brand).strip()

    # 3. Price Validation
    if price_raw is None or isinstance(price_raw, bool):
        return None, "Price in Indian Rupees (₹) is required."
    try:
        price_val = float(price_raw)
    except (ValueError, TypeError, OverflowError):
        return None, "Price must be a valid numeric amount (digits only)."

    if math.isnan(price_val) or math.isinf(price_val):
        return None, "Price must be a valid real number."

    if price_val < 0.01:
        return None, "Price must be greater than zero. Enter a positive amount in INR."

    if price_val > 10_000_000:
        return None, "Price exceeds software safeguard limit (₹10,000,000). Please enter a realistic consumer purchase price."

    # 4. Date Validation
    if not isinstance(purchase_date, (date, datetime)):
        return None, "Invalid purchase date format."

    today = date.today()
    if isinstance(purchase_date, datetime):
        purchase_date = purchase_date.date()

    # Disallow dates more than 30 days in future to maintain realistic tracking
    if (purchase_date - today).days > 30:
        return None, "Purchase date cannot be in the distant future. Please enter a current or historical purchase date."

    return {
        "product": clean_product,
        "brand": clean_brand,
        "price": round(price_val, 2),
        "date": purchase_date.strftime("%Y-%m-%d")
    }, None


def calculate_co2_impact(price, category):
    """
    Calculates estimated CO2 emissions using the compulsory assessment formula:
    estimated CO2 impact = price * product-category multiplier
    
    Calculates accurately using full floating-point precision; rounding is
    applied only when rendering for user display.
    """
    multiplier = CATEGORY_MULTIPLIERS[category]
    return float(price) * float(multiplier)


def generate_unique_purchase_id():
    """Generates a clean, unique human-readable purchase ID (e.g. 'IMP-4F8A2B')."""
    return f"IMP-{uuid.uuid4().hex.upper()}"


# ---------------------------------------------------------------------------
# 3. DATA FILTERING & DASHBOARD STATISTICS FUNCTIONS
# ---------------------------------------------------------------------------

def filter_purchases_by_month(purchases, selected_year, selected_month):
    """
    Filters a list of purchase dictionaries by year and month.
    Handles dates across different years correctly.
    If selected_year or selected_month is None or 'All', returns all purchases.
    """
    if not purchases:
        return []

    filtered = []
    for item in purchases:
        try:
            item_dt = datetime.strptime(item["date"], "%Y-%m-%d")
        except (ValueError, KeyError):
            continue

        year_match = (selected_year in (None, "All")) or (item_dt.year == int(selected_year))
        month_match = (selected_month in (None, "All")) or (item_dt.month == int(selected_month))

        if year_match and month_match:
            filtered.append(item)

    # Sort descending by date (most recent first)
    filtered.sort(key=lambda x: x["date"], reverse=True)
    return filtered


def compute_statistics(purchases):
    """
    Computes summary totals and category breakdowns from a list of purchases.
    Returns:
    - total_spend (INR)
    - total_co2 (kg CO2e)
    - total_count (int)
    - category_spending (dict: category -> float)
    - category_impact (dict: category -> float)
    - category_counts (dict: category -> int)
    """
    if not purchases:
        return {
            "total_spend": 0.0,
            "total_co2": 0.0,
            "total_count": 0,
            "category_spending": {cat: 0.0 for cat in CATEGORY_MULTIPLIERS},
            "category_impact": {cat: 0.0 for cat in CATEGORY_MULTIPLIERS},
            "category_counts": {cat: 0 for cat in CATEGORY_MULTIPLIERS},
        }

    total_spend = 0.0
    total_co2 = 0.0
    cat_spend = {cat: 0.0 for cat in CATEGORY_MULTIPLIERS}
    cat_impact = {cat: 0.0 for cat in CATEGORY_MULTIPLIERS}
    cat_counts = {cat: 0 for cat in CATEGORY_MULTIPLIERS}

    for p in purchases:
        p_price = float(p.get("price", 0.0))
        p_co2 = float(p.get("co2_impact", 0.0))
        p_cat = p.get("category", "Reusable household items")

        total_spend += p_price
        total_co2 += p_co2

        if p_cat in cat_spend:
            cat_spend[p_cat] += p_price
            cat_impact[p_cat] += p_co2
            cat_counts[p_cat] += 1
        else:
            cat_spend[p_cat] = p_price
            cat_impact[p_cat] = p_co2
            cat_counts[p_cat] = 1

    return {
        "total_spend": total_spend,
        "total_co2": total_co2,
        "total_count": len(purchases),
        "category_spending": cat_spend,
        "category_impact": cat_impact,
        "category_counts": cat_counts,
    }


# ---------------------------------------------------------------------------
# 4. BADGES & REWARDS LOGIC
# ---------------------------------------------------------------------------

def evaluate_badges(all_purchases, monthly_purchases, monthly_stats):
    """
    Evaluates sustainability badges based on recorded purchases.
    Rule: Never awards a badge just because the purchase history is empty.
    
    Defined Badges:
    1. 'Conscious Starter': Logged at least 1 purchase with carbon awareness.
    2. 'Eco Saver': Recorded at least 2 second-hand or reusable purchases.
    3. 'Low Impact Shopper': Monthly estimated impact under 25.0 kg CO2e (with at least 2 purchases).
    4. 'Circular Champion': Recorded at least 3 purchases in circular categories (second-hand or reusables).
    5. 'Mindful Explorer': Recorded purchases across at least 3 different categories.
    """
    total_recorded = len(all_purchases)
    monthly_count = len(monthly_purchases)
    monthly_co2 = monthly_stats["total_co2"]

    # Count circular choices across all history
    circular_count = sum(
        1 for p in all_purchases
        if p.get("category") in ("Second-hand clothing", "Reusable household items")
    )

    # Count distinct categories explored
    unique_categories = len(set(p.get("category") for p in all_purchases if p.get("category")))

    badges = [
        {
            "id": "starter",
            "name": "Conscious Starter",
            "icon": "🌱",
            "description": "Log your first purchase and begin monitoring your carbon impact.",
            "rule": "Record at least 1 purchase in your dashboard.",
            "unlocked": total_recorded >= 1,
            "progress_current": min(total_recorded, 1),
            "progress_target": 1,
            "progress_text": f"{min(total_recorded, 1)} / 1 purchase logged"
        },
        {
            "id": "eco_saver",
            "name": "Eco Saver",
            "icon": "🌿",
            "description": "Choose lower-impact items by recording second-hand or reusable purchases.",
            "rule": "Log 2 or more purchases in 'Second-hand clothing' or 'Reusable household items'.",
            "unlocked": circular_count >= 2,
            "progress_current": min(circular_count, 2),
            "progress_target": 2,
            "progress_text": f"{min(circular_count, 2)} / 2 circular items logged"
        },
        {
            "id": "low_impact",
            "name": "Low Impact Shopper",
            "icon": "⚖️",
            "description": "Keep your monthly estimated carbon footprint under 25.0 kg CO₂e.",
            "rule": "Monthly CO₂e < 25.0 kg with at least 2 purchases logged for that month.",
            "unlocked": (monthly_count >= 2) and (monthly_co2 < 25.0),
            "progress_current": 1 if ((monthly_count >= 2) and (monthly_co2 < 25.0)) else 0,
            "progress_target": 1,
            "progress_text": (
                f"Evaluated month: {monthly_co2:.2f} kg CO₂e ({monthly_count} items)"
                if monthly_count > 0 else "Need at least 2 items in selected month"
            )
        },
        {
            "id": "circular_champion",
            "name": "Circular Champion",
            "icon": "🔄",
            "description": "Demonstrate an ongoing commitment to circular and reusable lifestyle choices.",
            "rule": "Log 3 or more circular purchases across your shopping history.",
            "unlocked": circular_count >= 3,
            "progress_current": min(circular_count, 3),
            "progress_target": 3,
            "progress_text": f"{min(circular_count, 3)} / 3 circular items logged"
        },
        {
            "id": "mindful_explorer",
            "name": "Mindful Explorer",
            "icon": "🧭",
            "description": "Track spending across diverse categories to evaluate personal consumption patterns.",
            "rule": "Record items in at least 3 distinct product categories.",
            "unlocked": unique_categories >= 3,
            "progress_current": min(unique_categories, 3),
            "progress_target": 3,
            "progress_text": f"{min(unique_categories, 3)} / 3 categories tracked"
        }
    ]

    return badges


# ---------------------------------------------------------------------------
# 5. JSON IMPORT / EXPORT & CSV REPORT GENERATORS
# ---------------------------------------------------------------------------

def export_purchases_to_json(purchases):
    """
    Serializes purchases into a formatted JSON string with backup metadata.
    """
    payload = {
        "app": "ShopImpact — Conscious Shopping Dashboard",
        "schema_version": "1.0",
        "exported_at": datetime.now().isoformat(),
        "record_count": len(purchases),
        "purchases": purchases
    }
    return json.dumps(payload, indent=2)


def import_purchases_from_json(content):
    """Validate all records before returning a new independent list."""
    try:
        if not isinstance(content, (str, bytes)) or len(content) > 2_000_000:
            raise ValueError("Backup must be JSON and no larger than 2 MB.")
        if isinstance(content, bytes):
            content = content.decode("utf-8-sig")
        if len(content.encode("utf-8")) > 2_000_000:
            raise ValueError("Backup exceeds 2 MB.")
        data = json.loads(content)
        legacy = isinstance(data, list)
        if legacy:
            records = data
        elif isinstance(data, dict) and isinstance(data.get("purchases"), list):
            if data.get("schema_version", "1.0") != "1.0":
                raise ValueError("Unsupported backup version.")
            records = data["purchases"]
            if "record_count" in data and data["record_count"] != len(records):
                raise ValueError("Backup record count does not match.")
        else:
            raise ValueError("Expected a purchases list or a ShopImpact backup object.")
        restored, ids = [], set()
        for index, item in enumerate(records, 1):
            try:
                if not isinstance(item, dict):
                    raise ValueError("Record must be an object.")
                category = item["category"]
                if not isinstance(category, str) or category not in CATEGORY_MULTIPLIERS:
                    raise ValueError("Unknown category.")
                if type(item["price"]) not in (int, float):
                    raise ValueError("Price must be a JSON number.")
                dt = date.fromisoformat(item["date"])
                if dt.isoformat() != item["date"]:
                    raise ValueError("Date must be YYYY-MM-DD.")
                clean, err = validate_purchase_input(item["product"], item["brand"], item["price"], dt)
                if err:
                    raise ValueError(err)
                if legacy and "id" not in item:
                    # Stable identity for repeated imports; index preserves identical records.
                    identity = json.dumps([index, clean, category], sort_keys=True)
                    uid = "LEG-" + hashlib.sha256(identity.encode()).hexdigest()[:32]
                else:
                    uid = item["id"]
                if not isinstance(uid, str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,100}", uid):
                    raise ValueError("Invalid purchase ID.")
                if uid in ids:
                    raise ValueError(f"Duplicate purchase ID: {uid}")
                ids.add(uid)
                restored.append(dict(clean, id=uid, category=category,
                    co2_impact=calculate_co2_impact(clean["price"], category),
                    created_at=item.get("created_at") if isinstance(item.get("created_at"), str) else ""))
            except (ValueError, KeyError, TypeError, OverflowError) as exc:
                raise ValueError(f"Record {index}: {exc}") from exc
        return restored, None
    except (ValueError, UnicodeError, RecursionError, OverflowError) as exc:
        return None, f"Invalid backup: {exc}"


def merge_purchases(existing, incoming):
    """Return an atomic merge; conflicting IDs must be resolved explicitly."""
    merged = {p["id"]: p for p in existing}
    fields = ("product", "brand", "category", "price", "date")
    for item in incoming:
        old = merged.get(item["id"])
        if old is not None and any(old[k] != item[k] for k in fields):
            return None, f"Merge conflict for ID {item['id']}. No records changed. Edit the backup or use Replace All deliberately."
        if old is None:
            merged[item["id"]] = item
    return list(merged.values()), None


def restore_history(existing, content, mode, confirmed=False):
    incoming, error = import_purchases_from_json(content)
    if error:
        return None, error
    if mode == "merge":
        return merge_purchases(existing, incoming)
    if existing and not incoming and not confirmed:
        return None, "Confirm replacing your history with an empty backup first."
    return incoming, None


def generate_csv_report(purchases, selected_year, selected_month):
    def safe_text(value):
        value = str(value)
        return "'" + value if value.lstrip().startswith(("=", "+", "-", "@")) or value.startswith(("\t", "\r", "\n")) else value
    output = io.StringIO(newline="")
    writer = csv.writer(output)
    writer.writerow(["Purchase ID", "Date", "Product Name", "Brand", "Category", "Price (INR)", "Multiplier (kg CO2e/INR)", "Estimated CO2 Impact (kg CO2e)"])
    for p in purchases:
        writer.writerow([safe_text(p[k]) for k in ("id", "date", "product", "brand", "category")] + [f"{p['price']:.2f}", CATEGORY_MULTIPLIERS[p['category']], f"{p['co2_impact']:.2f}"])
    return output.getvalue()


def resolve_purchase(purchases, uid):
    return next((p for p in purchases if p["id"] == uid), None)


def load_turtle_vector_art():
    """Load the PNG exported from standard Turtle at build time."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "turtle_eco_leaf.png")
    return path if os.path.isfile(path) else None


# ---------------------------------------------------------------------------
# 7. MATPLOTLIB CHART GENERATOR
# ---------------------------------------------------------------------------

def generate_dashboard_charts(stats, palette):
    """
    Renders styled Matplotlib breakdown charts for category spending and CO2 impact.
    Uses non-interactive Agg backend to ensure zero desktop window popups.
    """
    cat_spend = stats["category_spending"]
    cat_impact = stats["category_impact"]

    # Filter out categories with zero value for clean visual presentation
    active_spend = {k: v for k, v in cat_spend.items() if v > 0}
    active_impact = {k: v for k, v in cat_impact.items() if v > 0}

    # If all categories are zero, render a gentle illustrative guide
    if not active_spend:
        fig, ax = plt.subplots(figsize=(6, 2.5), facecolor=palette["card_bg"])
        ax.set_facecolor(palette["bg_soft"])
        ax.text(
            0.5, 0.5, "No purchase data recorded for this period.\nLog a purchase above to generate visual breakdowns.",
            ha="center", va="center", color=palette["text_muted"], fontsize=11, fontweight="medium"
        )
        ax.axis("off")
        fig.tight_layout()
        return fig, None

    # Chart 1: Spending Breakdown (Horizontal Bar)
    fig1, ax1 = plt.subplots(figsize=(6.5, 3.2), facecolor=palette["card_bg"])
    ax1.set_facecolor(palette["bg_soft"])

    categories = list(active_spend.keys())
    values = [active_spend[c] for c in categories]
    colors = palette["chart_colors"][:len(categories)]

    bars1 = ax1.barh(categories, values, color=colors, edgecolor=palette["border"], height=0.55)
    ax1.set_title("Spending Breakdown by Category (INR)", fontsize=11, fontweight="bold", color=palette["text"], pad=10)
    ax1.set_xlabel("Spending (₹)", fontsize=9, color=palette["text_muted"])
    ax1.tick_params(colors=palette["text"], labelsize=9)
    ax1.grid(axis="x", linestyle="--", alpha=0.4, color=palette["border"])

    # Add numeric labels at bar ends
    for bar in bars1:
        w = bar.get_width()
        ax1.text(w + (max(values)*0.02), bar.get_y() + bar.get_height()/2, f"₹{w:,.0f}",
                 va="center", ha="left", fontsize=8.5, color=palette["text"], fontweight="semibold")

    # Leave room for bar text
    ax1.set_xlim(0, max(values) * 1.25)
    for spine in ax1.spines.values():
        spine.set_color(palette["border"])
    fig1.tight_layout()

    # Chart 2: Estimated CO2 Impact Breakdown (Bar Chart)
    fig2, ax2 = plt.subplots(figsize=(6.5, 3.2), facecolor=palette["card_bg"])
    ax2.set_facecolor(palette["bg_soft"])

    impact_cats = list(active_impact.keys())
    impact_vals = [active_impact[c] for c in impact_cats]
    colors2 = palette["chart_colors"][:len(impact_cats)]

    bars2 = ax2.bar(impact_cats, impact_vals, color=colors2, edgecolor=palette["border"], width=0.5)
    ax2.set_title("Estimated CO₂ Impact Breakdown (kg CO₂e)", fontsize=11, fontweight="bold", color=palette["text"], pad=10)
    ax2.set_ylabel("Impact (kg CO₂e)", fontsize=9, color=palette["text_muted"])
    ax2.tick_params(axis="x", labelrotation=20, labelsize=8.5, colors=palette["text"])
    ax2.tick_params(axis="y", labelsize=8.5, colors=palette["text"])
    ax2.grid(axis="y", linestyle="--", alpha=0.4, color=palette["border"])

    for bar in bars2:
        h = bar.get_height()
        ax2.text(bar.get_x() + bar.get_width()/2, h + (max(impact_vals)*0.03), f"{h:.2f} kg",
                 ha="center", va="bottom", fontsize=8.5, color=palette["text"], fontweight="semibold")

    ax2.set_ylim(0, max(impact_vals) * 1.25)
    for spine in ax2.spines.values():
        spine.set_color(palette["border"])
    fig2.tight_layout()

    return fig1, fig2


# ---------------------------------------------------------------------------
# 8. SESSION STATE INITIALIZATION & ISOLATION
# ---------------------------------------------------------------------------

def init_session_state():
    """
    Initializes isolated in-memory session state for each browser visitor.
    Ensures no cross-user data leakage.
    """
    if "purchases" not in st.session_state:
        # Default user history starts empty (satisfies verification constraint:
        # 'Do not add fictional test purchases to the app's default user history')
        st.session_state.purchases = []

    if "last_added_item" not in st.session_state:
        st.session_state.last_added_item = None

    if "feedback_msg" not in st.session_state:
        st.session_state.feedback_msg = None

    if "feedback_type" not in st.session_state:
        st.session_state.feedback_type = "info"


    if "editing_purchase_id" not in st.session_state:
        st.session_state.editing_purchase_id = None

    if "high_contrast" not in st.session_state:
        st.session_state.high_contrast = False

    if "tip_index" not in st.session_state:
        st.session_state.tip_index = 0


# ---------------------------------------------------------------------------
# 9. MAIN STREAMLIT UI APPLICATION
# ---------------------------------------------------------------------------

def main():
    # Configure Streamlit page layout and appearance
    st.set_page_config(
        page_title="ShopImpact — Conscious Shopping Dashboard",
        page_icon="🌿",
        layout="wide",
        initial_sidebar_state="expanded"
    )

    init_session_state()

    # Determine active styling palette (Earthy vs High Contrast)
    palette_key = "contrast" if st.session_state.high_contrast else "earthy"
    pal = PALETTES[palette_key]

    # Custom CSS for polished earthy aesthetic, accessible contrast, and clean layout
    st.markdown(f"""
    <style>
      [data-testid="stAppViewContainer"] {{ background-color: {pal["bg_soft"]}; color: {pal["text"]}; }}
      .block-container {{
          padding-top: 1.8rem;
          padding-bottom: 3.5rem;
          max-width: 1250px;
      }}
      .app-header {{
          background: linear-gradient(135deg, {pal["primary"]} 0%, {pal["secondary"]} 100%);
          color: white;
          padding: 1.8rem 2.2rem;
          border-radius: 12px;
          margin-bottom: 1.5rem;
          box-shadow: 0 4px 12px rgba(0,0,0,0.08);
      }}
      .app-header h1 {{
          color: white !important;
          margin: 0;
          font-size: 2.1rem;
          font-weight: 700;
          letter-spacing: -0.5px;
      }}
      .app-header p {{
          color: #E8F0E6 !important;
          margin: 0.35rem 0 0 0;
          font-size: 1.05rem;
      }}
      .metric-card {{
          background-color: {pal["card_bg"]};
          border: 1px solid {pal["border"]};
          border-radius: 10px;
          padding: 1.2rem;
          text-align: center;
          box-shadow: 0 2px 6px rgba(0,0,0,0.04);
      }}
      .metric-label {{
          font-size: 0.82rem;
          font-weight: 600;
          color: {pal["text_muted"]};
          text-transform: uppercase;
          letter-spacing: 0.8px;
          margin-bottom: 0.25rem;
      }}
      .metric-value {{
          font-size: clamp(1rem, 2.2vw, 1.75rem);
          overflow-wrap: anywhere;
          font-weight: 700;
          color: {pal["primary"]};
      }}
      .metric-sub {{
          font-size: 0.8rem;
          color: {pal["text_muted"]};
          margin-top: 0.2rem;
      }}
      .badge-box {{
          border: 1px solid {pal["border"]};
          border-radius: 10px;
          padding: 1rem 1.1rem;
          margin-bottom: 0.85rem;
          background-color: {pal["card_bg"]};
          color: {pal["text"]};
      }}
      .badge-unlocked {{
          border-left: 5px solid {pal["primary"]};
          background-color: {pal["bg_soft"]};
      }}
      .badge-locked {{
          border-left: 5px solid #C4C4C4;
          opacity: 1;
      }}
      .eco-tip-banner {{
          background-color: {pal["bg_soft"]};
          border: 1px solid {pal["border"]};
          border-left: 4px solid {pal["accent"]};
          padding: 0.85rem 1.2rem;
          border-radius: 8px;
          margin-bottom: 1.2rem;
          font-size: 0.95rem;
          color: {pal["text"]};
      }}
      .section-title {{
          color: {pal["primary"]};
          font-size: 1.35rem;
          font-weight: 700;
          margin-top: 0.8rem;
          margin-bottom: 0.8rem;
          border-bottom: 2px solid {pal["border"]};
          padding-bottom: 0.35rem;
      }}
    </style>
    """, unsafe_allow_html=True)

    # -----------------------------------------------------------------------
    # HEADER & ROTATING TIP BANNER
    # -----------------------------------------------------------------------
    st.markdown("""
    <div class="app-header">
      <h1>ShopImpact — Conscious Shopping Dashboard</h1>
      <p>Track personal purchases, calculate estimated CO₂ footprints, and cultivate mindful, circular buying habits.</p>
    </div>
    """, unsafe_allow_html=True)

    # Rotating Tip Banner
    current_tip = ROTATING_TIPS[st.session_state.tip_index % len(ROTATING_TIPS)]
    col_tip, col_next_tip = st.columns([5, 1])
    with col_tip:
        st.markdown(f'<div class="eco-tip-banner">💡 <b>Sustainability Wisdom:</b> {current_tip}</div>', unsafe_allow_html=True)
    with col_next_tip:
        if st.button("Next Tip 🔄", width="stretch"):
            st.session_state.tip_index += 1
            st.rerun()

    # -----------------------------------------------------------------------
    # SIDEBAR CONTROLS: BACKUP, STORAGE EXPLANATION & ACCESSIBILITY
    # -----------------------------------------------------------------------
    with st.sidebar:
        st.subheader("⚙️ Settings & Storage")
        
        # High-Contrast Accessibility Toggle
        high_contrast_val = st.toggle("High Contrast Mode (A11y)", value=st.session_state.high_contrast)
        if high_contrast_val != st.session_state.high_contrast:
            st.session_state.high_contrast = high_contrast_val
            st.rerun()

        st.markdown("---")
        st.subheader("💾 Backup & Data Privacy")
        
        # In-App Storage Architecture Explanation (Compulsory requirement)
        st.info(
            "**Storage Behaviour:**\n\n"
            "ShopImpact maintains your purchase records in your server-side session memory (`st.session_state`). "
            "Records are scoped to your active Streamlit session; this is not permanent storage. To preserve your records permanently across browser restarts or devices, "
            "use the JSON Backup & Restore buttons below."
        )

        # JSON Export Button
        json_export_str = export_purchases_to_json(st.session_state.purchases)
        st.download_button(
            label="📥 Download JSON Backup",
            data=json_export_str,
            file_name=f"shopimpact_backup_{date.today().strftime('%Y%m%d')}.json",
            mime="application/json",
            width="stretch"
        )

        # JSON Import Uploader
        uploaded_backup = st.file_uploader("📤 Restore from JSON Backup", type=["json"])
        if uploaded_backup is not None:
            confirmed = st.checkbox("Confirm empty backup replacement (clears history)")
            col_imp1, col_imp2 = st.columns(2)
            replace = col_imp1.button("Replace All", width="stretch", type="primary")
            merge = col_imp2.button("Merge Records", width="stretch")
            if replace or merge:
                result, err = restore_history(st.session_state.purchases, uploaded_backup.getvalue(),
                                              "replace" if replace else "merge", confirmed)
                if err:
                    st.error(err)
                else:
                    st.session_state.purchases = result
                    st.session_state.last_added_item = None
                    st.session_state.feedback_msg = f"Backup applied. {len(result)} purchases in history."
                    st.session_state.feedback_type = "success"
                    st.rerun()

        st.markdown("---")
        # Educational Methodology & Multipliers Reference
        st.subheader("📚 Multipliers Reference")
        st.markdown(f"**Unit:** {MULTIPLIER_UNIT}")
        for cat, mult in CATEGORY_MULTIPLIERS.items():
            st.markdown(f"- **{cat}:** `{mult:.3f}` kg CO₂e / ₹")
        st.caption(
            "Note: These are simplified illustrative assumptions for educational exploration, "
            "not certified lifecycle product carbon footprints. Real impacts vary with materials, "
            "production grids, and logistics."
        )

    # Display any active feedback message from previous interaction
    if st.session_state.feedback_msg:
        if st.session_state.feedback_type == "success":
            st.success(st.session_state.feedback_msg)
        elif st.session_state.feedback_type == "error":
            st.error(st.session_state.feedback_msg)
        else:
            st.info(st.session_state.feedback_msg)
        # Clear feedback message after rendering once
        st.session_state.feedback_msg = None

    # -----------------------------------------------------------------------
    # COMPULSORY FEATURE 1: PURCHASE ENTRY FORM
    # -----------------------------------------------------------------------
    st.markdown('<div class="section-title">🛒 1. Record a Purchase</div>', unsafe_allow_html=True)

    with st.form(key="purchase_entry_form", clear_on_submit=False):
        c1, c2, c3, c4 = st.columns([2.5, 2, 1.8, 1.7])
        with c1:
            prod_input = st.text_input("Product Name *", placeholder="e.g. Organic Cotton Tee, Running Shoes")
        with c2:
            brand_input = st.text_input("Brand *", placeholder="e.g. FabIndia, Generic, Decathlon")
        with c3:
            cat_input = st.selectbox("Product Category *", options=list(CATEGORY_MULTIPLIERS.keys()))
        with c4:
            price_input = st.number_input("Price (INR ₹) *", min_value=0.0, step=50.0, format="%.2f")

        allow_identical = st.checkbox("Allow an identical purchase (intentional repeat)")
        c_date, c_submit = st.columns([2.5, 1.5])
        with c_date:
            date_input = st.date_input("Purchase Date *", value=date.today())
        with c_submit:
            st.write("")  # Alignment spacing
            st.write("")
            submit_purchase = st.form_submit_button("Record Purchase Entry", width="stretch", type="primary")

    # Form Submission Handler with Duplicate-Rerun Prevention
    if submit_purchase:
        # Form submission is a one-shot event; ordinary reruns never enter this block.
        duplicate = any(p["product"] == prod_input.strip() and p["brand"] == brand_input.strip()
                        and p["price"] == round(price_input, 2) and p["category"] == cat_input
                        and p["date"] == date_input.isoformat() for p in st.session_state.purchases)
        if duplicate and not allow_identical:
            st.warning("An identical purchase exists. Tick Allow an identical purchase to record another.")
        else:
            cleaned, error_msg = validate_purchase_input(prod_input, brand_input, price_input, date_input)
            if error_msg:
                st.error(f"Entry Rejected: {error_msg}")
            else:
                impact = calculate_co2_impact(cleaned["price"], cat_input)
                new_purchase = {
                    "id": generate_unique_purchase_id(),
                    "product": cleaned["product"],
                    "brand": cleaned["brand"],
                    "category": cat_input,
                    "price": cleaned["price"],
                    "date": cleaned["date"],
                    "co2_impact": impact,
                    "created_at": datetime.now().isoformat()
                }
                st.session_state.purchases.append(new_purchase)
                st.session_state.last_added_item = new_purchase["id"]
                st.session_state.feedback_msg = (
                    f"✓ Recorded: '{cleaned['product']}' by {cleaned['brand']} (₹{cleaned['price']:,.2f}). "
                    f"Estimated Impact: {impact:.2f} kg CO₂e."
                )
                st.session_state.feedback_type = "success"
                st.rerun()

    # -----------------------------------------------------------------------
    # COMPULSORY FEATURE 5: GREENER ALTERNATIVES (Shown after entry & on demand)
    # -----------------------------------------------------------------------
    last = resolve_purchase(st.session_state.purchases, st.session_state.last_added_item)
    if last:
        with st.expander(f"🌿 Greener Alternatives for: {last['product']} ({last['category']})", expanded=True):
            st.text(
                f"You recently logged: {last['product']} by {last['brand']} "
                f"(₹{last['price']:,.2f} • {last['co2_impact']:.2f} kg CO₂e). "
                f"Consider these circular habits for your next purchasing decision:"
            )
            alternatives = GREENER_ALTERNATIVES.get(last['category'], [])
            alt_cols = st.columns(len(alternatives))
            for i, alt in enumerate(alternatives):
                with alt_cols[i]:
                    st.markdown(f"#### {alt['action']}")
                    st.write(alt['summary'])
                    st.caption(f"🌱 *Impact note:* {alt['impact_note']}")
            st.caption(
                "Conscious shopping encourages repairing, reusing, and buying second-hand "
                "before purchasing new items. We do not make unverified claims about individual brand ethics."
            )

    # -----------------------------------------------------------------------
    # COMPULSORY FEATURE 4: LIVE MONTHLY DASHBOARD
    # -----------------------------------------------------------------------
    st.markdown('<div class="section-title">📊 2. Live Monthly Dashboard</div>', unsafe_allow_html=True)

    # Determine unique available years and months from purchase history
    available_years = set()
    current_year = date.today().year
    current_month = date.today().month
    available_years.add(current_year)

    for p in st.session_state.purchases:
        try:
            dt = datetime.strptime(p["date"], "%Y-%m-%d")
            available_years.add(dt.year)
        except ValueError:
            pass

    year_options = sorted(list(available_years), reverse=True)
    month_names = {
        1: "January", 2: "February", 3: "March", 4: "April",
        5: "May", 6: "June", 7: "July", 8: "August",
        9: "September", 10: "October", 11: "November", 12: "December"
    }

    # Month and Year Selector Controls
    col_sel_y, col_sel_m, col_filter_info = st.columns([1.5, 2, 3.5])
    with col_sel_y:
        selected_year = st.selectbox("Select Year", options=year_options, index=0)
    with col_sel_m:
        month_choices = ["All Months"] + [f"{m:02d} — {month_names[m]}" for m in range(1, 13)]
        # Default to current month index
        selected_month_str = st.selectbox("Select Month", options=month_choices, index=current_month)

    # Parse selected month
    if selected_month_str == "All Months":
        filter_month = "All"
        month_label = f"All of {selected_year}"
    else:
        filter_month = int(selected_month_str.split(" ")[0])
        month_label = f"{month_names[filter_month]} {selected_year}"

    with col_filter_info:
        st.write("")
        st.write("")
        st.caption(f"Showing purchases recorded for: **{month_label}**")

    # Filter purchases by selected Year and Month
    filtered_purchases = filter_purchases_by_month(st.session_state.purchases, selected_year, filter_month)
    stats = compute_statistics(filtered_purchases)

    # Dashboard Metric KPI Cards
    m1, m2, m3, m4 = st.columns(4)
    with m1:
        st.markdown(f"""
        <div class="metric-card">
          <div class="metric-label">Total Spending</div>
          <div class="metric-value">₹{stats["total_spend"]:,.2f}</div>
          <div class="metric-sub">{stats["total_count"]} items recorded</div>
        </div>
        """, unsafe_allow_html=True)
    with m2:
        st.markdown(f"""
        <div class="metric-card">
          <div class="metric-label">Estimated CO₂ Footprint</div>
          <div class="metric-value">{stats["total_co2"]:.2f} <span style="font-size:1.1rem;">kg</span></div>
          <div class="metric-sub">{stats["total_co2"]*1000:,.0f} grams CO₂e</div>
        </div>
        """, unsafe_allow_html=True)
    with m3:
        avg_spend = stats["total_spend"] / stats["total_count"] if stats["total_count"] > 0 else 0.0
        st.markdown(f"""
        <div class="metric-card">
          <div class="metric-label">Average Item Price</div>
          <div class="metric-value">₹{avg_spend:,.2f}</div>
          <div class="metric-sub">Per recorded purchase</div>
        </div>
        """, unsafe_allow_html=True)
    with m4:
        avg_co2 = stats["total_co2"] / stats["total_count"] if stats["total_count"] > 0 else 0.0
        st.markdown(f"""
        <div class="metric-card">
          <div class="metric-label">Average CO₂ / Item</div>
          <div class="metric-value">{avg_co2:.2f} <span style="font-size:1.1rem;">kg</span></div>
          <div class="metric-sub">Carbon intensity per item</div>
        </div>
        """, unsafe_allow_html=True)

    # Visual Charts & Breakdown Section
    st.write("")
    chart_col1, chart_col2 = st.columns(2)
    fig1, fig2 = generate_dashboard_charts(stats, pal)

    with chart_col1:
        st.pyplot(fig1, width="stretch")
        plt.close(fig1)
    with chart_col2:
        if fig2 is not None:
            st.pyplot(fig2, width="stretch")
            plt.close(fig2)
        else:
            # Secondary explanatory banner when no data
            st.info("Log items in 'Leather footwear', 'Electronics', or 'New clothing' to compare category carbon impacts.")

    # -----------------------------------------------------------------------
    # COMPULSORY FEATURES 6 & 7: BADGES & ACTUAL PYTHON TURTLE GRAPHICS
    # -----------------------------------------------------------------------
    st.markdown('<div class="section-title">🏆 3. Sustainability Badges & Turtle Reward Artwork</div>', unsafe_allow_html=True)

    badge_month = filter_month
    if filter_month == "All":
        badge_month = st.selectbox("Month for Low Impact Shopper badge", list(month_names),
                                   index=current_month - 1, format_func=lambda m: month_names[m])
    badge_records = filter_purchases_by_month(st.session_state.purchases, selected_year, badge_month)
    st.caption(f"Monthly badge evaluated for {month_names[badge_month]} {selected_year}; other badges use all history.")
    badges = evaluate_badges(st.session_state.purchases, badge_records, compute_statistics(badge_records))
    has_eco_saver = any(b["id"] == "eco_saver" and b["unlocked"] for b in badges)

    b_col_list, b_col_art = st.columns([3, 2])

    with b_col_list:
        st.markdown("#### Progress & Requirements")
        for b in badges:
            status_class = "badge-unlocked" if b["unlocked"] else "badge-locked"
            status_tag = "✅ UNLOCKED" if b["unlocked"] else "🔒 LOCKED"
            st.markdown(f"""
            <div class="badge-box {status_class}">
              <div style="display:flex; justify-content:space-between; align-items:center;">
                <span style="font-size:1.15rem; font-weight:700;">{b["icon"]} {b["name"]}</span>
                <span style="font-size:0.8rem; font-weight:700; color:{pal["primary"]};">{status_tag}</span>
              </div>
              <p style="margin:0.35rem 0 0.2rem 0; font-size:0.92rem;">{b["description"]}</p>
              <div style="font-size:0.8rem; color:{pal["text_muted"]};"><b>Rule:</b> {b["rule"]}</div>
              <div style="font-size:0.8rem; color:{pal["primary"]}; margin-top:0.25rem;"><b>Status:</b> {b["progress_text"]}</div>
            </div>
            """, unsafe_allow_html=True)

    with b_col_art:
        st.markdown("#### Actual Python Turtle Graphics Artwork")
        
        if has_eco_saver:
            artwork = load_turtle_vector_art()
            if artwork:
                st.image(artwork, caption="Eco Saver — artwork exported from standard Python Turtle", width=340)
            else:
                st.warning("Eco Saver unlocked, but artwork is missing. Run the Turtle generator to restore it.")
            st.success("Eco Saver unlocked: 2 or more second-hand or reusable purchases.")
        else:
            st.markdown(
                f'<div style="text-align:center; padding:2rem 1rem; border:2px dashed {pal["border"]}; border-radius:10px; background-color:{pal["bg_soft"]};">'
                f'<div style="font-size:2.5rem; margin-bottom:0.5rem;">🔒</div>'
                f'<h4 style="color:{pal["text"]}; margin-bottom:0.3rem;">Turtle Artwork Locked</h4>'
                f'<p style="font-size:0.88rem; color:{pal["text_muted"]}; margin:0;">'
                f'Unlock the <b>Eco Saver</b> badge by recording 2 second-hand or reusable purchases to reveal the real Python Turtle Eco Leaf drawing!'
                f'</p>'
                f'</div>',
                unsafe_allow_html=True
            )

        with st.expander("Developer notes: Python Turtle artwork"):
            st.write("The included PNG is exported from the standard Python Turtle Tk canvas during a desktop or virtual-display build. The hosted app displays that asset without opening a GUI. Run python generate_turtle_art.py --gui to demonstrate the drawing locally.")

    # -----------------------------------------------------------------------
    # COMPULSORY FEATURE 1 & 4: PURCHASE HISTORY, EDITING & DELETING
    # -----------------------------------------------------------------------
    st.markdown('<div class="section-title">📋 4. Purchase History & Management</div>', unsafe_allow_html=True)

    if not filtered_purchases:
        st.info(f"No purchase records found for {month_label}. Use the form above to add your first conscious purchase!")
    else:
        # History Table Display
        history_table_data = []
        for p in filtered_purchases:
            history_table_data.append({
                "ID": p["id"],
                "Date": p["date"],
                "Product": p["product"],
                "Brand": p["brand"],
                "Category": p["category"],
                "Price (₹)": f"₹{p['price']:,.2f}",
                "Estimated CO₂": f"{p['co2_impact']:.2f} kg CO₂e"
            })
        st.dataframe(history_table_data, width="stretch")

        # Downloadable Monthly CSV Report (Creative Extra)
        csv_data = generate_csv_report(filtered_purchases, selected_year, filter_month)
        st.download_button(
            label=f"📥 Download {month_label} CSV Report",
            data=csv_data,
            file_name=f"shopimpact_report_{selected_year}_{filter_month}.csv",
            mime="text/csv"
        )

        # Edit and Delete Controls
        st.markdown("#### Edit or Delete a Recorded Purchase")
        purchase_options = {
            f"{p['id']} — {p['product']} ({p['brand']}, ₹{p['price']:,.2f})": p['id']
            for p in filtered_purchases
        }
        
        col_select_edit, col_edit_act = st.columns([3, 1])
        with col_select_edit:
            selected_label = st.selectbox("Select Purchase to Edit / Delete:", options=list(purchase_options.keys()))
            selected_id = purchase_options[selected_label]

        # Find target item
        target_item = next((p for p in st.session_state.purchases if p["id"] == selected_id), None)

        if target_item:
            with st.expander(f"✏️ Edit Purchase: {target_item['product']} ({target_item['id']})", expanded=False):
                with st.form(key=f"edit_form_{target_item['id']}"):
                    e_col1, e_col2 = st.columns(2)
                    with e_col1:
                        e_prod = st.text_input("Product Name", value=target_item["product"])
                        e_brand = st.text_input("Brand", value=target_item["brand"])
                    with e_col2:
                        cat_idx = list(CATEGORY_MULTIPLIERS.keys()).index(target_item["category"]) if target_item["category"] in CATEGORY_MULTIPLIERS else 0
                        e_cat = st.selectbox("Category", options=list(CATEGORY_MULTIPLIERS.keys()), index=cat_idx)
                        e_price = st.number_input("Price (INR ₹)", value=float(target_item["price"]), min_value=0.0, step=50.0, format="%.2f")

                    e_date_val = datetime.strptime(target_item["date"], "%Y-%m-%d").date()
                    e_date = st.date_input("Purchase Date", value=e_date_val)

                    e_save = st.form_submit_button("Save Changes", type="primary")

                    if e_save:
                        cleaned, err = validate_purchase_input(e_prod, e_brand, e_price, e_date)
                        if err:
                            st.error(f"Cannot update: {err}")
                        else:
                            # Update in place
                            target_item["product"] = cleaned["product"]
                            target_item["brand"] = cleaned["brand"]
                            target_item["category"] = e_cat
                            target_item["price"] = cleaned["price"]
                            target_item["date"] = cleaned["date"]
                            target_item["co2_impact"] = calculate_co2_impact(cleaned["price"], e_cat)
                            st.session_state.feedback_msg = f"✓ Updated purchase '{cleaned['product']}' successfully!"
                            st.session_state.feedback_type = "success"
                            st.rerun()

            # Delete Action with Confirmation
            with col_edit_act:
                st.write("")
                st.write("")
                if st.button("🗑️ Delete Purchase", key=f"del_{target_item['id']}", width="stretch"):
                    st.session_state.purchases = [p for p in st.session_state.purchases if p["id"] != target_item["id"]]
                    if st.session_state.last_added_item == target_item["id"]:
                        st.session_state.last_added_item = None
                    st.session_state.feedback_msg = f"Deleted purchase: '{target_item['product']}'."
                    st.session_state.feedback_type = "info"
                    st.rerun()

    # -----------------------------------------------------------------------
    # FOOTER & EDUCATIONAL DISCLAIMERS
    # -----------------------------------------------------------------------
    st.markdown("---")
    st.markdown(
        f"""
        <div style="font-size:0.82rem; color:{pal['text_muted']}; line-height:1.5;">
          <b>ShopImpact Educational Methodology & Context:</b><br>
          • <b>Assessment Formula:</b> Estimated CO₂e = Price (INR) × Product-Category Multiplier.<br>
          • <b>Multiplier Units:</b> Defined consistently in kg CO₂e per INR (₹). Category multipliers represent 
            simplified educational assumptions and are NOT verified product lifecycle carbon footprints.<br>
          • <b>Data Privacy:</b> Session data is kept in-memory and isolated per active server-side session. Use JSON export/import to persist records.<br>
          • <b>Sustainable Habit Building:</b> Focuses on thoughtful consumption, repair, reuse, and second-hand choices rather than brand endorsements.
        </div>
        """,
        unsafe_allow_html=True
    )


if __name__ == "__main__":
    if st is None:
        raise SystemExit("Install requirements.txt, then run streamlit run shopimpact.py")
    main()
