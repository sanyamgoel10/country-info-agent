# Country Information Agent

An AI agent that answers natural language questions about countries using public data.

## Architecture

```
POST /query → FastAPI → LangGraph agent
                            ├─ parse_intent       (LLM: extract country + fields)
                            ├─ fetch_country_data (REST Countries API)
                            └─ synthesize_answer  (LLM: generate response)
```

**Agent flow:** Three-node linear LangGraph graph. The intent node uses structured LLM output to extract the country name and requested data fields. The fetch node calls the REST Countries API and filters the response to only the relevant fields. The synthesis node generates a grounded natural language answer. Any node failure routes to a deterministic `error_handler` that returns a plain-English message — the API always responds with HTTP 200.

## Setup

```bash
# Requires Python 3.11+
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

cp .env.example .env
# Edit .env and add your API key
```

## Run

```bash
uvicorn app.main:app --reload
```

## Query

```bash
# Capital question
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{"question": "What is the capital of France?"}'

# Currency question
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{"question": "What currency does Japan use?"}'

# Multi-field question
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{"question": "What is the capital and population of Brazil?"}'
```

**Response shape:**
```json
{
  "answer": "The capital of France is Paris.",
  "country": "France",
  "fields": ["capital"],
  "error": null
}
```

## Configuration

| Variable | Default | Description |
|---|---|---|
| `LLM_PROVIDER` | `openai` | `openai` or `anthropic` |
| `LLM_MODEL` | `gpt-4o` | Model name within the provider |
| `OPENAI_API_KEY` | — | Required if using OpenAI |
| `ANTHROPIC_API_KEY` | — | Required if using Anthropic |
| `HTTPX_TIMEOUT` | `5.0` | REST Countries API timeout in seconds |

## Testing

```bash
pytest -v
```

## Known Limitations

- **Single country per query** — "Compare France and Germany" will only process one country.
- **No caching** — Every request hits the REST Countries API. A TTL cache would reduce latency in production.
- **LLM field mapping** — The model interprets field intent; vague questions may map to unexpected API fields.
- **External API dependency** — No fallback if restcountries.com is unavailable.
- **Two LLM calls per request** — parse + synthesize adds ~1–3s latency depending on model.
