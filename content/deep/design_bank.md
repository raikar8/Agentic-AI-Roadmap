# System-design bank

Practise these out loud for 30–40 minutes each. Follow the same skeleton every time, because interviewers grade
the structure as much as the answer:

1. **Clarify** users, scale, latency/cost targets and what "done" means.
2. **Choose the autonomy level** and where the human sits.
3. **Draw the architecture.**
4. **Set budgets** for latency and tokens.
5. **List failure modes** and their mitigations.
6. **Describe the evals.**
7. **Plan the rollout.**

Each outline below is a strong starting point, not the only answer.

## 1 · In-car voice assistant with tools (navigation, climate, calls)

**Clarify.**
* Online and offline: tunnels mean the cloud is not always there.
* Wake word or push-to-talk.
* Languages.
* Safety: driver distraction, and no visual confirmation.
* Latency target: under about 1 s voice-to-voice for commands.

**Architecture.** A hybrid system:
* **On-device:** wake word, AEC and beamforming (your speciality), VAD/endpointing, and a small ASR + intent model
  for the fixed commands ("set temperature to 21").
* **Cloud:** an LLM agent for open requests ("find a vegetarian restaurant on the way that's open now").
* **Router:** confidence and connectivity decide which path handles the request.
* **Tools:** vehicle APIs behind an allowlist. Safety-relevant actions need confirmation or are forbidden.

**Budgets.**
* Command path: endpoint ~300–500 ms + local ASR + intent.
* LLM path: streaming ASR → first sentence via streaming TTS, with a filler phrase while a tool runs.

**Failure modes.**
* Echo of the car's own TTS triggering barge-in. Fix with AEC reference and barge-in thresholds.
* ASR errors on digits and names. Fix with read-back confirmation for calls and addresses.
* Lost connectivity mid-turn. Fall back gracefully to local intents.

**Evals.**
* Recorded cabin noise at several speeds, plus reverberation.
* Per-slot accuracy on tool arguments.
* pass^k on scripted journeys.
* p95 latency on device.
* ITU-T-style speech quality for the TTS path.

## 2 · Customer-service voice agent for appointment booking (telephony)

**Clarify.** Call volume, hours, languages, whether payment is involved, and when to hand over to a human.

**Architecture.**
* Telephony (SIP/PSTN) → media server → cascaded pipeline (Pipecat/LiveKit) with streaming STT, an LLM with
  calendar/CRM tools (MCP), and streaming TTS.
* **L4:** confirm before booking.
* A state machine for authentication. The LLM handles the free conversation inside each state.

**Budgets.**
* About 800 ms–1.2 s voice-to-voice.
* Tool calls under 1 s, or speak a filler.
* Caching for the system prompt and tool definitions.

**Failure modes.**
* Hallucinated availability. Fix by requiring a tool result before any time slot is spoken.
* Injection via CRM notes. Treat them as untrusted data, and allow no outbound actions after reading them.
* Barge-in during read-back.
* Silence and hold handling.

**Evals.**
* τ-bench-style simulated callers with policies.
* Noisy and accented audio.
* pass^k per scenario.
* Containment and transfer rate.
* Human review of a sample of calls.

## 3 · A research assistant that reproduces paper results (ResearchCrew)

**Clarify.** Which fields, which compute budget, who approves novelty, and the definition of "reproduced".

**Architecture.**
* Surveyor (hybrid RAG + citation graph).
* Explainer (structured paper cards).
* Reproducer (sandbox; official code first).
* Validator (tolerance rules in code).
* Novelty (prior-art search).
* Co-writer (citation checker).

Checkpoints after every stage, plus a human gate before writing.

**Failure modes.** Fabricated citations, parse errors in tables, environment drift, single-seed results, and novelty
claims without a prior-art search.

**Evals.**
* Recall@k on labelled questions.
* Validator catches planted discrepancies.
* Citation precision of 100%.
* Cost per paper.

## 4 · A job-search agent that contacts people (CareerAgent)

**Clarify.** Which sites and APIs (terms of use), privacy, volume limits, and who sends messages.

**Architecture.**
* Evidence-based profile.
* Scout over public ATS job-board APIs.
* Tailor with a fabrication verifier.
* Contact finder using public professional sources only.
* Drafts plus a tracker. The human sends.

**Security.**
* Job posts are untrusted content, so outbound tools are off in any run that read one.
* Rate limits.
* No personal data in prompts beyond what is needed.

**Evals.**
* Precision@10 against your labels.
* Zero fabrication flags.
* Judge–human κ for relevance.
* Reply rate, tracked by you.

## 5 · An evaluation platform for agents in CI

**Pipeline.** Dataset of cases → runner (n trials, sandboxed environments) → graders (code first, then a calibrated
LLM judge) → statistics (bootstrap CIs, paired comparisons, pass^k) → dashboards with cost and latency.

**Key ideas.**
* Version everything: prompts, tools, models, datasets.
* Watch for infrastructure noise.
* Block a merge only on statistically significant regressions.
* Review traces of failures, not just scores.

## 6 · An MCP server exposing company data to agents

**Design choices.**
* Read-only tools first.
* Narrow tools with good descriptions and paged results.
* Auth per user (OAuth), and authorisation checked server-side for every call.
* Audit log.
* Truncation with hints.
* No raw SQL unless sandboxed.

**Threats.** Over-broad scopes, data exfiltration through other tools in the same agent, and injection inside the
returned data.

**Evals.** Task success of an agent using the server, tool-selection accuracy, and token cost per task.

## 7 · Scaling an agent to many tenants (cost and reliability)

**Levers.**
* Model routing (small models for classification, larger ones for hard steps).
* Prompt caching of stable prefixes.
* Batch APIs for offline work.
* Compaction and tool-result clearing for long runs.
* Per-tenant budgets and rate limits.
* Retries with idempotency keys.
* Durable execution for long jobs.
* OpenTelemetry GenAI spans for per-tenant cost.

**Discuss.** The cost–accuracy Pareto front, and which steps don't need an LLM at all.
