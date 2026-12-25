from pathlib import Path
import sys
from datetime import date
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
from ssms.inventory import SKU, inventory_recommendation
from ssms.trends import classify_trend, trend_multiplier
from ssms.analytics import dead_stock_phase, dead_stock_action
from ssms.festivals import festival_status, countdown_days, pattern_correlation, pattern_interpretation

st.set_page_config(page_title="Smart Stock Management", page_icon="", layout="wide")
st.title(" Smart Stock Management System")
st.caption("Inventory monitoring • Reorder planning • Trend signals • Dead-stock review • Festival planning")
st.info("The included records are synthetic examples. Replace them with verified business data before making purchasing decisions.")

@st.cache_data
def samples():
    d = ROOT / "data"
    inv = pd.read_csv(d / "sample_inventory.csv")
    weekly = pd.read_csv(d / "sample_weekly_sales.csv")
    sales_file = d / "sample_sales_log.csv"
    sales = pd.read_csv(sales_file, parse_dates=["Date"]) if sales_file.exists() else pd.DataFrame(columns=["Date","SKU_ID","Units_Sold","Sales_Value"])
    return inv, weekly, sales

sample_inv, sample_weekly, sample_sales = samples()
with st.sidebar:
    st.header("Data")
    upload = st.checkbox("Upload CSV files")
    if upload:
        fi = st.file_uploader("Inventory CSV", type="csv")
        fw = st.file_uploader("Weekly sales CSV", type="csv")
        fs = st.file_uploader("Sales log CSV", type="csv")
        inventory = pd.read_csv(fi) if fi else sample_inv.copy()
        weekly = pd.read_csv(fw) if fw else sample_weekly.copy()
        sales = pd.read_csv(fs, parse_dates=["Date"]) if fs else sample_sales.copy()
    else:
        inventory, weekly, sales = sample_inv.copy(), sample_weekly.copy(), sample_sales.copy()
    tiers = st.multiselect("Tiers", ["BASICS","TRENDS","TESTS"], default=["BASICS","TRENDS","TESTS"])

required = {"SKU_ID","Product_Name","Category_Number","Current_Stock","Daily_Sales_Avg","Lead_Time_Days","Unit_Cost","Selling_Price"}
missing = required - set(inventory.columns)
if missing:
    st.error("Missing inventory columns: " + ", ".join(sorted(missing)))
    st.stop()
for c in ["Category_Number","Current_Stock","Daily_Sales_Avg","Lead_Time_Days","Unit_Cost","Selling_Price"]:
    inventory[c] = pd.to_numeric(inventory[c], errors="coerce").fillna(0)
def tier(n):
    return "BASICS" if n in [1,2,3] else "TRENDS" if n in [4,5,6,7,8,9] else "TESTS" if n == 10 else "INVALID"
inventory["Tier"] = inventory["Category_Number"].apply(tier)
inventory = inventory[inventory["Tier"].isin(tiers)].copy()
if inventory.empty:
    st.warning("No products match the selected tiers.")
    st.stop()

def trend(sku_id):
    if not {"SKU_ID","Week","Units_Sold"}.issubset(weekly.columns): return "INSUFFICIENT DATA",0.0,0.0
    x = weekly[weekly.SKU_ID.astype(str)==str(sku_id)].sort_values("Week")
    if len(x)<3: return "INSUFFICIENT DATA",0.0,0.0
    q = classify_trend(*x.Units_Sold.tail(3).astype(float).tolist())
    return q.status,q.growth_week_1_to_2,q.growth_week_2_to_3

items=[]
for _,r in inventory.iterrows():
    sku=SKU(sku_id=str(r.SKU_ID), product_name=str(r.Product_Name), category_number=int(r.Category_Number),
            current_stock=float(r.Current_Stock), daily_sales_avg=float(r.Daily_Sales_Avg),
            lead_time_days=float(r.Lead_Time_Days), unit_cost=float(r.Unit_Cost),
            selling_price=float(r.Selling_Price), supplier_name=str(r.get("Supplier_Name","")))
    signal,g1,g2=trend(sku.sku_id)
    gs="rising" if signal=="SPIKE WARNING" else "declining" if signal=="FALL WARNING" else "stable"
    mult=trend_multiplier(signal,gs) if signal in ["SPIKE WARNING","FALL WARNING"] else 1.0
    rec=inventory_recommendation(sku,mult)
    items.append({"SKU":sku.sku_id,"Product":sku.product_name,"Tier":tier(sku.category_number),
        "Stock":sku.current_stock,"Daily sales avg":sku.daily_sales_avg,
        "Safety line":rec.get("base_safety_line",rec.get("safety_line",0)),
        "Adjusted safety line":rec.get("adjusted_safety_line",0),
        "Suggested order":rec.get("order_qty",0),"Stock alert":rec.get("alert",""),
        "Trend signal":signal,"Growth 1 (%)":round(g1*100,2),"Growth 2 (%)":round(g2*100,2),
        "Multiplier":mult,"Unit cost":sku.unit_cost,"Stock value":sku.current_stock*sku.unit_cost})
result=pd.DataFrame(items)

overview, invtab, trendtab, deadtab, festtab, datatab=st.tabs(["Overview","Inventory & Reorder","Trend Signals","Dead Stock","Festival Planner","Data Explorer"])
with overview:
    st.subheader("Business overview")
    a,b,c,d=st.columns(4)
    a.metric("Active SKUs",len(result))
    b.metric("Need reorder",int((result["Stock alert"]=="ORDER NOW").sum()))
    c.metric("Inventory value",f"₹{result['Stock value'].sum():,.0f}")
    d.metric("Units on hand",f"{result.Stock.sum():,.0f}")
    x,y=st.columns(2)
    with x:
        st.markdown("#### Stock alert distribution")
        st.bar_chart(result["Stock alert"].value_counts())
    with y:
        st.markdown("#### Inventory value by tier")
        st.bar_chart(result.groupby("Tier")["Stock value"].sum())
    st.markdown("#### Reorder priorities")
    st.dataframe(result[result["Stock alert"]=="ORDER NOW"],use_container_width=True,hide_index=True)
    st.download_button("Download reorder report",result.to_csv(index=False).encode(),"reorder_report.csv","text/csv")
