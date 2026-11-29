"""Live figures embedded in the theory pages with a ```viz <key>``` block.

Each figure is a small function registered with @viz("key"). It draws with Streamlit directly (plots and sliders),
so the reader can play with the idea right where it is explained. Numbers come from agentlab (the same code the
exercises and projects use), so the figures never disagree with the framework.
"""
from __future__ import annotations

import math
from collections.abc import Callable

import numpy as np
import plotly.graph_objects as go
import streamlit as st

from agentlab import cost as C
from agentlab import evals as E
from agentlab import voice as V

REGISTRY: dict[str, Callable[[], None]] = {}


def viz(key: str):
    def deco(fn):
        REGISTRY[key] = fn
        return fn
    return deco


def render(key: str) -> None:
    fn = REGISTRY.get(key)
    if fn is None:
        st.warning(f"Figure '{key}' is missing.")
        return
    fn()


def keys() -> list[str]:
    return list(REGISTRY)


def _fig(fig: go.Figure, h: int = 320) -> None:
    fig.update_layout(height=h, margin=dict(l=10, r=10, t=30, b=10), legend=dict(orientation="h", y=-0.2))
    st.plotly_chart(fig, width="stretch")


# ------------------------------------------------------------------ week 1
LADDER = [
    ("L1 Operator", "You drive, AI assists", ["Autocomplete", "Copy-paste from chat", "Grammar fixer"]),
    ("L2 Collaborator", "Shared work, turn by turn", ["Pair-programming in chat", "IDE assistant on one file",
                                                      "Vibe coding (L2 tool, used without review)"]),
    ("L3 Consultant", "AI drives, asks you", ["Coding agent in plan mode", "Research agent asking clarifications"]),
    ("L4 Approver", "AI drives, you gate side effects", ["Agent drafts email, waits for 'send'",
                                                        "Permission prompts before shell", "Voice agent confirming a booking"]),
    ("L5 Observer", "AI runs, you read logs", ["Scheduled background agent", "CI agent opening PRs", "Overnight research run"]),
]


@viz("autonomy_ladder")
def autonomy_ladder():
    st.markdown("**The autonomy ladder** (levels after Feng et al., 2025) — pick a level to see examples.")
    lvl = st.select_slider("Level", [l[0] for l in LADDER], value="L4 Approver", key="viz-ladder")
    i = [l[0] for l in LADDER].index(lvl)
    fig = go.Figure(go.Bar(x=[1, 2, 3, 4, 5], y=[1, 2, 3, 4, 5],
                           marker_color=["#c9d6e8" if j != i else "#3b6fb6" for j in range(5)],
                           text=[l[0] for l in LADDER], textposition="inside",
                           hovertext=[l[1] for l in LADDER]))
    fig.update_layout(xaxis=dict(visible=False), yaxis=dict(title="Who decides the next step → AI", showticklabels=False))
    _fig(fig, 260)
    st.markdown(f"**{LADDER[i][1]}.** " + " · ".join(LADDER[i][2]))
    st.caption("Autonomy is a deployment decision, separate from capability: the same model can run at L1 or L5.")


@viz("sampling_temperature")
def sampling_temperature():
    st.markdown("**Temperature reshapes the next-token distribution.** Logits for five candidate tool names:")
    t = st.slider("Temperature T", 0.05, 2.0, 1.0, 0.05, key="viz-temp")
    names = ["search_papers", "read_pdf", "run_code", "send_email", "finish"]
    z = np.array([3.0, 2.2, 1.5, 0.3, 1.0])
    p = np.exp(z / t) / np.exp(z / t).sum()
    _fig(go.Figure(go.Bar(x=names, y=p, text=[f"{v:.2f}" for v in p], textposition="outside")), 280)
    ent = -(p * np.log2(p)).sum()
    st.caption(f"Entropy {ent:.2f} bits (max {math.log2(5):.2f}). Low T → the top tool almost always; high T → "
               "risky tools like send_email get sampled more often.")


@viz("token_cost")
def token_cost():
    st.markdown("**What one run costs** — prices from `agentlab/cost.py` (models overview, 29 Nov 2026).")
    c1, c2, c3 = st.columns(3)
    inp = c1.number_input("Input tokens per run", 1_000, 5_000_000, 200_000, 10_000, key="viz-tc-in")
    out = c2.number_input("Output tokens per run", 100, 500_000, 8_000, 1_000, key="viz-tc-out")
    cached = c3.slider("Share of input from cache", 0.0, 0.95, 0.0, 0.05, key="viz-tc-cache")
    models = list(C.PRICES)
    usd = [C.cost(m, int(inp * (1 - cached)), out, cache_read=int(inp * cached)) for m in models]
    fig = go.Figure(go.Bar(x=models, y=usd, text=[f"${v:.3f}" for v in usd], textposition="outside"))
    fig.update_layout(yaxis_title="USD per run")
    _fig(fig, 300)
    st.caption("Output is 5× the input price on every current model; caching mainly cuts the input term. "
               "Re-check prices before quoting them.")


