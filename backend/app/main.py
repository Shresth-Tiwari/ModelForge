from fastapi import FastAPI, UploadFile,File, HTTPException,staticfiles,Request
from fastapi.responses import HTMLResponse,FileResponse,JSONResponse
from pydantic import Field
from pathlib import Path
import pandas as pd
import json

from backend.app.schemas.allowed_dataset_formats import allowed_formats
from backend.app.schemas.user_input_pydantic import user_input
from backend.app.preprocessing.data_info import get_dataset_info
from backend.app.preprocessing.training import traning

app=FastAPI()
Base_Dir=Path(__file__).parents[2]
static_Dir=Base_Dir/"frontend"/"static"
app.mount("/static",staticfiles.StaticFiles(directory=static_Dir),name="static")

@app.exception_handler(404)
def custom_404(request: Request, exc):
    return FileResponse(Base_Dir/"frontend"/"templates"/"404.html",status_code=404)

@app.get("/")
def home_page():
    return FileResponse(Base_Dir/"frontend"/"templates"/"index.html")

@app.post("/Upload")
def upload_file(file:UploadFile=File(...)):
    if file.filename.split('.')[-1] not in allowed_formats:
        raise HTTPException(status_code=400,detail="file format not supported.")
    if file.filename.split('.')[-1].lower() == "csv":
        content=pd.read_csv(file.file,index_col=False)
    elif file.filename.split('.')[-1].lower() in ["xlsx","xls"]:
        content=pd.read_excel(file.file,index_col=None)
    elif file.filename.split('.')[-1].lower() == "json":
        content=pd.read_json(file.file)
    content.to_csv(Base_Dir/"backend"/"storage"/"uploads"/"csv_upload.csv",index=False)
    return {"filename":file.filename}



@app.post("/model_selection")
def selected_model(user_inputs:user_input):
    data_info=get_dataset_info()
    #print (data_info)

    if user_inputs.target_col>=data_info['columns']:
        raise HTTPException(status_code=400,detail="Invalid target column")

    # if user_inputs.columns_to_skip>=data_info['columns']:
    #     raise HTTPException(status_code=400,detail="Invalid columns to skip")


    #print(preprocessor(dict(user_inputs)))
    return {"message":"Model selected successfully!"}

@app.get("/accuracies")
def get_accuracies():
    a=traning(dict(user_inputs))
    return JSONResponse(content=a,status_code=200)

    

@app.get("/download/{model}")
def download(model:str):
    file_path=Base_Dir/"backend"/"app"/"models"/"{model}.pkl"
    if not file_path.exists():
        raise HTTPException(status_code=404,detail="Model not found")
    return FileResponse(file_path,media_type="application/octet-stream")
    
