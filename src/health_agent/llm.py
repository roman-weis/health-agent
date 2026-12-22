"""Erzeugt das Chat-Modell. Einzige Stelle, die den LLM-Anbieter kennt."""

from langchain_openai import ChatOpenAI


def get_model():
    model = ChatOpenAI(model="gpt-6.2-sol")
    return model
