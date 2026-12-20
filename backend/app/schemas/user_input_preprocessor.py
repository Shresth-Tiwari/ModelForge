from pydantic import BaseModel,Field
from typing import Literal,Annotated

class user_input(BaseModel):
    model_type:Annotated[Literal['regression','classification','clustering'],Field(...)]
    encoding: Annotated[Literal["onehot", "label"],Field(...)]
    scaling:Annotated[Literal["standard", "minmax"],Field(...)]
