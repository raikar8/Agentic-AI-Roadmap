import json

import streamlit as st

from agentlab.retrieval import Index, chunk_fixed, mrr, ndcg_at_k, recall_at_k
from agentprep.content import ROOT
from agentprep.ui import lab_intro, sources

lab_intro(4, "Retrieval lab",
          "The ResearchCrew corpus (16 fictional papers) with relevance labels for three questions. Compare "
          "**BM25** (lexical), **dense** (here a hashing embedder that runs offline) and **hybrid** (reciprocal rank "
          "fusion of both). Metrics: recall@k (did we find the relevant papers?), MRR (how high is the first one?), "
          "nDCG@k (graded, position-discounted).",
          [("Question", "one of the labelled queries, or type your own (no metrics then)"),
           ("k", "how many results the agent will read"), ("Mode", "bm25, dense or hybrid")],
          ["Find a query where BM25 beats dense, and one where hybrid beats both.",
           "Set k=3: which mode would you ship for an agent that only reads three papers?",
           "Chunk an abstract at 80 characters and see how a fact splits across chunks."])

corpus = json.loads((ROOT / "projects/research_crew/fixtures/corpus.json").read_text(encoding="utf-8"))
docs = [{"text": p["title"] + ". " + p["abstract"], "id": p["id"], "title": p["title"]} for p in corpus["papers"]]
idx = Index(docs)
rel = corpus["relevance"]
q = st.selectbox("Question", list(rel) + ["(type your own)"])
if q == "(type your own)":
    q = st.text_input("Query", "diffusion for hearing aids")
k = st.slider("k", 1, 10, 5)
rows = []
for mode in ("bm25", "dense", "hybrid"):
    ids = [d["id"] for d in idx.search(q, 10, mode=mode)]
    r = {"mode": mode, "top-k": ", ".join(ids[:k])}
    if q in rel:
        R = set(rel[q])
        r.update({f"recall@{k}": round(recall_at_k(ids, R, k), 2), "MRR": round(mrr(ids, R), 2),
                  f"nDCG@{k}": round(ndcg_at_k(ids, {d: 1 for d in R}, k), 2)})
    rows.append(r)
st.dataframe(rows, hide_index=True, width="stretch")
mode = st.radio("Show results for", ["hybrid", "bm25", "dense"], horizontal=True)
for d in idx.search(q, k, mode=mode):
    mark = "✅" if q in rel and d["id"] in rel[q] else "·"
    st.markdown(f"{mark} **{d['_rank']}. {d['title']}** `{d['id']}`")

st.subheader("Chunking")
size = st.slider("Chunk size (characters)", 60, 400, 120, 10)
txt = docs[0]["text"]
for i, c in enumerate(chunk_fixed(txt, size, overlap=size // 5)):
    st.caption(f"chunk {i}: {c}")
sources(["The Probabilistic Relevance Framework: BM25 and Beyond", "Dense Passage Retrieval for Open-Domain Question Answering",
         "Language agents achieve superhuman synthesis of scientific knowledge"])
