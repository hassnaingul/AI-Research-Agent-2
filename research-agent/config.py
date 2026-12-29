from dotenv import load_dotenv

load_dotenv()

APP_TITLE = "Research Agent"
APP_ICON = "🔎"

# The model the agent uses. CrewAI routes "groq/" models through LiteLLM.
MODEL = "groq/openai/gpt-oss-120b"

# Name of the secret that holds the API key (set in Streamlit Secrets or .env).
API_KEY_ENV = "GROQ_API_KEY"

# Number of search results the agent receives per query, per depth setting.
DEPTH_RESULTS = {"Quick": 3, "Standard": 5, "Deep": 8}
