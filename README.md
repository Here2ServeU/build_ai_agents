# My First AI Agent

Built from scratch using the Anthropic Claude API. **No frameworks. Real engineering.**

This is the companion code for the course *Build Your First AI Agent in 2 Hours*
by Emmanuel Naweji (T2S, 2026). Every file is built line by line in the book, with
nothing hidden behind LangChain, CrewAI, or AutoGen.

## What it does

A working AI agent with the four components every agent shares:

- **Model** — the Claude API as the brain
- **Tools** — calculator, web search, file reading, and writing
- **Memory** — short-term (conversation history) and long-term (a JSON file)
- **Orchestration loop** — a `while` loop that completes multi-step tasks (the ReAct pattern)

Plus a browser interface (`index.html`) backed by a small Flask server, ready to
deploy to GitHub Pages.

## The files, in order

| File | Lesson | What it teaches |
| --- | --- | --- |
| `01_setup.py` | 4 | Confirm the SDK and `.env` are wired up |
| `02_first_call.py` | 5 | Your first Claude API call |
| `03_chatbot.py` | 6 | A conversational loop with short-term memory |
| `04_calculator_tool.py` | 8 | The tool-use dance, by hand |
| `05_multi_tools.py` | 9 | Three tools and the dispatcher pattern |
| `06_agent_loop.py` | 10 | The agent loop — multi-step tasks |
| `07_memory.py` | 11 | Long-term memory saved to a file |
| `08_research_agent.py` | 12 | The capstone research assistant |
| `server.py` | 13 | Flask backend for the web UI |
| `index.html` | 13 | Browser interface |

## Setup

```bash
# Clone the repo
git clone https://github.com/your-username/my-first-ai-agent.git
cd my-first-ai-agent

# Create a virtual environment
python -m venv venv
source venv/bin/activate        # Mac/Linux
# venv\Scripts\activate         # Windows

# Install dependencies
pip install -r requirements.txt

# Create your .env with your API key
cp .env.example .env            # then edit .env and paste your real key
```

Get an API key at [console.anthropic.com](https://console.anthropic.com). Add a
few dollars of credit — typical usage for this course is under $1.

## Running the lessons

```bash
python 01_setup.py              # should print: Setup complete. API key loaded: True
python 02_first_call.py
python 03_chatbot.py            # interactive — type 'quit' to exit
python 06_agent_loop.py
python 08_research_agent.py
```

## Running the web UI

```bash
# Terminal 1 — start the backend
python server.py

# Then open index.html in your browser, or visit http://localhost:5000/
```

## Deploy

`index.html` is static and can be served by **GitHub Pages** (repo → Settings →
Pages → Deploy from `main`, root). The Flask server in `server.py` can be hosted
free on Render, Railway, or Fly.io — set `ANTHROPIC_API_KEY` as an environment
variable there, then point `API_URL` in `index.html` at the hosted URL.

## Note on the fake tools

`search_web` and `read_url` are stubbed so you can learn the pattern without an
extra API key. To make them real, swap in Brave Search / Tavily / SerpAPI for
search, and `requests` + `BeautifulSoup` for reading URLs.

## Built by

[Your Name], following *Build Your First AI Agent in 2 Hours* by
Emmanuel Naweji (T2S, 2026).
