# Log Incident Multi-Agent Pipeline

A simple multi-agent system built with **LangGraph** and **Groq** (`ChatGroq`) that analyzes `app.log` and writes an incident report to `final_report.md`.

## Agents
- **Investigator** (`investigator.py`): Scans `app.log` for `ERROR`/`CRITICAL` lines and summarizes them. If none are found, it skips the remaining agents.
- **Fixer** (`fixer.py`): Identifies the root cause and proposes a fix.
- **Reporter** (`reporter.py`): Assigns severity (`P1`/`P2`/`P3`), verifies fix safety, and writes `final_report.md`.

## Quick Start
1. Activate the virtual environment:
   ```powershell
   .\venv\Scripts\Activate.ps1
   ```
2. Add your `GROQ_API_KEY` to `.env`.
3. Run the pipeline:
   ```powershell
   python main.py
   ```
4. View the generated report in `final_report.md`.
