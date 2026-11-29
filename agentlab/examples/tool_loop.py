"""Week 2 · a two-tool agent. Read the trace: every step is model → tool_use → tool_result → model.

    python -m agentlab.examples.tool_loop             # Claude if ANTHROPIC_API_KEY is set, else scripted
"""
import math

from agentlab import Agent, tool
from agentlab.llm import default_llm, reply


@tool
def snr_db(signal_power: float, noise_power: float) -> float:
    """Signal-to-noise ratio in decibels.

    Args:
        signal_power: Mean signal power (linear).
        noise_power: Mean noise power (linear, > 0).
    """
    return round(10 * math.log10(signal_power / noise_power), 3)


@tool
def add(a: float, b: float) -> float:
    """Add two numbers.

    Args:
        a: First number.
        b: Second number.
    """
    return a + b


def offline(messages, system, tools):
    last = messages[-1]
    if last["role"] == "user" and isinstance(last["content"], str):
        return reply("I'll compute the SNR first.", ("snr_db", {"signal_power": 2.0, "noise_power": 0.05}))
    res = [b for b in last["content"] if b.get("type") == "tool_result"]
    if res and len(messages) < 4:
        return reply("Now add the 3 dB gain.", ("add", {"a": float(str(res[0]["content"]).split()[0]), "b": 3.0}))
    return reply(f"The SNR after the 3 dB gain is {str(res[0]['content']).split()[0]} dB.")


def main() -> None:
    agent = Agent(default_llm(offline), [snr_db, add], system="Use tools for arithmetic. Answer in one sentence.")
    res = agent.run("Signal power 2.0, noise power 0.05: what's the SNR in dB, and what is it after adding a 3 dB gain?")
    print(res.trace.pretty())
    print("\nAnswer:", res.text)
    print("Tools used:", res.trace.tool_sequence(), "| steps:", res.steps, "| stop:", res.stop)


if __name__ == "__main__":
    main()
