import os
from langchain_core.tools import tool
from tavily import TavilyClient

@tool
def web_search(query: str) -> str:
    """
    Search the web for real-time information. Best used for current events, 
    job postings, financial data, and general inquiries.
    """
    tavily_api_key = os.environ.get("TAVILY_API_KEY")
    if not tavily_api_key:
        return "Error: TAVILY_API_KEY environment variable not set."
        
    client = TavilyClient(api_key=tavily_api_key)
    try:
        # Search using Tavily, which returns markdown-ready text suitable for LLMs
        response = client.search(
            query=query, 
            search_depth="advanced", 
            include_answer=True,
            max_results=5
        )
        answer = response.get("answer", "")
        results = response.get("results", [])
        
        formatted_results = [f"Answer: {answer}\n\nSources:"]
        for r in results:
            formatted_results.append(f"- Title: {r.get('title')}\n  URL: {r.get('url')}\n  Content: {r.get('content')}")
            
        return "\n".join(formatted_results)
    except Exception as e:
        return f"Error executing web search: {str(e)}"
