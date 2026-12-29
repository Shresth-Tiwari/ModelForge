from typing import Annotated, List, Literal
from pydantic import BaseModel, Field, field_validator, model_validator

RegressionModelName = Literal[
    "linear_regression",
    "ridge",
    "lasso",
    "elastic_net",
    "decision_tree",
    "random_forest",
    "gradient_boosting",
    "knn",
    "svm",
    "xgboost",
    "lightgbm",
]

ClassificationModelName = Literal[
    "random_forest",
    "logistic_regression",
    "decision_tree",
    "knn",
    "svm",
    "naive_bayes",
    "gradient_boosting",
    "extra_trees",
    "adaboost",
    "sgd",
    "xgboost",
    "lightgbm",
]

REGRESSION_MODEL_NAMES = {
    "linear_regression",
    "ridge",
    "lasso",
    "elastic_net",
    "decision_tree",
    "random_forest",
    "gradient_boosting",
    "knn",
    "svm",
    "xgboost",
    "lightgbm",
}

CLASSIFICATION_MODEL_NAMES = {
    "random_forest",
    "logistic_regression",
    "decision_tree",
    "knn",
    "svm",
    "naive_bayes",
    "gradient_boosting",
    "extra_trees",
    "adaboost",
    "sgd",
    "xgboost",
    "lightgbm",
}


class user_input(BaseModel):
    model_type: Annotated[Literal["regression", "classification"], Field(...)]
    encoding: Annotated[Literal["onehot", "label"], Field(...)]
    scaling: Annotated[Literal["standard", "minmax"], Field(...)]
    target_col: Annotated[int, Field(..., ge=0)]
    columns_to_skip: Annotated[List[int], Field(default_factory=list)]
    test_size: Annotated[float, Field(default=0.2, gt=0.05, lt=0.5)]
    random_state: Annotated[int, Field(default=42, ge=0)]

    @field_validator("columns_to_skip")
    @classmethod
    def validate_columns_to_skip(cls, value: List[int]) -> List[int]:
        if any(col < 0 for col in value):
            raise ValueError("columns_to_skip values must be >= 0.")
        return sorted(set(value))


class download_model(BaseModel):
    model: Annotated[RegressionModelName | ClassificationModelName, Field(...)]
    model_type: Annotated[Literal["regression", "classification"] | None, Field(default=None)]

    @model_validator(mode="after")
    def validate_model_for_task(self):
        if self.model_type == "regression" and self.model not in REGRESSION_MODEL_NAMES:
            raise ValueError(f"'{self.model}' is not a valid regression model.")
        if self.model_type == "classification" and self.model not in CLASSIFICATION_MODEL_NAMES:
            raise ValueError(f"'{self.model}' is not a valid classification model.")
        return self
