import pandas as pd
from pathlib import Path
from sklearn.preprocessing import OneHotEncoder,StandardScaler,LabelEncoder,MinMaxScaler,OrdinalEncoder


Base_Dir=Path(__file__).resolve().parents[2]

def get_dataset_info():
    df = pd.read_csv(Base_Dir/"storage"/"uploads"/"csv_upload.csv")

    return {
        "columns": len(df.columns),
        "rows": len(df)
    }

def preprocessors(x):
    df= pd.read_csv(Base_Dir/"storage"/"uploads"/"csv_upload.csv",header=None).drop(columns=x["columns_to_skip"])
    df = df.iloc[1:].reset_index(drop=True)
    for col in df.columns:
        try:
            df[col] = pd.to_numeric(df[col])
        except (ValueError, TypeError):
            pass
    
    
    target_col=df[x["target_col"]]
    if target_col.dtype=="object": 
        en=LabelEncoder()
        target_col=en.fit_transform(target_col)


    features=df.drop(columns=[x["target_col"]])
    # Reset column labels to 0..n-1 so ColumnTransformer positional indexing matches
    features.columns = range(len(features.columns))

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
        en=OrdinalEncoder()
    
    
    
    if x['scaling']=="minmax":
        sc=MinMaxScaler()
    else:
        sc=StandardScaler()
    

    return {"target":target_col,"features":features,"encoder":en,"scaler":sc,"cat_features":cata_features,"num_features":num_features,"model_type":x['model_type']}
    
    
    # ct=ColumnTransformer(
    #     ("cat",en,cata_features)
    #     ("num",sc,num_features)
    # )

    



    

    

    
    




