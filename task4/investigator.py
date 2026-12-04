def investigator_node(state: dict, llm):
    with open(state["log_file"], "r", encoding="utf-8") as f:
        lines = [l for l in f if "ERROR" in l or "CRITICAL" in l]
    if not lines:
        return {"errors": "No errors found.", "has_errors": False}
    res = llm.invoke(
        f"Summarize only the errors and timestamps present in these logs. "
        f"Do not invent extra details:\n{''.join(lines)}"
    )
    return {"errors": res.content, "has_errors": True}