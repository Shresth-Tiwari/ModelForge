import json
from pathlib import Path
from typing import Any, Dict

import pandas as pd
from fastapi import FastAPI, File, HTTPException, Request, UploadFile, staticfiles
from fastapi.responses import FileResponse, JSONResponse
from pydantic import ValidationError

from backend.app.preprocessing.data_info import CONFIG_PATH, UPLOAD_PATH, get_dataset_info
from backend.app.preprocessing.training import training
from backend.app.schemas.allowed_dataset_formats import allowed_formats
from backend.app.schemas.user_input_pydantic import download_model, user_input

app = FastAPI(title="ModelForge", description="Upload. Train. Compare.")
app.state.user_inputs = None

Base_Dir = Path(__file__).parents[2]
static_Dir = Base_Dir / "frontend" / "static"
app.mount("/static", staticfiles.StaticFiles(directory=static_Dir), name="static")


def _load_saved_config() -> Dict[str, Any]:
    if app.state.user_inputs is not None:
        return app.state.user_inputs.model_dump()
    if CONFIG_PATH.exists():
        try:
            data = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
            parsed = user_input(**data)
            app.state.user_inputs = parsed
            return parsed.model_dump()
        except Exception:
            pass
    raise HTTPException(status_code=400, detail="No model configuration submitted yet.")


@app.exception_handler(404)
def custom_404(request: Request, exc):
    return FileResponse(Base_Dir / "frontend" / "templates" / "404.html", status_code=404)


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.get("/")
def home_page():
    return FileResponse(Base_Dir / "frontend" / "templates" / "index.html")


@app.post("/Upload")
def upload_file(file: UploadFile = File(...)):
    if not file.filename or "." not in file.filename:
        raise HTTPException(status_code=400, detail="File must have a valid extension.")

    ext = file.filename.rsplit(".", 1)[-1].lower()
    if ext not in allowed_formats:
        raise HTTPException(
            status_code=400,
            detail=f"File format '.{ext}' is not supported. Allowed: {', '.join(allowed_formats)}.",
        )

    try:
        if ext == "csv":
            content = pd.read_csv(file.file, index_col=False)
        elif ext in {"xlsx", "xls"}:
            content = pd.read_excel(file.file, index_col=None)
        elif ext == "json":
            content = pd.read_json(file.file)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Could not parse dataset: {exc}")

    if content.empty or len(content.columns) < 2:
        raise HTTPException(
            status_code=400,
            detail="Dataset must contain at least 1 row and 2 columns.",
        )

    UPLOAD_PATH.parent.mkdir(parents=True, exist_ok=True)
    content.to_csv(UPLOAD_PATH, index=False)

    app.state.user_inputs = None
    if CONFIG_PATH.exists():
        CONFIG_PATH.unlink(missing_ok=True)

    return {
        "filename": file.filename,
        "dataset_info": get_dataset_info(),
    }


@app.get("/dataset_info")
def dataset_info():
    try:
        return get_dataset_info()
    except FileNotFoundError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@app.post("/model_selection")
def selected_model(user_inputs: user_input):
    try:
        data_info = get_dataset_info()
    except FileNotFoundError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    n_cols = data_info["columns"]
    if user_inputs.target_col >= n_cols:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid target column {user_inputs.target_col}. Must be between 0 and {n_cols - 1}.",
        )

    invalid_skips = [c for c in user_inputs.columns_to_skip if c >= n_cols]
    if invalid_skips:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid columns_to_skip {invalid_skips}. Must be between 0 and {n_cols - 1}.",
        )

    if user_inputs.target_col in user_inputs.columns_to_skip:
        raise HTTPException(
            status_code=400,
            detail="Target column cannot also be skipped.",
        )

    if n_cols - len(user_inputs.columns_to_skip) < 2:
        raise HTTPException(
            status_code=400,
            detail="At least 1 feature column must remain after skipping columns.",
        )

    app.state.user_inputs = user_inputs
    CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
    CONFIG_PATH.write_text(json.dumps(user_inputs.model_dump()), encoding="utf-8")

    return {
        "message": "Model selected successfully!",
        "config": user_inputs.model_dump(),
    }


@app.get("/accuracies")
def get_accuracies():
    config = _load_saved_config()
    try:
        results = training(config)
    except (FileNotFoundError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    return JSONResponse(content=results, status_code=200)


@app.get("/download/{model}")
def download(model: str):
    config = _load_saved_config()
    try:
        validated = download_model(model=model, model_type=config["model_type"])
    except ValidationError as exc:
        raise HTTPException(status_code=404, detail=exc.errors()[0]["msg"])

    folder = "regression_models" if validated.model_type == "regression" else "classification_models"
    file_path = Base_Dir/"backend"/"app"/"models" / folder / f"{validated.model}.pkl"

    if not file_path.exists():
        raise HTTPException(
            status_code=404,
            detail=f"Trained artifact for '{validated.model}' not found. Run training first.",
        )

    return FileResponse(
        file_path,
        media_type="application/octet-stream",
        filename=f"{validated.model}.pkl",
    )
