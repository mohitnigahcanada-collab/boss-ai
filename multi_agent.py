"""
Multi-Agent Team in LangGraph
==============================
3 specialized agents with their own identity, persona, and tools:

  Researcher Agent (Brave web search tool)
       ↓
  Writer Agent (expert content crafter)
       ↓
  Editor Agent (critical reviewer — loops back if weak)
"""
from typing import TypedDict, Annotated
import operator
import requests as http

from langgraph.graph import StateGraph, END
from langchain_core.tools import tool
from langchain_core.messages import SystemMessage, HumanMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_groq import ChatGroq

from secrets_helper import gemini_key, groq_key, brave_key

# ── LLM with fallback ────────────────────────────────────────────────────────
_primary  = ChatGoogleGenerativeAI(model="gemini-2.5-flash", google_api_key=gemini_key())
_fallback = ChatGroq(model="llama-3.3-70b-versatile", api_key=groq_key())
base_llm  = _primary.with_fallbacks([_fallback])

# ── Brave Search Tool (only the Researcher gets this) ────────────────────────
BRAVE_KEY = brave_key()

@tool
def brave_search(query: str) -> str:
    """Search the web for real, up-to-date information on a topic."""
    r = http.get(
        "https://api.search.brave.com/res/v1/web/search",
        headers={"X-Subscription-Token": BRAVE_KEY, "Accept": "application/json"},
        params={"q": query, "count": 5},
        timeout=20,
    )
    if r.status_code != 200:
        return f"Search failed: HTTP {r.status_code}"
    results = r.json().get("web", {}).get("results", [])
    if not results:
        return "No results found."
    return "\n\n".join(
        f"**{res['title']}**\n{res.get('description', '')}\nURL: {res['url']}"
        for res in results[:5]
    )

# ── Shared State ─────────────────────────────────────────────────────────────
class TeamState(TypedDict):
    topic: str
    search_results: str      # Researcher fills this
    research_summary: str    # Researcher fills this
    article: str             # Writer fills this
    editor_feedback: str     # Editor fills this
    revisions: int
    approved: bool

MAX_REVISIONS = 2

# ── Agent 1: Researcher ───────────────────────────────────────────────────────
researcher_llm = base_llm.bind_tools([brave_search])
RESEARCHER_SYSTEM = SystemMessage(content="""
You are a Senior Research Expert with 15 years of experience.
Your job: search the web thoroughly, gather real facts, and produce
a concise research summary with key points, stats, and sources.
Always use the brave_search tool to get real information — never make things up.
""")

def researcher_agent(state: TeamState):
    print("\n🔍 Researcher Agent: Searching the web...")
    # Step 1: search
    search_resp = researcher_llm.invoke([
        RESEARCHER_SYSTEM,
        HumanMessage(content=f"Search for key information about: {state['topic']}")
    ])
    # Handle tool call result
    search_results = ""
    if hasattr(search_resp, "tool_calls") and search_resp.tool_calls:
        for tc in search_resp.tool_calls:
            if tc["name"] == "brave_search":
                search_results = brave_search.invoke(tc["args"]["query"])
    else:
        search_results = search_resp.content

    # Step 2: summarize findings
    summary_resp = base_llm.invoke([
        RESEARCHER_SYSTEM,
        HumanMessage(content=(
            f"Based on these search results about '{state['topic']}':\n\n"
            f"{search_results}\n\n"
            f"Write a structured research summary with: key facts, stats, and 3 main points."
        ))
    ])
    print("   ✅ Research complete.")
    return {
        "search_results": search_results,
        "research_summary": summary_resp.content,
    }

# ── Agent 2: Writer ───────────────────────────────────────────────────────────
WRITER_SYSTEM = SystemMessage(content="""
You are an Expert Content Writer and storyteller.
Your job: take research notes and craft an engaging, well-structured article.
Use clear headings, compelling intro, and a strong conclusion.
Make it interesting for a general audience — not too technical.
""")

def writer_agent(state: TeamState):
    revision_note = ""
    if state["editor_feedback"]:
        revision_note = f"\n\nEditor feedback to incorporate:\n{state['editor_feedback']}"
        print(f"\n✍️  Writer Agent: Revising article (revision #{state['revisions'] + 1})...")
    else:
        print("\n✍️  Writer Agent: Drafting article from research...")

    resp = base_llm.invoke([
        WRITER_SYSTEM,
        HumanMessage(content=(
            f"Write an engaging article about '{state['topic']}' using this research:\n\n"
            f"{state['research_summary']}"
            f"{revision_note}"
        ))
    ])
    print("   ✅ Article drafted.")
    return {"article": resp.content}

# ── Agent 3: Editor ───────────────────────────────────────────────────────────
EDITOR_SYSTEM = SystemMessage(content="""
You are a Critical Senior Editor at a top publication.
Your job: review articles for quality, accuracy, clarity, and engagement.
Be tough but constructive. Score 1-10. Only approve (score 8+) excellent work.
If below 8, give specific, actionable feedback for the writer to improve.
Reply in this format:
SCORE: <number>
FEEDBACK: <your detailed feedback>
""")

def editor_agent(state: TeamState):
    print("\n🧐 Editor Agent: Reviewing article...")
    resp = base_llm.invoke([
        EDITOR_SYSTEM,
        HumanMessage(content=f"Review this article:\n\n{state['article']}")
    ])
    content = resp.content
    # Parse score
    score = 0
    feedback = content
    for line in content.splitlines():
        if line.upper().startswith("SCORE:"):
            digits = "".join(c for c in line if c.isdigit())[:2]
            score = int(digits) if digits else 0
        if line.upper().startswith("FEEDBACK:"):
            feedback = line.split(":", 1)[-1].strip()

    revisions = state["revisions"] + 1
    approved = score >= 8 or revisions >= MAX_REVISIONS
    print(f"   Score: {score}/10 | Revision: {revisions} | Approved: {approved}")
    return {
        "editor_feedback": feedback,
        "revisions": revisions,
        "approved": approved,
    }

# ── Build the Graph ───────────────────────────────────────────────────────────
graph = StateGraph(TeamState)

graph.add_node("researcher", researcher_agent)
graph.add_node("writer",     writer_agent)
graph.add_node("editor",     editor_agent)

graph.add_edge("researcher", "writer")
graph.add_edge("writer",     "editor")
graph.add_conditional_edges(
    "editor",
    lambda s: END if s["approved"] else "writer",  # loop back to writer if rejected
)
graph.set_entry_point("researcher")

app = graph.compile()

# ── Run ───────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    topic = input("Enter a topic: ").strip() or "The Future of AI Agents"
    print(f"\n🚀 Team starting on: '{topic}'\n" + "="*50)

    result = app.invoke({
        "topic": topic,
        "search_results": "",
        "research_summary": "",
        "article": "",
        "editor_feedback": "",
        "revisions": 0,
        "approved": False,
    })

    print("\n" + "="*60)
    print("FINAL APPROVED ARTICLE")
    print("="*60)
    print(result["article"])
    print(f"\nEditor feedback: {result['editor_feedback'][:200]}...")