# ------------------------------------------------------------------ week 2
@viz("loop_growth")
def loop_growth():
    st.markdown("**The history is re-sent every step**, so input tokens grow quadratically with steps.")
    c1, c2, c3 = st.columns(3)
    steps = c1.slider("Steps", 1, 50, 15, key="viz-lg-steps")
    obs = c2.slider("Tool-result tokens per step", 100, 20_000, 2_000, 100, key="viz-lg-obs")
    base = c3.slider("System + tools + task tokens", 500, 30_000, 4_000, 500, key="viz-lg-base")
    xs = list(range(1, steps + 1))
    plain = [C.agent_loop_tokens(s, base, 0, 0, 150, obs)["input"] for s in xs]
    cached = [C.agent_loop_tokens(s, base, 0, 0, 150, obs, cached_prefix=True) for s in xs]
    fig = go.Figure([go.Scatter(x=xs, y=plain, name="input billed (no cache)"),
                     go.Scatter(x=xs, y=[c["input"] for c in cached], name="fresh input (with caching)"),
                     go.Scatter(x=xs, y=[c["cache_read"] for c in cached], name="cache reads", line=dict(dash="dot"))])
    fig.update_layout(xaxis_title="steps", yaxis_title="cumulative tokens")
    _fig(fig)
    m = C.DEFAULT
    no = C.cost(m, plain[-1], 150 * steps)
    yes = C.cost(m, cached[-1]["input"], 150 * steps, cache_read=cached[-1]["cache_read"])
    st.caption(f"On {m}: ${no:.3f} without caching vs ${yes:.3f} with it, for {steps} steps.")


