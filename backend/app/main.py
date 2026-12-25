from fastapi import FastAPI, UploadFile,File, HTTPException
from pydantic import Field
import pathlib
import pandas as pd

from backend.app.schemas.dataset import allowed_formats
from backend.app.schemas.user_input_preprocessor import user_input

app=FastAPI()

@app.post("/Upload")
def upload_file(file:UploadFile=File(...)):
    if file.filename.split('.')[-1] not in allowed_formats:
        raise HTTPException(status_code=400,detail="file format not supported.")
    if file.filename.split('.')[-1].lower() == "csv":
        content=pd.read_csv(file.file,index_col=False)
    elif file.filename.split('.')[-1].lower() in ["xlsx","xls"]:
        content=pd.read_excel(file.file,index_col=False)
    elif file.filename.split('.')[-1].lower() == "json":
        content=pd.read_json(file.file)
    content.to_csv(r"backend\uploads\csv_upload.csv",index=False)
    return {"filename":file.filename}



@app.post("/model_selection")
def selected_model(user_inputs:user_input):
    return{"message":user_inputs}


    