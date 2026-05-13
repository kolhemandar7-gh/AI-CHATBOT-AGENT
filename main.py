
from dotenv import load_dotenv
load_dotenv()
from pathlib import Path
import os

env_path = Path(__file__).parent / ".env"

# print("ENV PATH:", env_path)

load_dotenv(dotenv_path=env_path, override=True)

GROQ_API_KEY = os.environ.get("GROQ_API_KEY")
TAVILY_API_KEY = os.environ.get("TAVILY_API_KEY")

from langchain_groq import ChatGroq
from langchain_tavily import TavilySearch
from langgraph.prebuilt import create_react_agent
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.messages.ai import AIMessage


def get_response_from_ai_agent(
    llm,
    query,
    allow_search,
    system_prompt,
    model_provider,
    model_name
):

    if model_provider == "Groq":
        llm = ChatGroq(
            model=model_name,
            groq_api_key=GROQ_API_KEY
        )

    tools = [TavilySearch(max_results=2)] if allow_search else []

    agent = create_react_agent(llm, tools)

    state = {
        "messages": [
            SystemMessage(content=system_prompt),
            HumanMessage(content=query)
        ]
    }

    response = agent.invoke(state)

    messages = response.get("messages")

    ai_messages = [
        message.content
        for message in messages
        if isinstance(message, AIMessage)
    ]

    return ai_messages[-1]

