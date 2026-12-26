from pydantic import BaseModel


class SdkRow(BaseModel):
    id: int
    label: str


class SdkResponse(BaseModel):
    sdks: list[SdkRow]


class MatrixResponse(BaseModel):
    labels: list[str]
    values: list[int]


class ExampleResponse(BaseModel):
    labels: list[str]
