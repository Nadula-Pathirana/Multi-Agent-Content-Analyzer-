from pydantic import BaseModel, ConfigDict


class AppModel(BaseModel):
    """Base class for every model in the project."""

    model_config = ConfigDict(extra="forbid")
