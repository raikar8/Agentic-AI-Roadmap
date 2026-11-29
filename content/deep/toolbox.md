# The industry toolbox (checked 29 Nov 2026)

These are the tools you'll see in job descriptions, grouped by job. Versions and features change monthly, so
before you quote one in an interview, open its docs (linked). **You don't need all of them.** You built the core
ideas yourself in `agentlab/`. Each tool below is one packaging of those ideas.

## Agent frameworks and SDKs

| Tool | What it is | Pick it when | Docs |
|---|---|---|---|
| **Claude Agent SDK** | Claude Code's agent loop, tools, subagents, hooks, permissions and MCP as a Python/TS library | You build on Claude and want a battle-tested harness | [Python reference](https://platform.claude.com/docs/en/agent-sdk/python) |
| **Claude Code** | Agentic coding tool (terminal, IDE, desktop, web); skills, subagents, hooks, plugins, headless `claude -p` | Your daily driver for building everything here | [Features overview](https://code.claude.com/docs/en/features-overview) |
| **OpenAI Agents SDK** | Lightweight agents with tools, handoffs, guardrails, sessions, tracing, plus voice/realtime support | OpenAI-first stacks; handoff-style multi-agent | [Docs](https://openai.github.io/openai-agents-python/) |
| **LangGraph** | Low-level state graphs with durable execution, checkpoints and human-in-the-loop interrupts (1.0 in Oct 2025) | Long or paused runs, complex control flow, any model | [LangChain blog](https://blog.langchain.com/langchain-langgraph-1dot0) |
| **Google ADK** | Open-source, code-first, model-agnostic toolkit; A2A delegation; Python, TS, Go, Java | Google Cloud / Gemini shops; multi-agent with A2A | [adk-docs](https://github.com/google/adk-docs) |
| **Microsoft Agent Framework** | Successor to AutoGen and Semantic Kernel, .NET and Python, MCP and A2A | Azure / .NET enterprises | [Migration guide](https://devblogs.microsoft.com/agent-framework/migrate-your-semantic-kernel-and-autogen-projects-to-microsoft-agent-framework-release-candidate/) |
| **Pydantic AI** | Typed agent framework: validated outputs, dependencies, evals, durable execution integrations | You care about types and validation in Python | [Docs](https://pydantic.dev/docs/ai/overview/) |
| **CrewAI** | Agents, crews and flows with guardrails and memory | Fast role-based multi-agent prototypes | [Docs](https://docs.crewai.com/) |
| **LlamaIndex** | Data/RAG-centric framework; event-driven Workflows for agents | Retrieval-heavy, document-heavy agents | [Agents](https://developers.llamaindex.ai/python/framework/use_cases/agents/) |
| **smolagents** | Small Hugging Face library where agents write Python code as actions (CodeAct style) | Open models, code-action agents, reading a tiny codebase | [Docs](https://huggingface.co/docs/smolagents/index) |
| **DSPy** | Declarative LM programs optimised against a metric | You have a metric and want prompts optimised for you | [Paper](https://arxiv.org/abs/2310.03714) |

## Protocols

| Protocol | What it standardises | Docs |
|---|---|---|
| **MCP** (spec 2026-07-28) | Agent ↔ tools, resources and prompts over JSON-RPC | [Specification](https://modelcontextprotocol.io/specification/2026-07-28) |
| **A2A** (v1.0) | Agent ↔ agent: agent cards, tasks, messages | [a2a-protocol.org](https://a2a-protocol.org/) |
| **OpenTelemetry GenAI conventions** | Standard span attributes for LLM and agent traces | [semantic-conventions-genai](https://github.com/open-telemetry/semantic-conventions-genai) |

## Voice-agent stack (the target role)

| Tool | What it is | Docs |
|---|---|---|
| **Pipecat** | Open-source Python framework for real-time voice and multimodal pipelines (STT → LLM → TTS, transports, interruptions) | [GitHub](https://github.com/pipecat-ai/pipecat) |
| **LiveKit Agents** | Open-source agent framework on LiveKit's WebRTC stack: sessions, turn detection, interruptions, telephony | [Voice agents](https://docs.livekit.io/agents/voice-agent) |
| Provider realtime / speech-to-speech APIs | Lowest-latency path; less control and visibility (week 11 trade-offs) | see each provider's docs |
| Hosted voice platforms (e.g. Vapi, Retell) | Managed pipelines with telephony; you configure rather than build | see each vendor's docs |

## Observability and evals

| Tool | What it is | Docs |
|---|---|---|
| **Langfuse** | Open-source (MIT) tracing, evals, prompt management; self-hostable; OTel | [Docs](https://langfuse.com/docs) |
| **LangSmith** | Tracing, datasets, offline/online evals, annotation queues | [Evaluation](https://docs.langchain.com/langsmith/evaluation-concepts) |
| **Arize Phoenix** | Open-source tracing (OpenTelemetry/OpenInference), evals, experiments | [GitHub](https://github.com/Arize-ai/phoenix) |
| **Inspect** (UK AI Security Institute) | Open-source eval framework with agents, tools, sandboxes and many prebuilt evals | [inspect.aisi.org.uk](https://inspect.aisi.org.uk/) |

## What to learn first, for a Voice Agents engineer role (this course's opinion)

1. **Your own loop** (`agentlab`, weeks 1–3). This is what lets you debug any framework.
2. **Claude Code and the Claude Agent SDK** (Claude track). You use them every day to build the rest.
3. **Pipecat *or* LiveKit Agents**, end to end, with your own latency measurements (weeks 10–12). Pick one and go
   deep. Interviewers care that you measured p50/p95 voice-to-voice latency, not which logo you used.
4. **MCP**: one real server (ResearchCrew ships one) and one client.
5. **One durable-execution framework** (LangGraph) and **one tracing tool** (Langfuse or Phoenix), enough to
   discuss trade-offs.

Everything else, learn on demand from the docs above.
