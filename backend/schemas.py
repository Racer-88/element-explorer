from pydantic import BaseModel, ConfigDict, Field


class ElementIn(BaseModel):
    # Pydantic validates both POST and PUT request bodies.
    model_config = ConfigDict(str_strip_whitespace=True)

    atomic_number: int = Field(ge=1, le=118)
    name: str = Field(min_length=1, max_length=50)
    symbol: str = Field(pattern=r"^[A-Z][a-z]{0,2}$")
    atomic_mass: float = Field(gt=0, allow_inf_nan=False)
    category: str = Field(min_length=1, max_length=50)
    state: str = Field(min_length=1, max_length=50)
    notes: str = Field(default="", max_length=2000)


class ElementOut(ElementIn):
    # Read fields directly from a SQLAlchemy object.
    model_config = ConfigDict(from_attributes=True)
    id: int
