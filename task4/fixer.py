def fixer_node(state: dict, llm):
    res = llm.invoke(
        f"Identify the root cause and give a concrete fix based strictly on:\n{state['errors']}"
    )
    return {"fix_plan": res.content}