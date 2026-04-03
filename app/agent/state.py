from typing import TypedDict


class AgentState(TypedDict):
    query: str
    country: str | None
    fields: list[str]
    raw_data: dict | None
    answer: str | None
    error: str | None
