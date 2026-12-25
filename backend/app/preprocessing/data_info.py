import pandas as pd
from pathlib import Path

Base_Dir=Path(__file__).resolve().parents[2]
df=pd.read_csv(Base_Dir/"uploads"/"csv_upload.csv")
df_col_nums=len(df.columns)

