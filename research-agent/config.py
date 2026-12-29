import os

from dotenv import load_dotenv

load_dotenv()

APP_TITLE = "Research Agent"
APP_ICON = "🔎"

# Model names change often. Check your provider's current model list and edit here.
# LiteLLM (used by CrewAI) routes by prefix: "groq/" and "xai/" select the provider.
PROVIDERS = {
    "Groq": {
        "env_key": "GROQ_API_KEY",
        "key_label": "Groq API key",
        "models": [
            "groq/openai/gpt-oss-120b",
            "groq/llama-3.3-70b-versatile",
            "groq/llama-3.1-8b-instant",
        ],
    },
    "OpenAI (ChatGPT)": {
        "env_key": "OPENAI_API_KEY",
        "key_label": "OpenAI API key",
        "models": ["gpt-4o-mini", "gpt-4o", "gpt-4.1"],
    },
    "xAI (Grok)": {
        "env_key": "XAI_API_KEY",
        "key_label": "xAI API key",
        "models": ["xai/grok-3-mini", "xai/grok-3"],
    },
}

DEFAULT_PROVIDER = os.getenv("DEFAULT_PROVIDER", "Groq")

# Number of search results the agent receives per query, per depth setting.
DEPTH_RESULTS = {"Quick": 3, "Standard": 5, "Deep": 8}
