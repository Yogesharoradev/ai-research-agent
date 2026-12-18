
from app.agents.llm import get_llm
from app.tools.web_search import get_search_tool
from langchain.agents import create_agent
from langchain.agents.middleware import ModelRetryMiddleware , ToolRetryMiddleware
from app.agents.prompts import system_prompt


def create_research_agent():
    llm = get_llm()
    search_tool = get_search_tool()

    tools = [search_tool]

    agent = create_agent(
    model=llm,
    tools=tools,
    system_prompt=system_prompt,
    middleware=[
        ModelRetryMiddleware(
            max_retries=2,
            initial_delay=1.0,
            backoff_factor=2.0,
            on_failure="error"
        ),
        ToolRetryMiddleware(
            max_retries=2,
            tools=["tavily_search"],
            initial_delay=1.0,
            backoff_factor=2.0,
            on_failure="error"
        )
    ]
)

    return agent
