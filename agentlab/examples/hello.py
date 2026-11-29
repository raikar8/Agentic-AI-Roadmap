"""Week 1 · your first Claude call through agentlab.

PowerShell:
    $env:ANTHROPIC_API_KEY = "sk-ant-..."     # or put it in a .env you never commit
    python -m agentlab.examples.hello
Without a key it runs offline with a scripted model so you can still see the shapes.
"""
import os

from agentlab.cost import usage_cost
from agentlab.llm import default_llm, reply, user


def main() -> None:
    llm = default_llm(lambda m, s, t: reply("(offline) An agent is an LLM using tools in a loop, deciding its own next step."))
    r = llm.complete([user("In one sentence: what is an AI agent?")], system="Be precise and brief.", max_tokens=200)
    print("model:      ", r.model or getattr(llm, "model", "scripted"))
    print("stop_reason:", r.stop_reason)
    print("reply:      ", r.text)
    print(f"usage:       in={r.usage.input_tokens} out={r.usage.output_tokens}")
    if os.environ.get("ANTHROPIC_API_KEY"):
        print(f"cost:        ${usage_cost(r.usage, r.model):.6f}")


if __name__ == "__main__":
    main()
