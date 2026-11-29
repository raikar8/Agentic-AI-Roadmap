import streamlit as st

from agentprep.figures import LADDER
from agentprep.ui import lab_intro, sources

lab_intro(1, "Autonomy levels explorer",
          "Autonomy is defined by **what the human still does**, not by how capable the model is (Feng, McDonald & "
          "Zhang, *Levels of Autonomy for AI Agents*, 2025; same separation in Morris et al., *Levels of AGI*). "
          "Answer four questions about a system and the lab places it on the ladder; then classify real systems.",
          [("Who picks the next step", "you, both in turns, or the AI"),
           ("Side effects", "does a human approve actions that change the world (send, pay, merge)?"),
           ("Human reads the output", "is anyone reviewing results before they are used?"),
           ("Runs unattended", "does it run on a schedule or for hours with nobody watching?")],
          ["Classify 'vibe coding' — then classify the same tool when you review every diff.",
           "Classify a voice agent that books appointments after saying 'Shall I book the 9:15?'.",
           "Find a system in your own job that sits at L2 but is used as if it were L4."])

st.subheader("1 · Place a system")
c1, c2 = st.columns(2)
who = c1.radio("Who decides the next step?", ["Me", "Both, turn by turn", "The AI (asks me questions)", "The AI"])
gate = c2.radio("Do I approve side effects?", ["Yes, every one", "Only risky ones", "No"])
review = c1.toggle("I read / test the output before it is used", True)
unattended = c2.toggle("Runs unattended (schedule, hours)", False)
if who == "Me":
    lvl = 0
elif who == "Both, turn by turn":
    lvl = 1
elif who.startswith("The AI (asks"):
    lvl = 2
else:
    lvl = 4 if (unattended and gate == "No") else 3
st.success(f"**{LADDER[lvl][0]}** — {LADDER[lvl][1]}. Examples: {', '.join(LADDER[lvl][2])}.")
if not review and lvl <= 1:
    st.warning("Low-autonomy tool, but nobody is reviewing: this is the **vibe-coding** pattern — an L2 system "
               "trusted as if it were L4/L5. In car terms: automation complacency.")
if gate == "No" and not review:
    st.error("No approval and no review: make sure the agent cannot reach private data, untrusted content *and* an "
             "outbound channel at the same time (Willison's lethal trifecta, week 9).")

st.subheader("2 · Quick quiz")
QUIZ = [("A chat window where you paste code and copy the answer back", 0),
        ("Claude Code in plan mode proposing a refactor and asking which option you prefer", 2),
        ("An agent that drafts outreach emails and waits for you to press send", 3),
        ("A nightly agent that triages CI failures and opens pull requests", 4),
        ("Accept-all coding with no reading of diffs (the tool still waits for each prompt)", 1),
        ("A voice agent that confirms before booking", 3)]
score = 0
for i, (q, ans) in enumerate(QUIZ):
    pick = st.selectbox(q, ["—"] + [l[0] for l in LADDER], key=f"aq{i}")
    if pick != "—":
        ok = pick == LADDER[ans][0]
        score += ok
        st.caption(("✅ " if ok else f"❌ course mapping: {LADDER[ans][0]} — ") + LADDER[ans][1])
st.metric("Score", f"{score}/{len(QUIZ)}")

st.subheader("3 · The SAE J3016 analogy")
st.table([{"SAE": "L0–L1", "Car": "driver does everything / one assist", "Agents": "L1 operator"},
          {"SAE": "L2", "Car": "system steers + brakes, driver supervises", "Agents": "L2 collaborator"},
          {"SAE": "L3", "Car": "system drives, driver is fallback on request", "Agents": "L3 consultant / L4 approver"},
          {"SAE": "L4–L5", "Car": "no driver fallback (in a domain / everywhere)", "Agents": "L5 observer"}])
st.caption("The mapping is this course's teaching device, not part of either standard.")
sources(["Building effective agents", "Levels of Autonomy for AI Agents"])
