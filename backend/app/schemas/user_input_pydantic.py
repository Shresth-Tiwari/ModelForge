from pydantic import BaseModel,Field,field_validator
from typing import Literal,Annotated,List
from backend.app.preprocessing.data_info import get_dataset_info


class user_input(BaseModel):
    model_type:Annotated[Literal['regression','classification'],Field(...)]
    encoding: Annotated[Literal["onehot", "label"],Field(...)]
    scaling:Annotated[Literal["standard", "minmax"],Field(...)]
    target_col:Annotated[int,Field(...,ge=0)]
    columns_to_skip:Annotated[List[int],Field(default=[])]
    

