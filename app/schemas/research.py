from pydantic import BaseModel, Field , field_validator , ConfigDict


class ResearchRequest(BaseModel):
    query: str = Field(
        min_length=3,
        max_length=1000,
        description="Research question"
    )

    @field_validator("query")
    @classmethod
    def validate_query(cls, value: str) -> str:
        value = value.strip()

        if not value:
            raise ValueError("Query cannot be empty or whitespace only")

        if len(value) < 3:
            raise ValueError("Query must contain at least 3 characters")

        return value

class Source(BaseModel):
    title: str
    url: str
    content: str

    model_config = ConfigDict(from_attributes=True)

class ResearchResponse(BaseModel):
    answer: str
    sources: list[Source] = Field(default_factory=list)

    model_config = ConfigDict(from_attributes=True)

class SourceHistoryResponse(BaseModel):
    id : int
    title : str
    url: str
    
    model_config = ConfigDict(from_attributes=True)


class ResearchHistoryResponse(BaseModel):
    id: int
    query: str
    answer: str
    sources: list[SourceHistoryResponse] = Field(default_factory=list)

    model_config = ConfigDict(from_attributes=True)


class ResearchDetailResponse(BaseModel):
    id: int
    query: str
    answer: str
    sources: list[Source] = Field(default_factory=list)
    model_config = ConfigDict(from_attributes=True)