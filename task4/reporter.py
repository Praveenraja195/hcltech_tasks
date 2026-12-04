def reporter_node(state: dict, llm):
    prompt = (
        f"Assign severity (P1/P2/P3), verify the fix is safe, and format a "
        f"clean Markdown incident report. Stick strictly to the facts in the log; "
        f"do not invent timestamps or metrics.\nErrors:\n{state['errors']}\nFix:\n{state['fix_plan']}"
    )
    res = llm.invoke(prompt)
    with open("final_report.md", "w", encoding="utf-8") as f:
        f.write(res.content)
    return {"report": res.content}