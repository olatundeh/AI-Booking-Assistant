import asyncio
import sys
from pathlib import Path

from langchain_mcp_adapters.client import MultiServerMCPClient


SERVER_PATH = Path(__file__).resolve().parent / "server.py"


def get_mcp_client():
    return MultiServerMCPClient(
        {
            "booking": {
                "transport": "stdio",
                "command": sys.executable,
                "args": [str(SERVER_PATH)],
            }
        }
    )


async def get_mcp_tools():
    client = get_mcp_client()

    tools = await client.get_tools()

    return tools


async def main():
    tools = await get_mcp_tools()

    print("Available MCP tools:")

    for tool in tools:
        print(f"- {tool.name}")

    search_tool = next(
        tool
        for tool in tools
        if tool.name == "search_flights"
    )

    result = await search_tool.ainvoke(
        {
            "origin": "LHR",
            "destination": "LOS",
            "departure_date": "2027-03-15",
        }
    )

    print("\nFlight search result:")
    print(result)


if __name__ == "__main__":
    asyncio.run(main())