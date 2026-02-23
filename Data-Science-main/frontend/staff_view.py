import streamlit as st
import pandas as pd
import os
from backend.data_loader import save_sku_data  # ดึงฟังก์ชันบันทึกมาใช้

def render_staff_tab(sku_df):
    st.markdown("### 👨‍💼 Operational Control Center")
    
    # 1. ค้นหาคอลัมน์อัตโนมัติ
    qty_col = next((c for c in sku_df.columns if any(x in c.lower() for x in ["qty", "quantity", "คงเหลือ"])), None)
    cost_col = next((c for c in sku_df.columns if any(x in c.lower() for x in ["cost", "ต้นทุน", "avg(cost)"])), None)
    name_col = next((c for c in sku_df.columns if "name" in c.lower()), sku_df.columns[1])
    price_col = next((c for c in sku_df.columns if any(x in c.lower() for x in ["price", "ราคา", "sell"])), None)

    # --- 📦 ส่วนสต็อก (Inventory Ranking) ---
    st.markdown("#### 📦 Inventory Ranking")
    if qty_col:
        inventory_df = sku_df[sku_df[qty_col] > 0].sort_values(qty_col, ascending=False).head(20)
        st.dataframe(inventory_df, use_container_width=True, hide_index=True)
    else:
        st.warning("⚠️ ไม่พบข้อมูลคอลัมน์จำนวนสินค้า")

    st.divider()

    # --- 💸 ส่วนคำนวณราคาและการบันทึก (Pricing Editor) ---
    st.markdown("#### 💸 Pricing Editor & Save")
    
    if cost_col:
        margin = st.select_slider(
            "Target Margin % (ใช้คำนวณราคาแนะนำเบื้องต้น)", 
            options=[10, 20, 30, 40, 50, 60], 
            value=30, 
            key="staff_sim_slider"
        )
        
        sim_df = sku_df.copy()
        sim_df["Suggested Price"] = sim_df[cost_col] * (1 + margin / 100)
        
        display_cols = [name_col, cost_col, "Suggested Price"]
        
        st.info("💡 Bas สามารถคลิกที่ช่อง 'ราคาที่จะขายจริง (฿)' เพื่อพิมพ์แก้ไขตัวเลขเองได้เลยครับ")

        # แก้ไข: ลบ prefix ออกเพื่อเลี่ยง Error และใส่ (฿) ที่หัวตารางแทน
        edited_df = st.data_editor(
            sim_df[display_cols].head(20),
            column_config={
                name_col: st.column_config.Column("Product Name", disabled=True),
                cost_col: st.column_config.NumberColumn(
                    "ต้นทุนจริง (฿)", 
                    format="%,.0f", 
                    disabled=True
                ),
                "Suggested Price": st.column_config.NumberColumn(
                    "ราคาที่จะขายจริง (฿)", 
                    format="%,.0f", 
                    min_value=0
                )
            },
            use_container_width=True,
            hide_index=True,
            key="price_editor"
        )

        # --- ปุ่มบันทึกข้อมูล ---
        if st.button("💾 ยืนยันและบันทึกราคาเหล่านี้ลงไฟล์"):
            # ดึงข้อมูลจาก Data Editor มาอัปเดตใน DataFrame หลัก
            # หมายเหตุ: edited_df จะคืนค่าเฉพาะแถวที่โชว์ เราต้องแมปกลับให้ถูก
            for index, row in edited_df.iterrows():
                target_col = price_col if price_col else "Price"
                sku_df.at[index, target_col] = row["Suggested Price"]
            
            # เรียกใช้ฟังก์ชันบันทึก
            if save_sku_data(sku_df):
                st.success("✅ บันทึกราคาใหม่ลงไฟล์ Excel เรียบร้อยแล้ว!")
                st.balloons()
                st.rerun() 
    else:
        st.error("❌ ไม่พบข้อมูลคอลัมน์ต้นทุน")