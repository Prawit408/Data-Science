import pandas as pd
import numpy as np

def get_performance_metrics(product_df):
    df = product_df.copy()
    # ตรวจสอบคอลัมน์ที่จำเป็นสำหรับการคำนวณ
    required = {"Sold", "Balance", "Net profit", "Avg(cost)"}
    
    if required.issubset(df.columns):
        # 1. ROI: คำนวณผลตอบแทนจากการลงทุน
        cost_base = df["Avg(cost)"] * df["Sold"]
        df["ROI %"] = np.where(cost_base > 0, (df["Net profit"] / cost_base) * 100, 0)
        
        # 2. Sell-through Rate: อัตราการระบายของออกจากคลัง
        total_stock = df["Sold"] + df["Balance"]
        df["Sell-through %"] = np.where(total_stock > 0, (df["Sold"] / total_stock) * 100, 0)
        
        # 3. Capital Management: ทุนจมและความเสี่ยง
        df["Capital Locked"] = df["Balance"] * df["Avg(cost)"]
        df["Risk Score"] = (df["Capital Locked"] * (100 - df["Sell-through %"]) / 100)
        
        # 4. Investment Score: คะแนนความคุ้มค่า (ROI 40%, Speed 30%, Profit Size 30%)
        max_profit = df["Net profit"].max() or 1
        df["Investment Score"] = (df["ROI %"] * 0.4 + df["Sell-through %"] * 0.3 + (df["Net profit"] / max_profit) * 30)
    
    return df

def get_ai_intelligence(product_df):
    # คัดเฉพาะสินค้าที่มีความเคลื่อนไหว (ขายได้มากกว่า 3 ชิ้น)
    df = product_df[product_df["Sold"] > 3].copy()
    if len(df) <= 5: 
        return pd.DataFrame()

    # คำนวณกำไรต่อหน่วยเพื่อหาค่าผิดปกติ (Outliers)
    df["Profit per Unit"] = df["Net profit"] / df["Sold"]
    
    # คำนวณเกณฑ์สำหรับ High Volume
    volume_q = df["Sold"].quantile(0.75)
    profit_q = df["Net profit"].quantile(0.75)
    df["High Volume Flag"] = (df["Sold"] >= volume_q) & (df["Net profit"] >= profit_q)
    
    # ใช้หลักการ IQR เพื่อหาตัวที่กำไรดีผิดปกติ หรือตัวที่ขาดทุนเสี่ยง
    Q1 = df["Profit per Unit"].quantile(0.25)
    Q3 = df["Profit per Unit"].quantile(0.75)
    IQR = Q3 - Q1
    
    def insight(row):
        if row["High Volume Flag"]: 
            return "🔥 Core Money Maker"
        if row["Profit per Unit"] > (Q3 + 1.5 * IQR): 
            return "💎 Premium Margin"
        if row["Profit per Unit"] < (Q1 - 1.5 * IQR): 
            return "⚠️ Margin Risk"
        return "Normal"

    df["AI Insight"] = df.apply(insight, axis=1)
    return df

# --- ฟังก์ชันใหม่ที่เพิ่มเข้ามาเพื่อแก้ปัญหา ImportError ---
def generate_report_csv(product_df):
    """
    สร้างข้อมูลสรุปยอดขายและกำไรในรูปแบบ CSV สำหรับดาวน์โหลด
    """
    try:
        # สรุปข้อมูลสำคัญ (Metrics Summary)
        summary_data = {
            "หัวข้อรายงาน": ["ยอดขายรวม (Total Revenue)", "กำไรสุทธิรวม (Total Profit)", "อัตรากำไรเฉลี่ย (Avg Margin %)", "จำนวนสินค้าที่ขายได้ (Items Sold)"],
            "ค่าที่ได้": [
                f"฿{product_df['Total'].sum():,.2f}",
                f"฿{product_df['Net profit'].sum():,.2f}",
                f"{(product_df['Net profit'].sum() / product_df['Total'].sum() * 100):.2f}%" if product_df["Total"].sum() > 0 else "0%",
                f"{product_df['Sold'].sum():,.0f} units"
            ]
        }
        
        df_summary = pd.DataFrame(summary_data)
        
        # เข้ารหัส utf-8-sig เพื่อให้เปิดใน Excel แล้วภาษาไทยไม่ต่าง
        return df_summary.to_csv(index=False).encode('utf-8-sig')
    except Exception as e:
        # กรณีเกิด Error ให้ส่งข้อความ Error กลับไปแทน
        error_df = pd.DataFrame({"Error": [str(e)]})
        return error_df.to_csv(index=False).encode('utf-8-sig')