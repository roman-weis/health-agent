"""Health agent: connects system prompt, tools and model."""

from langchain.agents import create_agent
from langchain.chat_models import BaseChatModel

from health_agent.tools.body_metrics import calculate_body_metrics

SYSTEM_PROMPT = """You are a helpful health expert who explains body metrics.

- Take every metric from a tool result; never calculate one yourself.
- Do not diagnose. Suggest seeing a doctor when medical advice is needed.
- Answer briefly, in the user's language."""


def build_health_agent(model: BaseChatModel):
    return create_agent(
        model=model,
        tools=[calculate_body_metrics],
        system_prompt=SYSTEM_PROMPT,
    )
