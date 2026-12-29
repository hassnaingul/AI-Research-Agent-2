# Research Agent

A single-agent research app built with CrewAI, DuckDuckGo search, Streamlit and a choice of LLM (OpenAI/ChatGPT or xAI/Grok). Enter a topic, and the agent searches the web and returns a sourced Markdown report.

## Setup

Requires Python 3.10 to 3.13.

```bash
git clone https://github.com/<your-username>/research-agent.git
cd research-agent

python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

pip install -r requirements.txt
cp .env.example .env             # then add your API keys to .env
```

## Run

```bash
streamlit run app.py
```

Open the URL Streamlit prints (usually http://localhost:8501).

## Usage

1. Choose a provider and model in the sidebar.
2. Pick a research depth (Quick, Standard or Deep).
3. Enter a topic and click **Generate report**.
4. Read the report, or download it as `.md`.

## Project layout

- `app.py`: Streamlit UI
- `config.py`: providers, models and settings
- `agents/research_crew.py`: CrewAI agent, task and crew
- `tools/duckduckgo_tool.py`: DuckDuckGo search tool

## Push to GitHub

```bash
git init
git add .
git commit -m "Initial commit: CrewAI research agent"
git branch -M main
git remote add origin https://github.com/<your-username>/research-agent.git
git push -u origin main
```

Make sure `.env` is not committed. `.gitignore` already excludes it.
