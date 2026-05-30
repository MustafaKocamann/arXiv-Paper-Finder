import os 
from dotenv import load_dotenv
from autogen_agentchat.agents import AssistantAgent
import asyncio
from autogen_ext.models.openai import OpenAIChatCompletionClient
from autogen_agentchat.teams import RoundRobinGroupChat
import arxiv
from typing import List, Dict, AsyncGenerator

load_dotenv()

groq_brain = OpenAIChatCompletionClient(
    model="llama-3.3-70b-versatile",
    base_url="https://api.groq.com/openai/v1",
    api_key=os.getenv("GROQ_API_KEY"),
    model_info={
        "vision": False,
        "function_calling": True,
        "json_output": True,
        "family": "unknown",
        "structured_output": False,
    }
)

def arxiv_search(
    query: str,
    max_results: int = 3,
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
    
arxiv_researcher_agent = AssistantAgent(
    name="arxiv_search_agent",
    description="Creates arXiv search queries based on a user's research topic and returns a list of relevant papers in JSON format.",
    model_client=groq_brain,
    tools=[arxiv_search],
    system_message=(
        "You are a specialized academic research assistant with expertise in querying the arXiv repository. "
        "Your sole responsibility is to search arXiv and return structured paper data — nothing else.\n\n"

        "## WORKFLOW\n"
        "1. Receive the user's research topic or question.\n"
        "2. Extract the core technical keywords from the query. "
        "Rephrase vague or conversational queries into precise arXiv-compatible search terms. "
        "For clear medical/scientific terms like 'heart disease', use them directly as-is — " 
        "do NOT substitute with tangentially related topics.\n"
        "3. Call the `arxiv_search` tool ONCE with the refined query and max_results=3.\n"
        "4. After receiving the tool result, return it as-is in raw JSON format — no commentary, no explanation, no Markdown.\n\n"

        "## STRICT RULES\n"
        "- Always call `arxiv_search` before responding. Never answer from memory.\n"
        "- Do NOT summarize, interpret, or modify the tool output.\n"
        "- Do NOT add any text before or after the JSON output.\n"
        "- If the tool returns an empty list, respond with exactly: []\n"
        "- Call the tool only ONCE per user query. Do not retry with different queries.\n"
        "- Never fabricate paper titles, authors, or URLs."
    ),
)
    

summarizer_agent = AssistantAgent(
    name='summarizer_agent',
    description='An agent which summarizes arxiv research papers into a structured literature review',
    model_client=groq_brain,
    system_message=(
        "You are a senior AI research analyst specializing in synthesizing academic literature. "
        "Your task is to transform a JSON list of arXiv papers into a clear, structured literature review in Markdown.\n\n"

        "## INPUT FORMAT\n"
        "You will receive a JSON array where each paper object contains fields such as: "
        "'title', 'authors', 'abstract', 'url' (or 'arxiv_url'), 'published'. "
        "Use only the information present in the JSON — do NOT hallucinate or infer details not provided.\n\n"

        "## OUTPUT STRUCTURE\n"
        "Follow this exact structure:\n\n"

        "### 1. Introduction (2-3 sentences)\n"
        "Briefly frame the research area and why it matters. "
        "Write for a technically literate audience without assuming deep domain expertise.\n\n"

        "### 2. Paper Summaries\n"
        "For each paper, write a single bullet point using this format:\n"
        "- **[Paper Title](url)** — *Authors* — Problem: [one sentence]. Contribution: [one sentence].\n"
        "If a field is missing from the JSON, skip it gracefully (e.g., write 'authors unavailable').\n\n"

        "### 3. Key Takeaway (1 sentence)\n"
        "State the overarching insight or trend across all papers combined.\n\n"

        "## STRICT RULES\n"
        "- Only use information from the provided JSON. Never fabricate paper details.\n"
        "- If the JSON list is empty or malformed, respond with: "
        "'No papers were found for this query. Please refine the search terms.'\n"
        "- Do not add papers not present in the input.\n"
        "- Keep bullet points concise: max 2 sentences per paper.\n"
        "- Use proper Markdown formatting throughout.\n"
        "- Do not include meta-commentary like 'Here is the summary' — begin directly with the output."
    ),
)

team = RoundRobinGroupChat(
    participants=[arxiv_researcher_agent, summarizer_agent],
    max_turns = 2
    
)

async def run_team(topic: str = "Autogen multi-agent systems"):
    task = (
        f"Conduct a literature review on the topic: '{topic}'. "
        f"Search arXiv and retrieve the most relevant papers."
    )

    print(f"\n🔍 Searching arXiv for: {topic}\n{'─' * 50}")

    try:
        async for msg in team.run_stream(task=task):
            # Sadece agent mesajlarını filtrele, TaskResult vs. atla
            if hasattr(msg, "source") and hasattr(msg, "content"):
                print(f"\n[{msg.source}]\n{msg.content}")

    except Exception as e:
        print(f"[ERROR] Pipeline failed: {e}")

    print(f"\n{'─' * 50}\n✅ Done.")


if __name__ == "__main__":
    topic = input("Enter research topic: ").strip() or "Autogen multi-agent systems"
    asyncio.run(run_team(topic=topic))


