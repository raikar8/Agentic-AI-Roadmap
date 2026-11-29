Primary sources per week. Every entry here was checked against its arXiv page, the publisher, or the author's own site (29 Nov 2026). Read at least one per week and write the five-line note (what changed · why it works · evidence · cost · one question). Prefer the first entry of each week if you only have time for one.

## W1
- [Building effective agents](https://www.anthropic.com/research/building-effective-agents) — Schluntz & Zhang, Anthropic Engineering 2024 (blog). The workflow-vs-agent distinction and the five composable patterns used all course long.
- [Levels of Autonomy for AI Agents](https://arxiv.org/abs/2506.12469) — Feng, McDonald & Zhang, arXiv 2025. Autonomy as a design choice: the user as operator, collaborator, consultant, approver or observer.
- [Position: Levels of AGI for Operationalizing Progress on the Path to AGI](https://arxiv.org/abs/2311.02462) — Morris et al. (Google DeepMind), ICML 2024. Separates capability from autonomy and ties autonomy levels to risk.
- [Taxonomy and Definitions for Terms Related to Driving Automation Systems (J3016)](https://www.sae.org/standards/content/j3016_202104/) — SAE International & ISO, SAE J3016 2021. The Level 0–5 driving-automation taxonomy the agent-autonomy ladder borrows from.
- [Not all AI-assisted programming is vibe coding (but vibe coding rocks)](https://simonwillison.net/2025/Mar/19/vibe-coding/) — S. Willison, simonwillison.net 2025 (blog). What "vibe coding" means (and does not mean), by the engineer who documented the term.
- [Chain-of-Thought Prompting Elicits Reasoning in Large Language Models](https://arxiv.org/abs/2201.11903) — Wei et al., NeurIPS 2022. Why letting the model write intermediate steps changes what it can solve.
- [Thinking (Claude API docs)](https://platform.claude.com/docs/en/build-with-claude/thinking) — Anthropic, Claude Platform docs 2026 (docs). Adaptive thinking, thinking blocks and why they are passed back unchanged.
- [Effort (Claude API docs)](https://platform.claude.com/docs/en/build-with-claude/effort) — Anthropic, Claude Platform docs 2026 (docs). output_config.effort: the main cost/latency/quality dial on current models.
- [Structured outputs (Claude API docs)](https://platform.claude.com/docs/en/build-with-claude/structured-outputs) — Anthropic, Claude Platform docs 2026 (docs). Guaranteed-shape JSON instead of regex over prose.

## W2
- [ReAct: Synergizing Reasoning and Acting in Language Models](https://arxiv.org/abs/2210.03629) — Yao et al., ICLR 2023. Interleaving reasoning with actions and observations: the ancestor of every agent loop.
- [How tool use works (Claude API docs)](https://platform.claude.com/docs/en/agents-and-tools/tool-use/how-tool-use-works) — Anthropic, Claude Platform docs 2026 (docs). Client tools, Anthropic-schema tools, server tools, and the stop_reason loop.
- [Writing effective tools for agents — with agents](https://www.anthropic.com/research/writing-tools-for-agents) — Anthropic Engineering, 2025 (blog). Tool design as interface design: naming, descriptions, token-efficient results, evaluating tools.
- [SWE-agent: Agent-Computer Interfaces Enable Automated Software Engineering](https://arxiv.org/abs/2405.15793) — Yang et al., NeurIPS 2024. The agent-computer interface (ACI): why the shape of tools matters as much as the model.
- [Toolformer: Language Models Can Teach Themselves to Use Tools](https://arxiv.org/abs/2302.04761) — Schick et al., NeurIPS 2023. A model that learns when to call APIs from self-annotated data.
- [Gorilla: Large Language Model Connected with Massive APIs](https://arxiv.org/abs/2305.15334) — Patil et al., arXiv 2023. Retrieval-aware API calling and measuring hallucinated calls.
- [ToolLLM: Facilitating Large Language Models to Master 16000+ Real-world APIs](https://arxiv.org/abs/2307.16789) — Qin et al., ICLR 2024. Tool use at scale: data, search over call trees, and evaluation.
- [Executable Code Actions Elicit Better LLM Agents](https://arxiv.org/abs/2402.01030) — Wang et al. (CodeAct), ICML 2024. Python code as the action space instead of JSON calls.
- [Code execution with MCP: Building more efficient agents](https://www.anthropic.com/research/code-execution-with-mcp) — Anthropic Engineering, 2025 (blog). Letting the agent call tools from code to keep intermediate data out of context.
- [Introducing advanced tool use on the Claude Developer Platform](https://www.anthropic.com/research/advanced-tool-use) — Anthropic Engineering, 2025 (blog). Tool search, programmatic tool calling and tool-use examples.

## W3
- [Self-Consistency Improves Chain of Thought Reasoning in Language Models](https://arxiv.org/abs/2203.11171) — Wang et al., ICLR 2023. Sample many reasoning paths and take the majority answer.
- [Tree of Thoughts: Deliberate Problem Solving with Large Language Models](https://arxiv.org/abs/2305.10601) — Yao et al., NeurIPS 2023. Search over partial solutions with self-evaluation and backtracking.
- [ReWOO: Decoupling Reasoning from Observations for Efficient Augmented Language Models](https://arxiv.org/abs/2305.18323) — Xu et al., arXiv 2023. Plan all tool calls up front (planner / worker / solver) to cut tokens.
- [An LLM Compiler for Parallel Function Calling](https://arxiv.org/abs/2312.04511) — Kim et al. (LLMCompiler), ICML 2024. Plans as DAGs, executed in parallel like a compiler schedules instructions.
- [Reflexion: Language Agents with Verbal Reinforcement Learning](https://arxiv.org/abs/2303.11366) — Shinn et al., NeurIPS 2023. Learning across trials by writing reflections into memory.
- [Self-Refine: Iterative Refinement with Self-Feedback](https://arxiv.org/abs/2303.17651) — Madaan et al., NeurIPS 2023. Generate → critique → revise with one model.
- [Large Language Models Cannot Self-Correct Reasoning Yet](https://arxiv.org/abs/2310.01798) — Huang et al. (Google DeepMind), ICLR 2024. The counterpoint: without external feedback, self-correction often fails.
- [Agentless: Demystifying LLM-based Software Engineering Agents](https://arxiv.org/abs/2407.01489) — Xia et al., FSE 2025. A fixed three-phase workflow beat complex agents on SWE-bench Lite at lower cost.
- [Scaling LLM Test-Time Compute Optimally can be More Effective than Scaling Model Parameters](https://arxiv.org/abs/2408.03314) — Snell et al., ICLR 2025. When spending more inference compute beats a bigger model.
- [DeepSeek-R1: Incentivizing Reasoning Capability in LLMs via Reinforcement Learning](https://arxiv.org/abs/2501.12948) — DeepSeek-AI, arXiv 2025. Reasoning models trained with RL; why "thinking" became a model feature.

## W4
- [Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks](https://arxiv.org/abs/2005.11401) — Lewis et al., NeurIPS 2020. The original RAG: a retriever plus a generator, trained together.
- [Dense Passage Retrieval for Open-Domain Question Answering](https://arxiv.org/abs/2004.04906) — Karpukhin et al., EMNLP 2020. Learned dense embeddings beat BM25 on open-domain QA.
- [The Probabilistic Relevance Framework: BM25 and Beyond](https://doi.org/10.1561/1500000019) — Robertson & Zaragoza, Foundations and Trends in IR 2009. Where BM25 comes from, and why it is still a strong baseline.
- [Efficient and robust approximate nearest neighbor search using Hierarchical Navigable Small World graphs](https://arxiv.org/abs/1603.09320) — Malkov & Yashunin, IEEE TPAMI 2018. HNSW: the index inside most vector databases.
- [ColBERT: Efficient and Effective Passage Search via Contextualized Late Interaction over BERT](https://arxiv.org/abs/2004.12832) — Khattab & Zaharia, SIGIR 2020. Token-level late interaction for accurate, fast re-ranking and retrieval.
- [Precise Zero-Shot Dense Retrieval without Relevance Labels](https://arxiv.org/abs/2212.10496) — Gao et al. (HyDE), ACL 2023. Embed a hypothetical answer instead of the question.
- [Self-RAG: Learning to Retrieve, Generate, and Critique through Self-Reflection](https://arxiv.org/abs/2310.11511) — Asai et al., ICLR 2024. The model decides when to retrieve and critiques its own use of evidence.
- [From Local to Global: A Graph RAG Approach to Query-Focused Summarization](https://arxiv.org/abs/2404.16130) — Edge et al. (Microsoft), arXiv 2024. Entity graphs and community summaries for corpus-wide questions.
- [Language agents achieve superhuman synthesis of scientific knowledge](https://arxiv.org/abs/2409.13740) — Skarlinski et al. (PaperQA2), arXiv 2024. A literature agent that matches experts on retrieval, summarisation and contradiction detection.
- [Assisting in Writing Wikipedia-like Articles From Scratch with Large Language Models](https://arxiv.org/abs/2402.14207) — Shao et al. (STORM), NAACL 2024. Perspective-guided question asking and outlining before writing.

## W5
- [Effective context engineering for AI agents](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents) — Anthropic Engineering, 2025 (blog). Context as a finite resource: compaction, note-taking, sub-agents, just-in-time retrieval.
- [Lost in the Middle: How Language Models Use Long Contexts](https://arxiv.org/abs/2307.03172) — Liu et al., TACL 2024. Accuracy drops when the needed fact sits in the middle of a long context.
- [Context Rot: How Increasing Input Tokens Impacts LLM Performance](https://research.trychroma.com/context-rot) — Hong, Troynikov & Huber, Chroma technical report 2025. Reliability falls as inputs grow, even on simple tasks.
- [MemGPT: Towards LLMs as Operating Systems](https://arxiv.org/abs/2310.08560) — Packer et al., arXiv 2023. Virtual context management: the model pages memory in and out like an OS.
- [Generative Agents: Interactive Simulacra of Human Behavior](https://arxiv.org/abs/2304.03442) — Park et al., UIST 2023. Memory stream with recency × importance × relevance retrieval, and reflection.
- [Voyager: An Open-Ended Embodied Agent with Large Language Models](https://arxiv.org/abs/2305.16291) — Wang et al., TMLR 2024. A growing skill library as procedural memory.
- [The components of agent memory](https://www.anthropic.com/research/components-of-agent-memory) — Anthropic Engineering, 2026 (blog). How the parts of an agent's memory system fit together.
- [Equipping agents for the real world with Agent Skills](https://www.anthropic.com/research/equipping-agents-for-the-real-world-with-agent-skills) — Anthropic Engineering, 2025 (blog). Skills as folders loaded by progressive disclosure.
- [Compaction (Claude API docs)](https://platform.claude.com/docs/en/build-with-claude/compaction) — Anthropic, Claude Platform docs 2026 (docs). Server-side summarisation of long conversations.
- [Prompt caching (Claude API docs)](https://platform.claude.com/docs/en/build-with-claude/prompt-caching) — Anthropic, Claude Platform docs 2026 (docs). Cache breakpoints, what invalidates a cache, and cost.

## W6
- [How we built our multi-agent research system](https://www.anthropic.com/research/multi-agent-research-system) — Anthropic Engineering, 2025 (blog). Orchestrator–worker research agents: why they win on breadth-first tasks and what they cost.
- [Don't Build Multi-Agents](https://cognition.ai/blog/dont-build-multi-agents) — W. Yan, Cognition 2025 (blog). The case against parallel writers: shared context and conflicting implicit decisions.
- [Multi-Agents: What's Actually Working](https://cognition.ai/blog/multi-agents-working) — W. Yan, Cognition 2026 (blog). The follow-up: a narrower class that works, where writes stay single-threaded.
- [Why Do Multi-Agent LLM Systems Fail?](https://arxiv.org/abs/2503.13657) — Cemri et al. (MAST), arXiv 2025. An empirical taxonomy of multi-agent failures from annotated traces.
- [AutoGen: Enabling Next-Gen LLM Applications via Multi-Agent Conversation](https://arxiv.org/abs/2308.08155) — Wu et al. (Microsoft), arXiv 2023. Conversable agents and conversation programming.
- [MetaGPT: Meta Programming for A Multi-Agent Collaborative Framework](https://arxiv.org/abs/2308.00352) — Hong et al., ICLR 2024. Standard operating procedures encoded as role pipelines.
- [CAMEL: Communicative Agents for "Mind" Exploration of Large Language Model Society](https://arxiv.org/abs/2303.17760) — Li et al., NeurIPS 2023. Role-playing agents that cooperate on a task.
- [Improving Factuality and Reasoning in Language Models through Multiagent Debate](https://arxiv.org/abs/2305.14325) — Du et al., ICML 2024. Several model instances debate to a better answer.
- [The AI Scientist: Towards Fully Automated Open-Ended Scientific Discovery](https://arxiv.org/abs/2408.06292) — Lu et al. (Sakana AI), arXiv 2024. Idea → code → experiments → paper → automated review.
- [Agent Laboratory: Using LLM Agents as Research Assistants](https://arxiv.org/abs/2501.04227) — Schmidgall et al., Findings of EMNLP 2025. A human-in-the-loop research pipeline: literature review, experimentation, report writing.
- [ResearchAgent: Iterative Research Idea Generation over Scientific Literature with Large Language Models](https://arxiv.org/abs/2404.07738) — Baek et al., NAACL 2025. Ideas grown from a core paper, its citation graph and reviewing agents.
- [Building a C compiler with a team of parallel Claudes](https://www.anthropic.com/research/building-c-compiler) — Anthropic Engineering, 2026 (blog). A long-running, many-agent engineering effort and its harness.

## W7
- [Model Context Protocol specification (2026-07-28)](https://modelcontextprotocol.io/specification/2026-07-28) — MCP maintainers, Agentic AI Foundation 2026 (docs). The current spec: stateless core, tools/resources/prompts, transports, authorization.
- [The 2026-07-28 MCP Specification](https://blog.modelcontextprotocol.io/posts/2026-07-28/) — Soria Parra & Delimarsky, MCP blog 2026 (blog). What changed and why requests now stand on their own.
- [A2A Protocol](https://a2a-protocol.org/) — A2A Project, Linux Foundation 2026 (docs). Agent-to-agent discovery and task exchange; complementary to MCP.
- [Agent SDK reference — Python](https://platform.claude.com/docs/en/agent-sdk/python) — Anthropic, Claude Agent SDK docs 2026 (docs). query(), ClaudeSDKClient, custom tools as in-process MCP servers, hooks.
- [LangChain and LangGraph Agent Frameworks Reach v1.0 Milestones](https://blog.langchain.com/langchain-langgraph-1dot0) — LangChain, LangChain blog 2025 (blog). Durable execution, checkpoints and human-in-the-loop as framework features.
- [Migrate your Semantic Kernel and AutoGen projects to Microsoft Agent Framework](https://devblogs.microsoft.com/agent-framework/migrate-your-semantic-kernel-and-autogen-projects-to-microsoft-agent-framework-release-candidate/) — Microsoft, Agent Framework blog 2026 (blog). The successor to AutoGen and Semantic Kernel.
- [DSPy: Compiling Declarative Language Model Calls into Self-Improving Pipelines](https://arxiv.org/abs/2310.03714) — Khattab et al., ICLR 2024. Programs, not prompts: optimise LM pipelines against a metric.

## W8
- [Demystifying evals for AI agents](https://www.anthropic.com/research/demystifying-evals-for-ai-agents) — Anthropic Engineering, 2026 (blog). Task design, graders, outcome vs trajectory, and running evals as a team habit.
- [SWE-bench: Can Language Models Resolve Real-World GitHub Issues?](https://arxiv.org/abs/2310.06770) — Jimenez et al., ICLR 2024. Real repository issues graded by the project's own tests.
- [GAIA: a benchmark for General AI Assistants](https://arxiv.org/abs/2311.12983) — Mialon et al. (Meta), ICLR 2024. Questions easy for people, hard for tool-using assistants.
- [τ-bench: A Benchmark for Tool-Agent-User Interaction in Real-World Domains](https://arxiv.org/abs/2406.12045) — Yao et al. (Sierra), arXiv 2024. Simulated users, domain policies, database-state grading, and pass^k.
- [τ²-Bench: Evaluating Conversational Agents in a Dual-Control Environment](https://arxiv.org/abs/2506.07982) — Barres et al., ICML 2026. Both the user and the agent act on a shared environment.
- [WebArena: A Realistic Web Environment for Building Autonomous Agents](https://arxiv.org/abs/2307.13854) — Zhou et al., ICLR 2024. Self-hosted websites for long-horizon web tasks.
- [OSWorld: Benchmarking Multimodal Agents for Open-Ended Tasks in Real Computer Environments](https://arxiv.org/abs/2404.07972) — Xie et al., NeurIPS 2024. Desktop computer-use tasks graded by execution.
- [AgentBench: Evaluating LLMs as Agents](https://arxiv.org/abs/2308.03688) — Liu et al., ICLR 2024. Eight environments from OS to games.
- [PaperBench: Evaluating AI's Ability to Replicate AI Research](https://arxiv.org/abs/2504.01848) — Starace et al. (OpenAI), ICML 2025. Replicating 20 ICML papers from scratch, graded against author-approved rubrics.
- [CORE-Bench: Fostering the Credibility of Published Research Through a Computational Reproducibility Agent Benchmark](https://arxiv.org/abs/2409.11363) — Siegel et al., TMLR 2025. Reproducing results from a paper's own code and data.
- [MLE-bench: Evaluating Machine Learning Agents on Machine Learning Engineering](https://arxiv.org/abs/2410.07095) — Chan et al. (OpenAI), ICLR 2025. Offline Kaggle competitions as agent tasks.
- [Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena](https://arxiv.org/abs/2306.05685) — Zheng et al., NeurIPS 2023. When model judges agree with people, and their biases.
- [AI Agents That Matter](https://arxiv.org/abs/2407.01502) — Kapoor et al., arXiv 2024. Report cost with accuracy; beware benchmark shortcuts.
- [Evaluating Large Language Models Trained on Code](https://arxiv.org/abs/2107.03374) — Chen et al. (OpenAI), arXiv 2021. The Codex paper and the unbiased pass@k estimator.
- [Can LLMs Generate Novel Research Ideas? A Large-Scale Human Study with 100+ NLP Researchers](https://arxiv.org/abs/2409.04109) — Si, Yang & Hashimoto, ICLR 2025. LLM ideas judged more novel but slightly less feasible than experts'.
- [Quantifying infrastructure noise in agentic coding evals](https://www.anthropic.com/research/infrastructure-noise) — Anthropic Engineering, 2026 (blog). How the environment, not the model, moves agent scores.

## W9
- [Not what you've signed up for: Compromising Real-World LLM-Integrated Applications with Indirect Prompt Injection](https://arxiv.org/abs/2302.12173) — Greshake et al., AISec 2023. Instructions hidden in retrieved data hijack LLM applications.
- [The lethal trifecta for AI agents: private data, untrusted content, and external communication](https://simonwillison.net/2025/Jun/16/the-lethal-trifecta/) — S. Willison, simonwillison.net 2025 (blog). Remove one of the three legs or expect data exfiltration.
- [AgentDojo: A Dynamic Environment to Evaluate Prompt Injection Attacks and Defenses for LLM Agents](https://arxiv.org/abs/2406.13352) — Debenedetti et al., NeurIPS 2024. A benchmark of utility and security under attack.
- [Defeating Prompt Injections by Design](https://arxiv.org/abs/2503.18813) — Debenedetti et al. (CaMeL), arXiv 2025. Control and data flow separated; capabilities enforced by code.
- [Design Patterns for Securing LLM Agents against Prompt Injections](https://arxiv.org/abs/2506.08837) — Beurer-Kellner et al., arXiv 2025. Six patterns that trade generality for provable resistance.
- [OWASP Top 10 for Agentic Applications for 2026](https://genai.owasp.org/resource/owasp-top-10-for-agentic-applications-for-2026/) — OWASP GenAI Security Project, OWASP 2025 (docs). The peer-reviewed list of agent-specific risks and mitigations.
- [OpenTelemetry GenAI semantic conventions](https://github.com/open-telemetry/semantic-conventions-genai) — OpenTelemetry, GitHub 2026 (docs). Standard span names and attributes for agents and tool calls.
- [How we contain Claude across products](https://www.anthropic.com/research/how-we-contain-claude) — Anthropic Engineering, 2026 (blog). Sandboxing and containment in shipped agent products.
- [Effective harnesses for long-running agents](https://www.anthropic.com/research/effective-harnesses-for-long-running-agents) — Anthropic Engineering, 2025 (blog). Keeping multi-session agents on track with progress files and incremental work.
- [Greenhouse Job Board API](https://developers.greenhouse.io/job-board.html) — Greenhouse, developer docs 2026 (docs). Public, unauthenticated GET endpoints for a company's published jobs.
- [Lever Postings API](https://github.com/lever/postings-api) — Lever, GitHub 2026 (docs). Public postings endpoint used by career pages.
- [Ashby Job Postings API](https://developers.ashbyhq.com/docs/public-job-posting-api) — Ashby, developer docs 2026 (docs). Public job-board endpoint with optional compensation data.

## W10
- [Universals and cultural variation in turn-taking in conversation](https://doi.org/10.1073/pnas.0903616106) — Stivers et al., PNAS 2009. Across 10 languages people avoid overlap and minimise silence between turns.
- [Moshi: a speech-text foundation model for real-time dialogue](https://arxiv.org/abs/2410.00037) — Défossez et al. (Kyutai), arXiv 2024. A full-duplex speech-to-speech model with parallel streams.
- [Beyond Turn-Based Interfaces: Synchronous LLMs as Full-Duplex Dialogue Agents](https://arxiv.org/abs/2409.15594) — Veluri et al. (Meta, UW), EMNLP 2024. Giving an LLM a sense of time for full-duplex dialogue.
- [Robust Speech Recognition via Large-Scale Weak Supervision](https://arxiv.org/abs/2212.04356) — Radford et al. (Whisper), ICML 2023. The ASR model most cascades start from.
- [Full-Duplex-Bench: A Benchmark to Evaluate Full-duplex Spoken Dialogue Models on Turn-taking Capabilities](https://arxiv.org/abs/2503.04721) — Lin et al., arXiv 2025. Pause handling, backchannels, smooth turn-taking and interruptions.
- [LiveKit Agents: voice agents](https://docs.livekit.io/agents/voice-agent) — LiveKit, LiveKit docs 2026 (docs). STT–LLM–TTS sessions, turn detection and interruptions over WebRTC.
- [Pipecat](https://github.com/pipecat-ai/pipecat) — Daily and contributors, GitHub 2026 (docs). Open-source Python framework for real-time voice and multimodal agents.

## W11
- [Full-Duplex-Bench-v3: Benchmarking Tool Use for Full-Duplex Voice Agents Under Real-World Disfluency](https://arxiv.org/abs/2604.04847) — Lin et al. (NTU, NVIDIA), arXiv 2026. Chained tool calls from real, disfluent human speech, with latency.
- [VoiceBench: Benchmarking LLM-Based Voice Assistants](https://arxiv.org/abs/2410.17196) — Chen et al., arXiv 2024. Spoken instructions with speaker, environment and content variation.
- [Fine-grained tool streaming (Claude API docs)](https://platform.claude.com/docs/en/agents-and-tools/tool-use/fine-grained-tool-streaming) — Anthropic, Claude Platform docs 2026 (docs). Stream tool arguments as they are generated — useful when every millisecond counts.
- [Streaming Messages (Claude API docs)](https://platform.claude.com/docs/en/build-with-claude/streaming) — Anthropic, Claude Platform docs 2026 (docs). Server-sent events for token-by-token output.

## W12
- [τ-Voice: Benchmarking Full-Duplex Voice Agents on Real-World Domains](https://arxiv.org/abs/2603.13686) — Ray et al. (Sierra), ICML 2026. τ²-bench tasks spoken live: voice vs text on the same grounded tasks.
- [EVA-Bench: A New End-to-end Framework for Evaluating Voice Agents](https://arxiv.org/abs/2605.13841) — Bogavelli et al. (ServiceNow), arXiv 2026. Bot-to-bot audio simulation, accuracy and experience scores, pass^k.
- [τ-voice: benchmarking real-time voice agents on real-world tasks](https://sierra.ai/uk/blog/tau-voice-benchmarking-real-time-voice-agents-on-real-world-tasks) — Sierra, Sierra blog 2026 (blog). The benchmark's authors on clean vs realistic audio and the voice frontier.
- [Harness design for long-running application development](https://www.anthropic.com/research/harness-design-long-running-apps) — Anthropic Engineering, 2026 (blog). Designing the scaffold around an agent that works for hours.
