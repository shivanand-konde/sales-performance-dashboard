import pandas as pd
import pytest
from src.clean_data import prepare_data

def sample_data():
    return pd.DataFrame([
        ["536365","85123A","WHITE HANGING HEART T-LIGHT HOLDER",6,"2010-12-01 08:26",2.55,17850,"United Kingdom"],
        ["536365","71053","WHITE METAL LANTERN",6,"2010-12-01 08:26",3.39,17850,"United Kingdom"],
        ["C536379","D","Discount",-1,"2010-12-01 09:41",27.50,14527,"United Kingdom"],
        ["536380","22411","",2,"2010-12-01 09:45",4.25,None,"France"],
        ["536381","22412","Product",0,"2010-12-01 10:00",1.00,14527,"France"],
        ["536382","POST","POSTAGE",1,"2010-12-01 10:05",2.50,14527,"France"],
    ],columns=["InvoiceNo","StockCode","Description","Quantity","InvoiceDate","UnitPrice","CustomerID","Country"])

def test_separates_returns_and_keeps_anonymous_sales():
    sales,cancellations,quality = prepare_data(sample_data())
    assert len(sales)==4
    assert len(cancellations)==1
    assert round(sales["revenue"].sum(),2)==46.64
    assert sales["customer_id"].isna().sum()==1
    assert quality["other_nonpositive_or_invalid_sales_rows_excluded"]==1
    assert sales.loc[sales["description"].eq("Unknown product")].shape[0]==1
    assert sales.loc[sales["stock_code"].eq("POST"),"line_category"].iloc[0]=="Ancillary/adjustment"
    assert sales.loc[sales["stock_code"].eq("85123A"),"line_category"].iloc[0]=="Merchandise"

def test_drops_exact_duplicates():
    raw = pd.concat([sample_data(),sample_data().iloc[[0]]],ignore_index=True)
    sales,_,quality = prepare_data(raw)
    assert quality["exact_duplicate_rows_removed"]==1
    assert len(sales)==4

def test_rejects_missing_required_columns():
    with pytest.raises(ValueError,match="missing required columns"):
        prepare_data(pd.DataFrame({"InvoiceNo":["1"]}))
