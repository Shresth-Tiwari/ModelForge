from fastapi import FastAPI, UploadFile,File, HTTPException
from pydantic import BaseModel
import pathlib
import pandas as pd
from backend.app.schemas.dataset import allowed_formats

app=FastAPI()

@app.post("/Upload")
def upload_file(file:UploadFile=File(...)):
    if file.filename.split('.')[-1] not in allowed_formats:
        raise HTTPException(status_code=400,detail="file format not supported.")
    if file.filename.split('.')[-1] == "csv":
        content=pd.read_csv(file.file,index_col=False)
    elif file.filename.split('.')[-1] == "xlsx" or "xls":
        content=pd.read_excel(file.file,index_col=False)
    elif file.filename.split('.')[-1] == "json":
        content=pd.read_json(file.file)
    content.to_csv(r"backend\uploads\csv_upload.csv",index=False)
    return {"filename":file.filename}
