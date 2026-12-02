import json
from pathlib import Path
import pandas as pd

def load_json_payload(json_path: Path) -> pd.DataFrame:#ehis indicates that the function takes a Path object as input and returns a pandas DataFrame
    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    return pd.DataFrame(data)

base = Path(__file__).parent
df = load_json_payload(base / "raw_api_payload.json")


df['rating_score'] = df['rating'].apply(lambda r: r['rate'])
df['review_count'] = df['rating'].apply(lambda r: r['count'])
df = df.drop(columns =['rating'])
df['category']=df['category'].str.strip().str.title()
df['product'] =df['product'].str.strip().str.capitalize()
df = df.drop_duplicates(subset=['product', 'category']) 
df['price']=df['price'].fillna(df.groupby('category')['price'].transform('mean'))  
df['Price_With_GST'] = (df['price'] * 1.18).round(2)

summary_df= (df.groupby('category', as_index=False).agg(Product_Count = ('product', 'count'), Avg_Price = ('price','mean'),Avg_Rating = ('rating_score','mean'),).round({'Avg_Price':2,"Avg_Rating":2})
)

output_path = base / "json_market_report.xlsx"
with pd.ExcelWriter(output_path, engine="openpyxl") as writer:
    df.to_excel(writer, sheet_name="Cleaned_Products", index=False)
    summary_df.to_excel(writer, sheet_name="Category_Summary", index=False)

print("Saved json_market_report.xlsx successfully!")

print(df)
