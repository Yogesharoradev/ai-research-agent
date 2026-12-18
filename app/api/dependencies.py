from fastapi import Request


def get_research_agent(request: Request):
    return request.app.state.research_agent
