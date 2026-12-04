from dotenv import load_dotenv
from typing_extensions import TypedDict
from langgraph.graph import StateGraph, START, END
from langchain_groq import ChatGroq

from investigator import investigator_node
from fixer import fixer_node
from reporter import reporter_node

load_dotenv()  # Loads GROQ_API_KEY from .env

class AgentState(TypedDict):
    log_file: str
    has_errors: bool
    errors: str
    fix_plan: str
    report: str

llm = ChatGroq(model="openai/gpt-oss-120b", temperature=0)

builder = StateGraph(AgentState)
builder.add_node("investigator", lambda s: investigator_node(s, llm))
builder.add_node("fixer", lambda s: fixer_node(s, llm))
builder.add_node("reporter", lambda s: reporter_node(s, llm))

builder.add_edge(START, "investigator")
builder.add_conditional_edges("investigator", lambda s: "fixer" if s["has_errors"] else END)
builder.add_edge("fixer", "reporter")
builder.add_edge("reporter", END)

app = builder.compile()

if __name__ == "__main__":
    result = app.invoke({"log_file": "app.log"})
    if result["has_errors"]:
        print("Report generated -> final_report.md\n")
        print(result["report"])
    else:
        with open("final_report.md", "w", encoding="utf-8") as f:
            f.write("# Incident Report\n\nNo errors found.\n")
        print("No errors found. Updated -> final_report.md")