"""Erzeugt das Chat-Modell. Einzige Stelle, die den LLM-Anbieter kennt."""

from langchain.chat_models import BaseChatModel
from langchain_openai import ChatOpenAI

from health_agent import config


def get_chat_model() -> BaseChatModel:
    settings = config.get_settings()
    return ChatOpenAI(
        model=settings.openai_model,
        api_key=settings.openai_api_key,
        timeout=60,
        max_retries=2,
    )
