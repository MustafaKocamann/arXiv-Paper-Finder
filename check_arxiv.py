import os 
from dotenv import load_dotenv
from autogen_agentchat.agents import AssistantAgent
import asyncio
from autogen_ext.models.openai import OpenAIChatCompletionClient
import arxiv
from typing import List, Dict, AsyncGenerator

load_dotenv()

groq_brain = OpenAIChatCompletionClient(
    model="llama-3.3-70b-versatile", 
    base_url="https://api.groq.com/openai/v1", 
    api_key=os.getenv("GROQ_API_KEY") 
)

def arxiv_search(
    query: str,
    max_results: int = 5,
    sort_by: arxiv.SortCriterion = arxiv.SortCriterion.Relevance,
) -> List[Dict]:
    """
    Return a compact list of arXiv papers matching *query*.

    Each element contains:
        - ``title``      : Paper title (str)
        - ``authors``    : First author + et al. if >2 authors (str)
        - ``published``  : Publication date YYYY-MM-DD (str)
        - ``summary``    : Truncated abstract, max 300 chars (str)
        - ``pdf_url``    : Direct PDF link (str)
        - ``arxiv_url``  : Stable arXiv abstract page URL (str)

    Wrapped as an AutoGen FunctionTool — invoked via tool-use mechanism.
    Raises ValueError if query is empty.
    Returns empty list if no results found or on network error.
    """
    if not query or not query.strip():
        raise ValueError("Query cannot be empty.")

    try:
        client = arxiv.Client(
            page_size=max_results,
            delay_seconds=1.0,      # ArXiv rate limit — polite crawling
            num_retries=3,          # Retry on transient network errors
        )

        search = arxiv.Search(
            query=query.strip(),
            max_results=max_results,
            sort_by=sort_by,
        )

        papers: List[Dict] = []

        for result in client.results(search):
            # Token-efficient author formatting
            author_names = [a.name for a in result.authors]
            if len(author_names) == 0:
                authors_str = "Unknown"
            elif len(author_names) <= 2:
                authors_str = " & ".join(author_names)
            else:
                authors_str = f"{author_names[0]} et al."

            # Truncated summary — Summarizer agent needs signal, not full abstract
            raw_summary = (result.summary or "").replace("\n", " ").strip()
            short_summary = raw_summary[:300] + "..." if len(raw_summary) > 300 else raw_summary

            papers.append({
                "title":      result.title.strip(),
                "authors":    authors_str,
                "published":  result.published.strftime("%Y-%m-%d"),
                "summary":    short_summary,
                "arxiv_url":  result.entry_id,       
                "pdf_url":    result.pdf_url,
            })

        return papers

    except Exception as e:
        
        print(f"[arxiv_search] ERROR: {e}")
        return []
    

print(arxiv_search(query= "agents"))