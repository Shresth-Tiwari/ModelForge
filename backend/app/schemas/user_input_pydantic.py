from pydantic import BaseModel,Field,field_validator
from typing import Literal,Annotated
from app.preprocessing.data_info import df_col_nums

class user_input(BaseModel):
    model_type:Annotated[Literal['regression','classification','clustering'],Field(...)]
    encoding: Annotated[Literal["onehot", "label"],Field(...)]
    scaling:Annotated[Literal["standard", "minmax"],Field(...)]
    target_col:Annotated[int,Field(...,ge=1,le=df_col_nums)]