with invtab:
    st.subheader("Inventory and reorder recommendations")
    st.dataframe(result,use_container_width=True,hide_index=True)
    st.latex(r"\text{Safety Line}=\lceil\text{Daily Average Sales}\times\text{Lead Time}\times1.2\rceil")
with trendtab:
    st.subheader("Weekly trend signals")
    st.dataframe(result[["SKU","Product","Trend signal","Growth 1 (%)","Growth 2 (%)","Multiplier"]],use_container_width=True,hide_index=True)
    if {"SKU_ID","Week","Units_Sold"}.issubset(weekly.columns):
        chosen=st.selectbox("Inspect SKU",result.SKU.tolist())
        s=weekly[weekly.SKU_ID.astype(str)==chosen].sort_values("Week")
        if not s.empty: st.line_chart(s.set_index("Week")[["Units_Sold"]])
    st.caption("Trend signals describe sales movement; they do not prove social-media causation.")
with deadtab:
    st.subheader("Dead-stock review")
    st.caption("Sales dates are not stock receipt dates. Enter verified days since stocking.")
    edit=result[["SKU","Product","Stock","Stock value"]].copy()
    edit["Days since stocking"]=0
    edit=st.data_editor(edit,use_container_width=True,hide_index=True,disabled=["SKU","Product","Stock","Stock value"],
                        column_config={"Days since stocking":st.column_config.NumberColumn(min_value=0,step=1)})
    rows=[]
    for _,r in edit.iterrows():
        sales["Date"]=pd.to_datetime(sales["Date"],errors="coerce") if "Date" in sales else pd.NaT
        if {"SKU_ID","Date","Units_Sold"}.issubset(sales.columns):
            mask=(sales.SKU_ID.astype(str)==r.SKU)&(sales.Date>=pd.Timestamp.today().normalize()-pd.Timedelta(days=30))
            recent=int(sales.loc[mask,"Units_Sold"].sum())
        else: recent=0
        phase=dead_stock_phase(int(r["Days since stocking"]),recent)
        rows.append({"SKU":r.SKU,"Product":r.Product,"Days since stocking":int(r["Days since stocking"]),
                     "Sales last 30 days":recent,"Phase":phase,"Action":dead_stock_action(phase),"Stock value":r["Stock value"]})
    dead=pd.DataFrame(rows)
    st.dataframe(dead,use_container_width=True,hide_index=True)
    st.metric("Value in non-active phases",f"₹{dead.loc[dead.Phase!='Active','Stock value'].sum():,.0f}")
with festtab:
    st.subheader("Festival demand planner")
    st.caption("Dates are editable examples. Verify regional festival dates before using them for purchasing.")
    f=st.data_editor(pd.DataFrame([
        {"Festival":"Pongal (example)","Date":date(2027,1,14),"Multiplier":1.5},
        {"Festival":"Valentine's Day (example)","Date":date(2027,2,14),"Multiplier":1.2},
        {"Festival":"Tamil New Year (example)","Date":date(2027,4,14),"Multiplier":1.5},
        {"Festival":"Diwali (verify date)","Date":date(2027,10,29),"Multiplier":2.0},
        {"Festival":"Christmas (example)","Date":date(2027,12,25),"Multiplier":1.3}]),use_container_width=True,hide_index=True,num_rows="dynamic")
    if not f.empty:
        st.dataframe(pd.DataFrame([{"Festival":r.Festival,"Date":r.Date,"Days remaining":countdown_days(pd.to_datetime(r.Date).date()),
                                    "Status":festival_status(countdown_days(pd.to_datetime(r.Date).date())),"Multiplier":r.Multiplier} for _,r in f.iterrows()]),
                     use_container_width=True,hide_index=True)
        pick=st.selectbox("Estimate order for",f.Festival.tolist())
        m=float(f.loc[f.Festival==pick,"Multiplier"].iloc[0])
        est=result[["SKU","Product","Stock","Adjusted safety line","Unit cost"]].copy()
        est["Festival target"]=(est["Adjusted safety line"]*m).apply(lambda v:max(int(v+0.999),15))
        est["Additional units"]=(est["Festival target"]-est.Stock).clip(lower=0)
        est["Estimated cost (₹)"]=est["Additional units"]*est["Unit cost"]
        st.dataframe(est,use_container_width=True,hide_index=True)
    with st.expander("Compare six-week patterns"):
        old=st.text_input("Last year's values","12,18,25,34,40,52")
        new=st.text_input("This year's values","13,19,27,35,43,50")
        if st.button("Compare patterns"):
            try:
                corr=pattern_correlation([float(v) for v in old.split(",")],[float(v) for v in new.split(",")])
                st.metric("Correlation","Unavailable" if corr is None else f"{corr:.3f}")
                st.write(pattern_interpretation(corr))
            except Exception: st.error("Enter six comma-separated numbers in each field.")
with datatab:
    st.subheader("Data explorer")
    st.markdown("#### Inventory"); st.dataframe(inventory,use_container_width=True,hide_index=True)
    st.markdown("#### Weekly sales"); st.dataframe(weekly,use_container_width=True,hide_index=True)
    st.markdown("#### Sales log"); st.dataframe(sales,use_container_width=True,hide_index=True)
st.caption("Smart Stock Management System | Local Streamlit prototype | Synthetic sample data")
