from fastapi import FastAPI

from app.agent.graph import agent
from app.agent.state import AgentState
from app.models import QueryRequest, QueryResponse

app = FastAPI(title="Country Information Agent")


@app.post("/query", response_model=QueryResponse)
async def query(request: QueryRequest) -> QueryResponse:
    initial_state: AgentState = {
        "query": request.question,
        "country": None,
        "fields": [],
        "raw_data": None,
        "answer": None,
        "error": None,
    }
    result = await agent.ainvoke(initial_state)
    return QueryResponse(
        answer=result["answer"],
        country=result.get("country"),
        fields=result.get("fields", []),
        error=result.get("error"),
    )
