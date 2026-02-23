import streamlit as st
from backend.data_loader import load_and_clean_data
from backend.calculations import get_performance_metrics, get_ai_intelligence
from frontend.owner_view import render_owner_tab
from frontend.staff_view import render_staff_tab

st.set_page_config(layout="wide", page_title="Resell Intel Pro")
st.title("🔥 Resell Intelligence Dashboard - ULTIMATE PRO")

# 1. Load Data
product_df, sku_df = load_and_clean_data()

# 2. Process Calculations
product_df = get_performance_metrics(product_df)
ai_results = get_ai_intelligence(product_df)

# Merge AI Insight back to product_df if exists
if not ai_results.empty:
    product_df = product_df.merge(ai_results[['AI Insight']], left_index=True, right_index=True, how='left')

# --- 💡 จุดที่ต้องเพิ่ม: สร้าง Slider เพื่อเก็บค่าไว้ในตัวแปร min_sold_filter ---
st.sidebar.header("🕹️ Control Panel")
min_sold_filter = st.sidebar.slider("Minimum Units Sold", 1, 50, 3)
# -----------------------------------------------------------------------

# 3. Setup Tabs
owner_tab, staff_tab = st.tabs(["👑 Owner View", "👨‍💼 Staff View"])

with owner_tab:
    # ตอนนี้ min_sold_filter มีตัวตนแล้ว จะส่งค่าไปได้ไม่ Error ครับ
    render_owner_tab(product_df, sku_df, min_sold_filter)

with staff_tab:
    render_staff_tab(sku_df)