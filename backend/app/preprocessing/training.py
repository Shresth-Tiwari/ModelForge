from sklearn.preprocessing import OneHotEncoder,StandardScaler,LabelEncoder,MinMaxScaler
from sklearn.compose import ColumnTransformer
from sklearn.model_selection import train_test_split
from sklearn.ensemble import (
    AdaBoostClassifier,
    ExtraTreesClassifier,
    GradientBoostingClassifier,
    GradientBoostingRegressor,
    RandomForestClassifier,
    RandomForestRegressor,
)
from sklearn.linear_model import (
    ElasticNet,
    Lasso,
    LinearRegression,
    LogisticRegression,
    Ridge,
    SGDClassifier,
)
from sklearn.metrics import (
    accuracy_score,
    f1_score,
    mean_absolute_error,
    mean_squared_error,
    precision_score,
    r2_score,
    recall_score,
)
from sklearn.model_selection import train_test_split
from sklearn.naive_bayes import GaussianNB
from sklearn.neighbors import KNeighborsClassifier, KNeighborsRegressor
from sklearn.pipeline import Pipeline
from sklearn.svm import SVC, SVR
from sklearn.tree import DecisionTreeClassifier, DecisionTreeRegressor
from xgboost import XGBClassifier, XGBRegressor

from backend.app.preprocessing.data_info import preprocessors

from sklearn.pipeline import Pipeline
from xgboost import XGBRegressor
from lightgbm import LGBMRegressor,LGBMClassifier
import pickle
from pathlib import Path
from sklearn.base import clone

REGRESSION_MODELS = {
    "linear_regression": ("Linear Regression", LinearRegression()),
    "ridge": ("Ridge Regression", Ridge()),
    "lasso": ("Lasso Regression", Lasso()),
    "elastic_net": ("Elastic Net", ElasticNet()),
    "decision_tree": ("Decision Tree", DecisionTreeRegressor(random_state=42)),
    "random_forest": ("Random Forest", RandomForestRegressor(random_state=42)),
    "gradient_boosting": ("Gradient Boosting", GradientBoostingRegressor(random_state=42)),
    "knn": ("K-Nearest Neighbors", KNeighborsRegressor()),
    "svm": ("Support Vector Regressor", SVR()),
    "xgboost": ("XGBoost", XGBRegressor(random_state=42, verbosity=0)),
    "lightgbm": ("LightGBM", LGBMRegressor(random_state=42, verbosity=-1)),
}

CLASSIFICATION_MODELS = {
    "random_forest": ("Random Forest", RandomForestClassifier(random_state=42)),
    "logistic_regression": ("Logistic Regression", LogisticRegression(max_iter=1000)),
    "decision_tree": ("Decision Tree", DecisionTreeClassifier(random_state=42)),
    "knn": ("K-Nearest Neighbors", KNeighborsClassifier()),
    "svm": ("Support Vector Machine", SVC()),
    "naive_bayes": ("Naive Bayes", GaussianNB()),
    "gradient_boosting": ("Gradient Boosting", GradientBoostingClassifier(random_state=42)),
    "extra_trees": ("Extra Trees", ExtraTreesClassifier(random_state=42)),
    "adaboost": ("AdaBoost", AdaBoostClassifier(random_state=42)),
    "sgd": ("SGD Classifier", SGDClassifier(random_state=42)),
    "xgboost": ("XGBoost", XGBClassifier(random_state=42, verbosity=0, eval_metric="logloss")),
    "lightgbm": ("LightGBM", LGBMClassifier(random_state=42, verbosity=-1)),
}






def training(x):
    z=preprocessors(x)
    #print("traning will start from here",z)

    lbe=LabelEncoder()
    if z['target'].dtype!="int64" and z['target'].dtype!="float64":
        z['target']=lbe.fit_transform(z['target'])
    #print(z['target'])        
    #print(z['target'].dtype)

    x_train, x_test, y_train, y_test = train_test_split(
        z['features'],
        z['target'],
        test_size=z.get('test_size', 0.2),
        random_state=z.get('random_state', 42),
    )
    preprocessor = z['preprocessor']
    models_dir = Path(__file__).resolve().parents[1] / "models"

    if z['model_type'] == 'regression':
        save_dir = models_dir / "regression_models"
        save_dir.mkdir(parents=True, exist_ok=True)
        res = {}
        for i, (_label, estimator) in REGRESSION_MODELS.items():
            pipeline = Pipeline(steps=[
                ("preprocessor", clone(preprocessor)),
                ("model", clone(estimator)),
            ])
            pipeline.fit(x_train, y_train)
            y_pred = pipeline.predict(x_test)
            res[i] = {
                "r2": float(r2_score(y_test, y_pred)),
                "mse": float(mean_squared_error(y_test, y_pred)),
            }
            model_path = save_dir / f"{i}.pkl"
            with open(model_path, "wb") as f:
                pickle.dump(pipeline, f)
        return res

    else:
        save_dir = models_dir / "classification_models"
        save_dir.mkdir(parents=True, exist_ok=True)
        res = {}
        for i, (_label, estimator) in CLASSIFICATION_MODELS.items():
            pipeline = Pipeline(steps=[
                ("preprocessor", clone(preprocessor)),
                ("model", clone(estimator)),
            ])
            pipeline.fit(x_train, y_train)
            y_pred = pipeline.predict(x_test)
            acc = float(accuracy_score(y_test, y_pred))
            print({
                "model": i,
                "Accuracy": acc,
            })
            model_path = save_dir / f"{i}.pkl"
            with open(model_path, "wb") as f:
                pickle.dump(pipeline, f)
            res[i] = acc
        return res  
    
    #print("done")












 