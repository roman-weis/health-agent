"""Command line entry point: ask the health agent one question."""

import argparse

from health_agent.agents.health import build_health_agent
from health_agent.llm import get_chat_model


def main() -> None:
    parser = argparse.ArgumentParser(description="Ask the health agent a question.")
    parser.add_argument("question")
    question = parser.parse_args().question

    agent = build_health_agent(get_chat_model())
    inputs = {"messages": [{"role": "user", "content": question}]}
    for chunk in agent.stream(inputs, stream_mode="updates"):
        for update in chunk.values():
            for message in update["messages"]:
                for call in getattr(message, "tool_calls", []):
                    print(f"[tool call] {call['name']} {call['args']}")
                if message.text:
                    print(f"[{message.type}] {message.text}")


if __name__ == "__main__":
    main()
