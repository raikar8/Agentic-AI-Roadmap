import streamlit as st

from agentprep.content import ROOT
from agentprep.ui import md

md((ROOT / "content/deep/toolbox.md").read_text(encoding="utf-8"))
