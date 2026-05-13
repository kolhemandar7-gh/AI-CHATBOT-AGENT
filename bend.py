
from dotenv import load_dotenv
load_dotenv()

from pydantic import BaseModel
from typing import List
from fastapi import FastAPI

from langchain_groq import ChatGroq

from main import GROQ_API_KEY, get_response_from_ai_agent

app = FastAPI(title="AI Agent API")


class RequestState(BaseModel):
    model_name: str
    model_provider: str
    system_prompt: str
    messages: List[str]
    allow_search: bool


# ALLOWED_MODELS = [
#     "llama-3.1-8b-instant",
#     "gpt-4o"
# ]

ALLOWED_MODELS = [
    "llama-3.1-8b-instant",
    "llama3-70b-8192",
    "mixtral-8x7b-32768"
]


@app.get("/")
def home():
    return {"message": "FastAPI server is running"}


@app.post("/chat")
def chat_endpoint(request: RequestState):

    if request.model_name not in ALLOWED_MODELS:
        return {
            "error": f"Model {request.model_name} is not allowed."
        }

    try:

        llm = ChatGroq(
            model=request.model_name,
            groq_api_key=GROQ_API_KEY
        )

        response = get_response_from_ai_agent(
            llm=llm,
            query=request.messages[0],
            allow_search=request.allow_search,
            system_prompt=request.system_prompt,
            model_provider=request.model_provider,
            model_name=request.model_name
        )

        return {"response": response}

    except Exception as e:
        print(f"Backend Error: {e}")
        return {"error": str(e)}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        app,
        host="127.0.0.1",
        port=8000
    )