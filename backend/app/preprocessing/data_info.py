import pandas as pd
from pathlib import Path
from sklearn.preprocessing import OneHotEncoder,StandardScaler,LabelEncoder,MinMaxScaler
from sklearn.compose import ColumnTransformer


Base_Dir=Path(__file__).resolve().parents[2]

def get_dataset_info():
    df = pd.read_csv(Base_Dir/"storage"/"uploads"/"csv_upload.csv")

    return {
        "columns": len(df.columns),
        "rows": len(df)
    }

def removing_colsandrows(x):
    df= pd.read_csv(Base_Dir/"storage"/"uploads"/"csv_upload.csv",header=None).drop(columns=x["columns_to_skip"])
    
    
    target_col=df.iloc[:,x["target_col"]]
    features=df.drop(columns=[x["target_col"]])

    num_features=[]
    cata_features=[]
    for col in features.columns:
        if features[col].dtype=="int64" or features[col].dtype=="float64":
            num_features.append(col)
        else:
            cata_features.append(col)
    if x['encoding']=="onehot":
        en=OneHotEncoder()
    else:
        en=LabelEncoder()
    
    
    
    if x['scaling']=="minmax":
        sc=MinMaxScaler()
    else:
        sc=StandardScaler()
    
    
    
    ct=ColumnTransformer(
        ("cat",en,cata_fe,atures)
        ("num",sc,num_features)
    )

    



    

    

    
    




