import os
from pathlib import Path

from dotenv import load_dotenv
from langchain_ollama import ChatOllama

load_dotenv(Path(__file__).resolve().parents[3] / ".env")


def get_model():
    return ChatOllama(
        model=os.getenv("LLM_MODEL", "qwen2.5:7b"),
        base_url=os.getenv(
            "OLLAMA_BASE_URL",
            "http://localhost:11434",
        ),
        temperature=0,
    )


if __name__ == "__main__":
    model = get_model()

    response = model.invoke(
        "Explain LangGraph in three sentences."
    )

    print(response.content)