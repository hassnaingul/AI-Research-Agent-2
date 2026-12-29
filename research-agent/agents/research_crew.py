from crewai import LLM, Agent, Crew, Process, Task

from tools.duckduckgo_tool import DuckDuckGoSearchTool


def build_llm(model: str, api_key: str) -> LLM:
    return LLM(model=model, api_key=api_key, temperature=0.3)


def run_research(topic: str, model: str, api_key: str, max_results: int = 5) -> str:
    """Run a single-agent, single-task CrewAI crew and return the Markdown report."""
    llm = build_llm(model, api_key)
    search_tool = DuckDuckGoSearchTool(max_results=max_results)

    researcher = Agent(
        role="Senior Research Analyst",
        goal=(
            "Research the topic '{topic}' thoroughly using web search and produce "
            "an accurate, well-sourced, easy-to-read report."
        ),
        backstory=(
            "You are a meticulous analyst. You check multiple sources, separate "
            "facts from speculation, and always say where information came from."
        ),
        tools=[search_tool],
        llm=llm,
        allow_delegation=False,
        verbose=True,
        max_iter=10,
    )

    report_task = Task(
        description=(
            "Research the topic: {topic}\n\n"
            "1. Run several DuckDuckGo searches from different angles: definitions, "
            "latest developments, challenges, expert views and statistics.\n"
            "2. Cross-check important claims across at least two sources where possible.\n"
            "3. Write a complete, neutral report based only on what you found."
        ),
        expected_output=(
            "A Markdown report with these sections:\n"
            "# <Report title>\n"
            "## Executive Summary\n"
            "## Background\n"
            "## Key Findings (bulleted, with supporting details)\n"
            "## Current Trends and Developments\n"
            "## Challenges and Open Questions\n"
            "## Conclusion\n"
            "## Sources (numbered list of the titles and URLs actually used)"
        ),
        agent=researcher,
    )

    crew = Crew(
        agents=[researcher],
        tasks=[report_task],
        process=Process.sequential,
        verbose=True,
    )

    result = crew.kickoff(inputs={"topic": topic})
    return result.raw