# ------------------------------------------------------------------ week 3
@viz("self_consistency")
def self_consistency():
    st.markdown("**Majority voting over n samples** — if each sample is right with probability p "
                "(independent, wrong answers spread out), how often is the vote right?")
    p = st.slider("Per-sample accuracy p", 0.3, 0.95, 0.6, 0.05, key="viz-sc-p")
    ns = list(range(1, 22, 2))

    def maj(n):
        return sum(math.comb(n, k) * p ** k * (1 - p) ** (n - k) for k in range(n // 2 + 1, n + 1))
    fig = go.Figure(go.Scatter(x=ns, y=[maj(n) for n in ns], mode="lines+markers", name="majority correct"))
    fig.add_hline(y=p, line_dash="dot", annotation_text="single sample")
    fig.update_layout(xaxis_title="samples n (odd)", yaxis_title="P(vote correct)", yaxis_range=[0, 1])
    _fig(fig, 300)
    st.caption("Condorcet's jury theorem: voting helps only when p > 0.5 and errors are independent. Correlated "
               "errors (same model, same blind spot) erase most of the gain, and cost grows linearly with n.")


@viz("dag_speedup")
def dag_speedup():
    st.markdown("**Plan as a DAG, run independent steps in parallel** (ReWOO / LLMCompiler idea).")
    c1, c2 = st.columns(2)
    n = c1.slider("Independent searches", 1, 12, 6, key="viz-dag-n")
    ms = c2.slider("Latency per search (ms)", 200, 5_000, 1_500, 100, key="viz-dag-ms")
    plan_ms, synth_ms = 1_200, 2_000
    seq = plan_ms + n * ms + synth_ms
    par = plan_ms + ms + synth_ms
    fig = go.Figure([go.Bar(name="plan", x=["sequential", "parallel"], y=[plan_ms, plan_ms]),
                     go.Bar(name="searches", x=["sequential", "parallel"], y=[n * ms, ms]),
                     go.Bar(name="synthesise", x=["sequential", "parallel"], y=[synth_ms, synth_ms])])
    fig.update_layout(barmode="stack", yaxis_title="wall-clock ms")
    _fig(fig, 300)
    st.caption(f"Speed-up {seq / par:.1f}× — the critical path is plan + slowest search + synthesis. Tokens are "
               "the same; only wall-clock changes.")


# ------------------------------------------------------------------ week 4
@viz("rag_scores")
def rag_scores():
    from agentlab.retrieval import BM25, HashingEmbedder, cosine_topk, rrf
    st.markdown("**Lexical vs dense vs hybrid ranking** on six toy abstracts.")
    docs = ["Decision-directed a priori SNR estimation for Wiener gains",
            "Complex ratio masks in a U-Net for phase-aware speech enhancement",
            "Low-latency speech enhancement on hearing aids with 2 ms delay",
            "Diffusion models for generative speech enhancement",
            "BM25 and probabilistic relevance in information retrieval",
            "Echo cancellation and noise suppression for in-car voice assistants"]
    q = st.text_input("Query", "phase-aware enhancement with complex masks", key="viz-rag-q")
    b = BM25(docs).scores(q)
    emb = HashingEmbedder()
    dense = cosine_topk(emb.embed([q])[0], emb.embed(docs), len(docs))
    d_rank = [i for i, _ in dense]
    b_rank = list(np.argsort(-np.asarray(b)))
    fused = rrf([b_rank, d_rank])
    rows = [{"doc": docs[i][:60], "BM25 rank": b_rank.index(i) + 1, "dense rank": d_rank.index(i) + 1,
             "RRF rank": [x for x, _ in fused].index(i) + 1} for i in range(len(docs))]
    st.dataframe(sorted(rows, key=lambda r: r["RRF rank"]), hide_index=True, width="stretch")
    st.caption("The 'dense' model here hashes words and character 4-grams (catches word variants, not meaning) so it runs offline; swap in a real "
               "embedding model and the dense column starts catching paraphrases that BM25 misses.")


# ------------------------------------------------------------------ week 5
@viz("context_fill")
def context_fill():
    st.markdown("**How full is the context window?** Compare strategies over a long run.")
    c1, c2, c3 = st.columns(3)
    steps = c1.slider("Steps", 5, 200, 80, key="viz-cf-steps")
    obs = c2.slider("Tool-result tokens per step", 500, 20_000, 6_000, 500, key="viz-cf-obs")
    keep = c3.slider("Keep last N tool results (clearing)", 1, 20, 5, key="viz-cf-keep")
    window, base, out = 1_000_000, 8_000, 300
    xs = np.arange(1, steps + 1)
    full = base + xs * (out + obs)
    cleared = base + xs * out + np.minimum(xs, keep) * obs
    summ, cur = [], base
    for _ in xs:
        cur += out + obs
        if cur > 0.6 * window:
            cur = base + 20_000          # compaction: replace the history with a ~20k summary
        summ.append(cur)
    fig = go.Figure([go.Scatter(x=xs, y=full, name="keep everything"),
                     go.Scatter(x=xs, y=cleared, name=f"clear old tool results (keep {keep})"),
                     go.Scatter(x=xs, y=summ, name="compact at 60%")])
    fig.add_hline(y=window, line_dash="dot", annotation_text="1M window")
    fig.update_layout(xaxis_title="step", yaxis_title="tokens in context")
    _fig(fig)
    st.caption("Fitting in the window is not enough: accuracy drops as context grows (lost-in-the-middle, context "
               "rot), so the goal is the smallest high-signal context, not the biggest one that fits.")


# ------------------------------------------------------------------ week 6
@viz("multiagent_tokens")
def multiagent_tokens():
    st.markdown("**Single agent vs orchestrator + workers** — tokens, wall-clock and the chance everything works.")
    c1, c2, c3 = st.columns(3)
    w = c1.slider("Workers", 1, 10, 4, key="viz-ma-w")
    sub = c2.slider("Tokens per sub-task", 5_000, 200_000, 40_000, 5_000, key="viz-ma-sub")
    rel = c3.slider("Per-agent success rate", 0.80, 0.999, 0.95, 0.005, key="viz-ma-rel")
    single_tok = int(sub * w * 1.6)               # one long context re-reads earlier sub-tasks
    multi_tok = int(sub * w + 15_000 * (w + 1))   # each worker gets a fresh context + briefing; lead synthesises
    single_t, multi_t = w * 60, 60 + 40
    fig = go.Figure([go.Bar(name="tokens (k)", x=["single", "multi"], y=[single_tok / 1e3, multi_tok / 1e3]),
                     go.Bar(name="wall-clock (s)", x=["single", "multi"], y=[single_t, multi_t])])
    fig.update_layout(barmode="group")
    _fig(fig, 300)
    st.caption(f"P(all {w} workers + lead succeed) = {rel ** (w + 1):.2f} vs single agent {rel:.2f}. "
               "Toy numbers — Anthropic reports multi-agent research used ~15× the tokens of chat; it wins on "
               "broad, parallel tasks and loses on tightly coupled ones (Cognition's argument).")


# ------------------------------------------------------------------ week 8
@viz("pass_k")
def pass_k():
    st.markdown("**pass@k vs pass^k.** n trials per task, c successes.")
    c1, c2 = st.columns(2)
    n = c1.slider("Trials n", 1, 20, 10, key="viz-pk-n")
    c = c2.slider("Successes c", 0, n, min(n, 7), key="viz-pk-c")
    ks = list(range(1, n + 1))
    fig = go.Figure([go.Scatter(x=ks, y=[E.pass_at_k(n, c, k) for k in ks], name="pass@k (any of k succeeds)"),
                     go.Scatter(x=ks, y=[E.pass_hat_k(n, c, k) for k in ks], name="pass^k (all k succeed)")])
    fig.update_layout(xaxis_title="k", yaxis_title="probability", yaxis_range=[0, 1.02])
    _fig(fig, 300)
    st.caption("pass@k answers 'can it ever do this?' (research, best-of-n). pass^k answers 'will it do this every "
               "time a customer calls?' — the number a voice agent in production lives by (τ-bench).")


# ------------------------------------------------------------------ week 10
@viz("voice_waterfall")
def voice_waterfall():
    st.markdown("**Voice-to-voice latency budget** — one turn with a tool call. Defaults are illustrative; measure yours.")
    c1, c2, c3, c4 = st.columns(4)
    lm = V.LatencyModel(endpoint_silence_ms=c1.slider("Endpoint silence ms", 100, 1200, 500, 50, key="viz-vw-ep"),
                        llm_ttft_ms=c2.slider("LLM TTFT ms", 100, 2000, 450, 50, key="viz-vw-ttft"),
                        tool_ms=c3.slider("Tool ms", 0, 3000, 900, 50, key="viz-vw-tool"),
                        tts_ttfb_ms=c4.slider("TTS first byte ms", 50, 800, 200, 25, key="viz-vw-tts"))
    o1, o2, o3 = st.columns(3)
    opt = V.TurnOptions(uses_tool=o1.toggle("Uses a tool", True, key="viz-vw-u"),
                        stream_tts=o2.toggle("Stream TTS by sentence", True, key="viz-vw-s"),
                        filler=o3.toggle("Speak a filler", False, key="viz-vw-f"))
    rows = V.latency_budget(lm, opt)
    fig = go.Figure(go.Waterfall(x=[r[0] for r in rows] + ["total"], y=[r[1] for r in rows] + [0],
                                 measure=["relative"] * len(rows) + ["total"]))
    fig.update_layout(yaxis_title="ms after the user stops speaking")
    _fig(fig)
    sim = V.simulate_turn(lm, opt)
    st.caption(f"Voice-to-voice {sim['voice_to_voice_ms']:.0f} ms; first audio of any kind after "
               f"{sim['first_audio_ms']:.0f} ms. Human turn gaps cluster around ~200 ms (Stivers et al., 2009).")


@viz("endpoint_tradeoff")
def endpoint_tradeoff():
    st.markdown("**Silence timeout: cut-offs vs sluggishness.** Simulated users pause mid-sentence; pause lengths "
                "follow a log-normal distribution.")
    med = st.slider("Median mid-turn pause (ms)", 150, 900, 350, 25, key="viz-et-med")
    rng = np.random.default_rng(0)
    pauses = rng.lognormal(math.log(med), 0.5, 5_000)
    ts = np.arange(100, 1500, 25)
    cut = [float((pauses > t).mean()) for t in ts]       # a pause longer than the timeout ends the turn early
    fig = go.Figure([go.Scatter(x=ts, y=cut, name="P(cut the user off at a pause)"),
                     go.Scatter(x=ts, y=ts / 1500, name="added latency (normalised)", line=dict(dash="dot"))])
    fig.update_layout(xaxis_title="silence timeout (ms)", yaxis_range=[0, 1])
    _fig(fig, 300)
    t90 = ts[next((i for i, c in enumerate(cut) if c < 0.1), len(ts) - 1)]
    st.caption(f"With a fixed timeout you need ≈{t90} ms to cut off fewer than 10% of pauses — that whole wait is "
               "added to every reply. Semantic turn detectors (does the text sound finished?) let you end early "
               "on complete sentences and wait longer on 'and, um…'.")
