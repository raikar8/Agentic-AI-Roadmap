"""Week 7: the Surveyor's search step on the Claude Agent SDK (pip install claude-agent-sdk).

The SDK runs Claude Code's agent loop; custom tools are exposed as an in-process MCP server. Names below follow
the SDK reference (https://platform.claude.com/docs/en/agent-sdk/python) — check it if a name has changed.
Compare with surveyor.agentic_search (your own loop): lines of code, control, traces, cost.
"""
import asyncio
import json

from ..sources import FixtureSource

SRC = FixtureSource()


async def main(question: str = "complex-spectrum speech enhancement") -> None:
    from claude_agent_sdk import ClaudeAgentOptions, create_sdk_mcp_server, query, tool

    @tool("search_papers", "Search the paper index by keywords; returns id, title, year.", {"query": str})
    async def search_papers(args):
        hits = [{"id": p.id, "title": p.title, "year": p.year} for p in SRC.search(args["query"], 6)]
        return {"content": [{"type": "text", "text": json.dumps(hits)}]}

    server = create_sdk_mcp_server(name="crew", version="0.1.0", tools=[search_papers])
    options = ClaudeAgentOptions(
        system_prompt="You are the Surveyor. Search with varied queries, then list relevant paper ids. Never invent ids.",
        mcp_servers={"crew": server}, allowed_tools=["mcp__crew__search_papers"], max_turns=8)
    async for message in query(prompt=question, options=options):
        print(message)


if __name__ == "__main__":
    asyncio.run(main())
