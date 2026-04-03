import httpx

from app.config import settings

# Maps user-facing field names to REST Countries API response keys
FIELD_MAP: dict[str, str] = {
    "population": "population",
    "capital": "capital",
    "currency": "currencies",
    "currencies": "currencies",
    "language": "languages",
    "languages": "languages",
    "flag": "flags",
    "flags": "flags",
    "region": "region",
    "subregion": "subregion",
    "area": "area",
    "timezone": "timezones",
    "timezones": "timezones",
    "name": "name",
}

BASE_URL = "https://restcountries.com/v3.1"


class CountryNotFoundError(Exception):
    pass


class CountryAPIClient:
    async def fetch(self, country: str, fields: list[str]) -> dict:
        api_fields = list({FIELD_MAP.get(f.lower(), f) for f in fields})
        if "name" not in api_fields:
            api_fields.append("name")

        async with httpx.AsyncClient(timeout=settings.httpx_timeout) as client:
            response = await client.get(
                f"{BASE_URL}/name/{country}",
                params={"fields": ",".join(api_fields)},
            )

        if response.status_code == 404:
            raise CountryNotFoundError(country)

        response.raise_for_status()

        data = response.json()
        if not isinstance(data, list) or len(data) == 0:
            raise ValueError("Unexpected response shape from REST Countries API")

        return data[0]
