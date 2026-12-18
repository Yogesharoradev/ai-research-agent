from langchain_tavily import TavilySearch
from app.core.config import settings


def get_search_tool():
    return TavilySearch(max_results=3,tavily_api_key=settings.TAVILY_API_KEY, search_depth="basic")
