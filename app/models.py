from pydantic import BaseModel


class QueryRequest(BaseModel):
    question: str


class QueryResponse(BaseModel):
    answer: str
    country: str | None = None
    fields: list[str] = []
    error: str | None = None
