import streamlit as st

from studylab.content import root
from studylab.ui import go_theory, md

st.title("Capstone projects")
guide, a, b, c = st.tabs(["How the projects teach you", "A · ResearchCrew", "B · CareerAgent", "C · Voice coach"])
with guide:
    md((root() / "projects/README.md").read_text(encoding="utf-8").split("\n", 1)[1])
with a:
    md((root() / "projects/research_crew/DESIGN.md").read_text(encoding="utf-8"))
    st.markdown("**Build days:** weeks 2, 4, 5, 6, 7, 8.")
    if st.button("Open week 4 (Surveyor)", key="pa"):
        go_theory(4)
with b:
    md((root() / "projects/career_agent/DESIGN.md").read_text(encoding="utf-8"))
    st.markdown("**Build days:** weeks 5 and 9.")
    if st.button("Open week 9 (Tailor, Scout, Outreach)", key="pb"):
        go_theory(9)
with c:
    st.markdown((root() / "projects/voice_coach/coach.py").read_text(encoding="utf-8").split('"""')[1])
    st.code("python -m projects.voice_coach.run            # text mode\npython -m projects.voice_coach.run --claude   # Claude interviews you", language="powershell")
    st.markdown("**Build days:** weeks 11 and 12.")
    if st.button("Open week 11 (build V1)", key="pc"):
        go_theory(11)
