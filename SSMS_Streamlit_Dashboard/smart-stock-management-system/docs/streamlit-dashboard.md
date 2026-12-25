# Streamlit dashboard setup

1. Open a terminal in the repository root.
2. Create and activate a Python virtual environment.
3. Install dependencies: `pip install -r requirements.txt`.
4. Run: `streamlit run streamlit_app.py`.
5. Open the local URL printed by Streamlit (normally `http://localhost:8501`).

CSV columns:
- Inventory: `SKU_ID`, `Product_Name`, `Category_Number`, `Current_Stock`, `Daily_Sales_Avg`, `Lead_Time_Days`, `Unit_Cost`, `Selling_Price`. `Supplier_Name` is optional.
- Weekly sales: `SKU_ID`, `Week`, `Week_Start_Date`, `Units_Sold`.
- Sales log: `Date`, `SKU_ID`, `Units_Sold`, `Sales_Value`.

All included sample records are synthetic. Stocking age and festival dates should be verified before operational use.
