
import os

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

load_dotenv()


def get_chat_model(temperature: float = 0.0):
    """
    Initialize the OpenAI chat model for FinSight AI.
    """

    api_key = os.getenv("OPENAI_API_KEY")

    if not api_key or api_key == "your_openai_api_key":
        raise ValueError("OPENAI_API_KEY is missing from .env")

    return ChatOpenAI(
        model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
        temperature=temperature,
        api_key=api_key
    )
