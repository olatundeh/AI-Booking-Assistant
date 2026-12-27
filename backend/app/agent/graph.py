from langgraph.graph import StateGraph, START, END
from langgraph.graph import MessagesState
from langgraph.checkpoint.memory import InMemorySaver

from app.agent.model import get_model

model = get_model()


def assistant(state: MessagesState):
    response = model.invoke(state["messages"])

    return {
        "messages": [response]
    }


builder = StateGraph(MessagesState)

builder.add_node("assistant", assistant)

builder.add_edge(START, "assistant")
builder.add_edge("assistant", END)

graph = builder.compile(
    checkpointer=InMemorySaver()
)


if __name__ == "__main__":
    config = {
        "configurable": {
            "thread_id": "demo-customer-001"
        }
    }

    result = graph.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": "My name is Olatunde."
                }
            ]
        },
        config=config,
    )

    result = graph.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": "What is my name?"
                }
            ]
        },
        config=config,
    )

    print(result["messages"][-1].content)