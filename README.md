# Course Assistant (Part 1 - Tool Calling)

A natural-language course manager: courses, assignments and notes are stored in JSON files and managed by an LLM agent through tools.

## Run
```bash
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env               # then put your real ANTHROPIC_API_KEY inside
```

| Command | What it does |
|---|---|
| `python tools.py` | Tests the 7 tools directly (no LLM) |
| `python manual_loop.py` | Stage 2: hand-written tool-calling loop |
| `python agent.py` | Stages 3-4: the 6 requests through the LangChain agent |
| `python agent.py followup` | Stage 6: two separate follow-up questions |

Data lives in `data/`. Do not edit it by hand - change it through the system.
