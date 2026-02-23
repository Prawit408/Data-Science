import streamlit as st
import pandas as pd
from backend.calculations import generate_report_csv

def render_owner_tab(product_df, sku_df, min_sold_val):
    st.markdown("### 🏛️ Executive Dashboard")
    
    # --- 1. Top Metrics ---
    total_revenue = product_df["Total"].sum()
    total_profit = product_df["Net profit"].sum()
    avg_margin = (total_profit / total_revenue * 100) if total_revenue > 0 else 0
    
    m1, m2, m3 = st.columns(3)
    m1.metric("Net Revenue", f"฿{total_revenue:,.0f}")
    m2.metric("Total Profit", f"฿{total_profit:,.0f}")
    m3.metric("Avg. Margin", f"{avg_margin:.1f}%")
    
    st.divider()

    # --- 2. Daily Performance Summary (Fixed Logic) ---
    st.markdown("#### 📅 Daily Performance Summary")
    
    # คัดกรองเฉพาะคอลัมน์ที่มีแนวโน้มจะเป็นวันที่ หรือมีข้อมูลที่เป็น Date/Timestamp
    all_cols = product_df.columns.tolist()
    
    # พยายามหาคอลัมน์ที่น่าจะเป็นวันที่ที่สุด
    potential_date_col = next((c for c in all_cols if any(x in c.lower() for x in ["date", "วันที่", "time", "day"])), all_cols[0])

    # ให้ Bas เลือกคอลัมน์ (และแสดงคำเตือนถ้าเลือกผิด)
    date_col = st.selectbox(
        "💡 โปรดเลือกคอลัมน์ที่มีข้อมูล 'วันที่ขาย':", 
        all_cols, 
        index=all_cols.index(potential_date_col)
    )

    if date_col:
        # ลองแปลงค่าเป็นวันที่
        temp_date_series = pd.to_datetime(product_df[date_col], dayfirst=True, errors='coerce')
        
        # เช็คว่าคอลัมน์นี้แปลงเป็นวันที่ได้จริงไหม (ต้องมีข้อมูลที่ไม่ใช่ NaT อย่างน้อย 50%)
        if temp_date_series.isna().mean() > 0.5:
            st.error(f"⚠️ คอลัมน์ '{date_col}' ดูเหมือนจะไม่ใช่ข้อมูลวันที่ โปรดเลือกคอลัมน์อื่นครับ")
        else:
            try:
                df_daily = product_df.copy()
                df_daily[date_col] = temp_date_series
                df_daily = df_daily.dropna(subset=[date_col])

                # สร้างตัวเลือกเดือน
                df_daily['Month_Year'] = df_daily[date_col].dt.strftime('%B %Y')
                available_months = df_daily['Month_Year'].unique()
                selected_month = st.selectbox("เลือกเดือนที่ต้องการดู:", available_months)

                # กรองข้อมูลและรวมกลุ่มรายวัน
                filtered_daily = df_daily[df_daily['Month_Year'] == selected_month]
                daily_summary = filtered_daily.groupby(filtered_daily[date_col].dt.date).agg({
                    'Total': 'sum',
                    'Net profit': 'sum'
                }).reset_index()
                daily_summary.columns = ['Date', 'Revenue', 'Profit']

                # แสดงกราฟและตาราง
                st.line_chart(daily_summary.set_index('Date'), color=["#1e3a8a", "#10b981"])
                st.dataframe(
                    daily_summary.sort_values('Date', ascending=False),
                    column_config={
                        "Date": st.column_config.DateColumn("วันที่", format="DD/MM/YYYY"),
                        "Revenue": st.column_config.NumberColumn("ยอดขาย", format="฿%,.0f"),
                        "Profit": st.column_config.NumberColumn("กำไร", format="฿%,.0f")
                    },
                    use_container_width=True, hide_index=True
                )
            except Exception as e:
                st.error(f"❌ ระบบขัดข้อง: {e}")

    st.divider()

    # --- 3. Chart Section (Top Profit) ---
    st.markdown("#### 💰 Top Profit Generators")
    filtered = product_df[product_df["Sold"] >= min_sold_val]
    if not filtered.empty:
        # ใช้ columns[1] เป็นชื่อสินค้า (ระบุให้ชัดเจน)
        name_col = product_df.columns[1] 
        top_5 = filtered.sort_values("Net profit", ascending=False).head(5)
        st.bar_chart(top_5.set_index(name_col)["Net profit"], color="#1e3a8a")
    
    st.divider()

    # --- 4. Performance Detail ---
    st.markdown("#### 📊 Performance Detail")
    if not filtered.empty:
        st.dataframe(
            top_5[[product_df.columns[1], "Sold", "Net profit", "ROI %"]],
            column_config={
                "Net profit": st.column_config.NumberColumn("Profit", format="฿%,.2f"),
                "ROI %": st.column_config.NumberColumn("ROI", format="%.1f%%")
            },
            use_container_width=True, hide_index=True
        )

    # --- 5. AI Strategic Insights ---
    st.markdown("#### 🧠 AI Strategic Insights")
    if "AI Insight" in product_df.columns:
        insights_only = product_df[product_df["AI Insight"] != "Normal"].copy()
        if not insights_only.empty:
            st.dataframe(
                insights_only[[product_df.columns[1], "AI Insight"]].head(10),
                column_config={"AI Insight": st.column_config.TextColumn("Action Recommendation")},
                use_container_width=True, hide_index=True
            )
    
    st.divider()
    
    # --- 6. Executive Report ---
    _, report_col, _ = st.columns([3, 4, 3])
    with report_col:
        st.caption("📄 Business Report Section")
        csv_data = generate_report_csv(product_df)
        st.download_button(
            label="📥 Download Financial Summary (CSV)",
            data=csv_data,
            file_name="Business_Report_2026.csv",
            mime="text/csv",
            use_container_width=True
        )