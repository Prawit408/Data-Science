import streamlit as st
import pandas as pd
import os

# ตั้งค่าตำแหน่งไฟล์ให้เป็นระเบียบ
DATA_FOLDER = os.path.join(os.getcwd(), "data")
PRODUCT_FILE = "report_by_product_14_02_2026.xlsx"
SKU_FILE = "report_by_sku_list_14_02_2026.xlsx"

def load_and_clean_data():
    product_path = os.path.join(DATA_FOLDER, PRODUCT_FILE)
    sku_path = os.path.join(DATA_FOLDER, SKU_FILE)

    # 1. เช็คว่าไฟล์อยู่ครบไหม
    if not os.path.exists(product_path) or not os.path.exists(sku_path):
        st.error("❌ หาไฟล์ไม่เจอในโฟลเดอร์ data")
        if os.path.exists(DATA_FOLDER):
            st.info(f"ไฟล์ที่มีอยู่: {os.listdir(DATA_FOLDER)}")
        st.stop()

    try:
        # 2. อ่านไฟล์ Excel (ไม่ใช้ Cache เพื่อให้เห็นค่าที่บันทึกใหม่ทันที)
        product_df = pd.read_excel(product_path)
        sku_df = pd.read_excel(sku_path)
        
        # 3. คลีนชื่อคอลัมน์ (ตัดช่องว่าง)
        product_df.columns = product_df.columns.str.strip()
        sku_df.columns = sku_df.columns.str.strip()
        
        # 4. แปลงค่าตัวเลขให้ชัวร์
        numeric_cols = ["Total", "Net profit", "Sold", "Balance", "Avg(cost)", "Price"]
        for df in [product_df, sku_df]:
            for col in numeric_cols:
                if col in df.columns:
                    df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)
        
        return product_df, sku_df
        
    except Exception as e:
        st.error(f"❌ เกิดข้อผิดพลาดขณะโหลดข้อมูล: {e}")
        st.stop()

# --- 💾 ฟังก์ชันสำหรับบันทึกข้อมูล (Save) ---
def save_sku_data(updated_sku_df):
    try:
        sku_path = os.path.join(DATA_FOLDER, SKU_FILE)
        
        # บันทึกทับไฟล์ Excel เดิม
        updated_sku_df.to_excel(sku_path, index=False)
        
        # เคลียร์ Cache ของ Streamlit ทั้งหมดเพื่อให้โหลดข้อมูลใหม่มาโชว์
        st.cache_data.clear()
        return True
    except Exception as e:
        st.error(f"❌ บันทึกไม่สำเร็จ: {e}")
        return False