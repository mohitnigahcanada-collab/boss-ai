"""A LangGraph agent: research -> write -> review (loops back if weak).

Uses Gemini 2.5 Flash. The API key is read from the GNOME Keyring at
runtime via secrets_helper — never stored in a file.
"""
from typing import TypedDict
from langgraph.graph import StateGraph, END
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_groq import ChatGroq

from secrets_helper import gemini_key, groq_key

# Primary: Gemini 2.5 Flash (best reasoning)
# Fallback: Groq Llama-3.3 70B (fast, free, auto-used on Gemini quota/rate errors)
_primary = ChatGoogleGenerativeAI(model="gemini-2.5-flash", google_api_key=gemini_key())
_fallback = ChatGroq(model="llama-3.3-70b-versatile", api_key=groq_key())
llm = _primary.with_fallbacks([_fallback])

MAX_REVISIONS = 2


class AgentState(TypedDict):
    topic: str
    research_notes: str
    article: str
    revisions: int
    is_complete: bool


def research_node(state: AgentState):
    """Gather key points on the topic."""
    print("Researching...")
    resp = llm.invoke(f"Research this topic and give 3 key points: {state['topic']}")
    return {"research_notes": resp.content}


def write_node(state: AgentState):
    """Write a short article from the research notes."""
    print("Writing article...")
    resp = llm.invoke(
        f"Write a short article about {state['topic']} using these notes:\n"
        f"{state['research_notes']}"
    )
    return {"article": resp.content}


def review_node(state: AgentState):
    """Score the article; loop back to rewrite if it is weak."""
    print("Reviewing...")
    revisions = state["revisions"] + 1
    resp = llm.invoke(
        f"Rate this article's quality from 1-10. Reply with ONLY the number.\n\n"
        f"{state['article']}"
    )
    score = "".join(c for c in resp.content if c.isdigit())[:2] or "0"
    good_enough = int(score) >= 8 or revisions >= MAX_REVISIONS
    print(f"  score={score}, revision={revisions}, done={good_enough}")
    return {"revisions": revisions, "is_complete": good_enough}


graph = StateGraph(AgentState)
graph.add_node("research", research_node)
graph.add_node("write", write_node)
graph.add_node("review", review_node)

graph.add_edge("research", "write")
graph.add_edge("write", "review")
graph.add_conditional_edges(
    "review",
    lambda s: END if s["is_complete"] else "write",
)
graph.set_entry_point("research")

app = graph.compile()


if __name__ == "__main__":
    result = app.invoke({
        "topic": "Artificial Intelligence Agents",
        "research_notes": "",
        "article": "",
        "revisions": 0,
        "is_complete": False,
    })
    print("\n" + "=" * 50)
    print("FINAL ARTICLE")
    print("=" * 50)
    print(result["article"])
