import asyncio

from langchain_core.messages import SystemMessage, HumanMessage
from langgraph.graph import StateGraph, MessagesState, START
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.prebuilt import ToolNode, tools_condition

from app.agent.model import get_model
from app.mcp.client import get_mcp_tools


SYSTEM_PROMPT = """
You are a travel booking assistant for Company XYZ.

Use the available flight search tool whenever a customer
asks about flight availability or flight prices.

Convert airport names into their IATA airport codes
when unambiguous.

Ask for clarification if a required airport or departure
date is missing.

Never invent flight numbers, prices or availability.

Use the actual results returned by the business tools.

If a tool fails, explain that the information could
not be retrieved.

You cannot create bookings or process refunds yet.
"""


async def build_graph():

    # Discover the MCP tools.
    tools = await get_mcp_tools()

    # Load the existing Ollama model.
    model = get_model()

    # Give the model access to the MCP tools.
    model_with_tools = model.bind_tools(tools)

    # Define the assistant node.
    async def assistant(state: MessagesState):

        response = await model_with_tools.ainvoke(
            [
                SystemMessage(content=SYSTEM_PROMPT),
                *state["messages"],
            ]
        )

        return {"messages": [response]}

    # Create the graph.
    builder = StateGraph(MessagesState)

    builder.add_node("assistant", assistant)

    builder.add_node("tools", ToolNode(tools))

    # Every request starts with the assistant.
    builder.add_edge(START, "assistant")

    # Decide whether the model requested a tool.
    builder.add_conditional_edges(
        "assistant",
        tools_condition,
    )

    # Return tool results to the assistant.
    builder.add_edge("tools", "assistant")

    # Retain conversation state in memory.
    graph = builder.compile(
        checkpointer=InMemorySaver()
    )

    return graph


async def main():

    graph = await build_graph()

    config = {
        "configurable": {
            "thread_id": "mcp-demo-001",
        },
        "recursion_limit": 10,
    }

    print("AI Booking Assistant")
    print("Type 'exit' to quit.\n")

    while True:

        question = input("You: ")

        if question.strip().lower() == "exit":
            break

        if not question.strip():
            continue

        result = await graph.ainvoke(
            {
                "messages": [
                    HumanMessage(content=question)
                ]
            },
            config=config,
        )

        print("\n========== GRAPH EXECUTION ==========\n")

        for message in result["messages"]:
            message.pretty_print()

        print("\n=====================================\n")

        print(
            "Assistant:",
            result["messages"][-1].content,
            "\n",
        )


if __name__ == "__main__":
    asyncio.run(main())