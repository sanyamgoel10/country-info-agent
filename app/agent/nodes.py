import httpx
from langchain_core.messages import HumanMessage, SystemMessage
from pydantic import BaseModel

from app.agent.api_client import CountryAPIClient, CountryNotFoundError
from app.agent.state import AgentState
from app.config import get_llm


class ParsedIntent(BaseModel):
    country: str
    fields: list[str]


async def parse_intent(state: AgentState) -> AgentState:
    llm = get_llm()
    structured_llm = llm.with_structured_output(ParsedIntent)

    try:
        result: ParsedIntent = await structured_llm.ainvoke(
            [
                SystemMessage(
                    content=(
                        "Extract the country name and list of data fields from the user's question.\n"
                        "Choose fields from: population, capital, currency, language, flag, "
                        "region, area, timezone, name.\n"
                        "If the user asks generally about a country with no specific fields, "
                        'return fields=["capital", "population", "currency"].\n'
                        "If no country is identifiable, return country as an empty string."
                    )
                ),
                HumanMessage(content=state["query"]),
            ]
        )
    except Exception as exc:
        return {**state, "error": f"Failed to parse question: {exc}"}

    if not result.country.strip():
        return {**state, "error": "Could not identify a country in the question."}

    return {**state, "country": result.country, "fields": result.fields}


async def fetch_country_data(state: AgentState) -> AgentState:
    client = CountryAPIClient()
    try:
        data = await client.fetch(state["country"], state["fields"])
    except CountryNotFoundError:
        return {**state, "error": f"Country '{state['country']}' not found.", "raw_data": None}
    except httpx.TimeoutException:
        return {**state, "error": "Could not reach the countries data service.", "raw_data": None}
    except Exception:
        return {
            **state,
            "error": "Received unexpected data from the countries service.",
            "raw_data": None,
        }

    return {**state, "raw_data": data}


async def synthesize_answer(state: AgentState) -> AgentState:
    llm = get_llm()
    message = await llm.ainvoke(
        [
            SystemMessage(
                content=(
                    "You answer questions about countries using only the provided data.\n"
                    "Do not invent or assume any facts not present in the data.\n"
                    "Be concise and direct."
                )
            ),
            HumanMessage(
                content=(
                    f"Question: {state['query']}\n\n"
                    f"Country data:\n{state['raw_data']}\n\n"
                    "Answer the question using only the data above."
                )
            ),
        ]
    )
    return {**state, "answer": message.content}


def error_handler(state: AgentState) -> AgentState:
    return {**state, "answer": state["error"]}
