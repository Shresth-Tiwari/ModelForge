from pathlib import Path
from typing import Any, Dict, List
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import (
    LabelEncoder,
    MinMaxScaler,
    OneHotEncoder,
    OrdinalEncoder,
    StandardScaler,
)

Base_Dir = Path(__file__).resolve().parents[2]
UPLOAD_PATH = Base_Dir / "storage" / "uploads" / "csv_upload.csv"
CONFIG_PATH = Base_Dir / "storage" / "uploads" / "experiment_config.json"


def _clean_json_value(value: Any) -> Any:
    if pd.isna(value):
        return None
    if isinstance(value, (np.integer,)):
        return int(value)
    if isinstance(value, (np.floating,)):
        return None if not np.isfinite(value) else float(value)
    if isinstance(value, (np.bool_,)):
        return bool(value)
    return value


def get_dataset_info(preview_rows: int = 5) -> Dict[str, Any]:
    if not UPLOAD_PATH.exists():
        raise FileNotFoundError("No dataset uploaded yet. Please upload a dataset first.")

    df = pd.read_csv(UPLOAD_PATH)

    columns_meta: List[Dict[str, Any]] = []
    for idx, col in enumerate(df.columns):
        series = df[col]
        if pd.api.types.is_bool_dtype(series):
            kind = "bool"
        elif pd.api.types.is_numeric_dtype(series):
            kind = "numeric"
        else:
            kind = "categorical"

        columns_meta.append({
            "index": idx,
            "name": str(col),
            "dtype": str(series.dtype),
            "kind": kind,
            "missing": int(series.isna().sum()),
            "unique": int(series.nunique(dropna=True)),
        })

    preview_df = df.head(preview_rows)
    preview = [
        {str(col): _clean_json_value(row[col]) for col in df.columns}
        for _, row in preview_df.iterrows()
    ]

    return {
        "columns": len(df.columns),
        "rows": len(df),
        "missing_total": int(df.isna().sum().sum()),
        "column_names": [str(col) for col in df.columns],
        "column_info": columns_meta,
        "preview": preview,
    }


def preprocessors(x: Dict[str, Any]) -> Dict[str, Any]:
    if not UPLOAD_PATH.exists():
        raise FileNotFoundError("No dataset uploaded yet. Please upload a dataset first.")

    df = pd.read_csv(UPLOAD_PATH)
    df.columns = [str(c) for c in df.columns]
    n_cols = len(df.columns)

    if n_cols < 2:
        raise ValueError("Dataset must contain at least 2 columns (1 feature and 1 target).")

    target_idx = int(x["target_col"])
    skip_indices = sorted(set(int(i) for i in x.get("columns_to_skip", [])))

    if target_idx < 0 or target_idx >= n_cols:
        raise ValueError(f"Invalid target column index {target_idx}. Must be between 0 and {n_cols - 1}.")

    for idx in skip_indices:
        if idx < 0 or idx >= n_cols:
            raise ValueError(f"Invalid skip column index {idx}. Must be between 0 and {n_cols - 1}.")

    if target_idx in skip_indices:
        raise ValueError("Target column cannot also be in columns to skip.")

    target_name = df.columns[target_idx]
    skip_names = [df.columns[idx] for idx in skip_indices]

    # Drop rows with missing target values before splitting
    valid_mask = df[target_name].notna()
    df = df.loc[valid_mask].reset_index(drop=True)

    if len(df) < 5:
        raise ValueError("Dataset needs at least 5 rows with non-missing target values to train models.")

    target_series = df[target_name]
    features = df.drop(columns=skip_names + [target_name])

    if features.shape[1] == 0:
        raise ValueError("No feature columns left after removing target and skipped columns.")

    num_features: List[str] = []
    cat_features: List[str] = []

    for col in features.columns:
        series = features[col]
        if pd.api.types.is_bool_dtype(series):
            features[col] = series.astype("object").where(series.notna(), np.nan)
            features[col] = features[col].map(lambda v: str(v) if pd.notna(v) else np.nan)
            cat_features.append(col)
        elif pd.api.types.is_numeric_dtype(series):
            features[col] = pd.to_numeric(series, errors="coerce").astype(float)
            num_features.append(col)
        else:
            features[col] = series.map(lambda v: str(v) if pd.notna(v) else np.nan).astype("object")
            cat_features.append(col)

    model_type = x["model_type"]
    classes: List[str] | None = None

    if model_type == "regression":
        if not pd.api.types.is_numeric_dtype(target_series):
            converted = pd.to_numeric(target_series, errors="coerce")
            if converted.isna().any():
                raise ValueError(
                    f"Regression requires a numeric target column, but '{target_name}' contains non-numeric values."
                )
            target_values = converted.astype(float).to_numpy()
        else:
            target_values = target_series.astype(float).to_numpy()
    else:
        if pd.api.types.is_numeric_dtype(target_series) and not pd.api.types.is_bool_dtype(target_series):
            if pd.api.types.is_float_dtype(target_series) and not (target_series % 1 == 0).all():
                raise ValueError(
                    f"Classification target '{target_name}' contains continuous float values. "
                    "Choose Regression or select a categorical/discrete target column."
                )
        label_encoder = LabelEncoder()
        target_values = label_encoder.fit_transform(target_series.astype(str))
        classes = [str(c) for c in label_encoder.classes_]
        if len(classes) < 2:
            raise ValueError(f"Classification target '{target_name}' must have at least 2 distinct classes.")

    encoder = (
        OneHotEncoder(handle_unknown="ignore", sparse_output=False)
        if x["encoding"] == "onehot"
        else OrdinalEncoder(handle_unknown="use_encoded_value", unknown_value=-1)
    )
    scaler = MinMaxScaler() if x["scaling"] == "minmax" else StandardScaler()

    transformers = []
    if cat_features:
        cat_pipe = Pipeline(steps=[
            ("imputer", SimpleImputer(strategy="most_frequent")),
            ("encoder", encoder),
        ])
        transformers.append(("cat", cat_pipe, cat_features))

    if num_features:
        num_pipe = Pipeline(steps=[
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", scaler),
        ])
        transformers.append(("num", num_pipe, num_features))

    preprocessor = ColumnTransformer(transformers=transformers, remainder="drop")

    return {
        "target": target_values,
        "target_name": target_name,
        "features": features,
        "preprocessor": preprocessor,
        "cat_features": cat_features,
        "num_features": num_features,
        "model_type": model_type,
        "test_size": float(x.get("test_size", 0.2)),
        "random_state": int(x.get("random_state", 42)),
        "classes": classes,
    }
