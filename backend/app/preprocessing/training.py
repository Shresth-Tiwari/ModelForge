from sklearn.preprocessing import OneHotEncoder,StandardScaler,LabelEncoder,MinMaxScaler
from sklearn.compose import ColumnTransformer
from sklearn.model_selection import train_test_split
from sklearn.ensemble import (
    RandomForestClassifier,
    GradientBoostingClassifier,
    ExtraTreesClassifier,
    AdaBoostClassifier,RandomForestRegressor,GradientBoostingRegressor
)

from sklearn.linear_model import (
    LogisticRegression,
    SGDClassifier
)

from sklearn.tree import DecisionTreeClassifier,DecisionTreeRegressor
from sklearn.neighbors import KNeighborsClassifier,KNeighborsRegressor
from sklearn.svm import SVC,SVR
from sklearn.naive_bayes import GaussianNB

from sklearn.linear_model import LinearRegression,Ridge,Lasso,ElasticNet

from sklearn.pipeline import Pipeline
from xgboost import XGBRegressor
from lightgbm import LGBMRegressor

import pickle






from backend.app.preprocessing.data_info import preprocessors

def traning(x):
    z=preprocessors(x)
    print("traning will start from here",z)

    lbe=LabelEncoder()
    if z['target'].dtype!="int64" or z['target'].dtype=="float64":
        z['target']=lbe.fit_transform(z['target'])
    print(z['target'])        
    print(z['target'].dtype)

    x_train,x_test,y_train,y_test=train_test_split(z['features'],z['target'],test_size=0.2,random_state=42)   #take user input here
    preprocessor = ColumnTransformer(
    transformers=[
        ("cat", z['encoder'], z['cat_features']),
        ("num", z['scaler'],z["num_features"])
    ]
)
    REGRESSION_MODELS = {
    "linear_regression": LinearRegression(),
    "ridge": Ridge(),
    "lasso": Lasso(),
    "elastic_net": ElasticNet(),
    "decision_tree": DecisionTreeRegressor(random_state=42),
    "random_forest": RandomForestRegressor(random_state=42),
    "gradient_boosting": GradientBoostingRegressor(random_state=42),
    "knn": KNeighborsRegressor(),
    "svm": SVR(),
    "xgboost": XGBRegressor(random_state=42),
    "lightgbm": LGBMRegressor(random_state=42)
}
    
    
    
    classification_models={
    "random_forest": RandomForestClassifier(random_state=42),
    "logistic_regression": LogisticRegression(max_iter=1000),
    "decision_tree": DecisionTreeClassifier(random_state=42),
    "knn": KNeighborsClassifier(),
    "svm": SVC(),
    "naive_bayes": GaussianNB(),
    "gradient_boosting": GradientBoostingClassifier(random_state=42),
    "extra_trees": ExtraTreesClassifier(random_state=42),
    "adaboost": AdaBoostClassifier(random_state=42),
    "sgd": SGDClassifier(random_state=42)
}
    if z['model_type']=='regression':
        for i in REGRESSION_MODELS:
            pipeline=Pipeline(steps=[
                ("preprocessor",preprocessor),
                ("model",REGRESSION_MODELS[i])]
                )
            pipeline.fit(x_train,y_train)
            model_path=f"/backend/app/preprocessing/MODELS/{z[i]}.pkl"
            with open(model_path ,"wb") as f:
                pickle.dump(pipeline,f)
    
    print("done")
            












 