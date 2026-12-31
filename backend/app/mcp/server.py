import sys
import os
from pathlib import Path

import httpx
from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP


# Load the .env file from the project root.
BASE_DIR = Path(__file__).resolve().parents[3]

load_dotenv(BASE_DIR / ".env")


# Initialize the MCP server.
mcp = FastMCP("booking-tools")


BUSINESS_API_URL = os.getenv(
    "BUSINESS_API_URL",
    "http://127.0.0.1:8001",
).rstrip("/")


@mcp.tool()
async def search_flights(
    origin: str,
    destination: str,
    departure_date: str,
) -> dict:
    """
    Search available flights for a route and departure date.

    Args:
        origin: Three-letter IATA airport code, e.g. LHR.
        destination: Three-letter IATA airport code, e.g. LOS.
        departure_date: Departure date in YYYY-MM-DD format.

    Returns:
        Available flights, prices and seat availability.
    """

    print(
        f"[MCP DEBUG] Business API URL: {BUSINESS_API_URL}",
        file=sys.stderr,
    )

    print(
        f"[MCP DEBUG] origin={origin}, "
        f"destination={destination}, "
        f"departure_date={departure_date}",
        file=sys.stderr,
    )

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(
                f"{BUSINESS_API_URL}/api/flights",
                params={
                    "origin": origin.upper(),
                    "destination": destination.upper(),
                    "departure_date": departure_date,
                },
            )

            response.raise_for_status()

            return {"data": response.json()}

    except httpx.HTTPStatusError as exc:
        print(
            f"[MCP ERROR] HTTP {exc.response.status_code}: "
            f"{exc.response.text}",
            file=sys.stderr,
        )

        raise RuntimeError(
            f"Business API returned HTTP "
            f"{exc.response.status_code}"
        ) from exc

    except httpx.RequestError as exc:
        print(
            f"[MCP ERROR] {type(exc).__name__}: {exc}",
            file=sys.stderr,
        )

        raise RuntimeError(
            f"Unable to connect to the Business API "
            f"at {BUSINESS_API_URL}: "
            f"{type(exc).__name__}: {exc}"
        ) from exc


if __name__ == "__main__":
    mcp.run(transport="stdio")