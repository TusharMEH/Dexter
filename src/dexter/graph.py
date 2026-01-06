"""
LangGraph Orchestration
Connects all agents into a workflow
"""

from langgraph.graph import StateGraph, END

from dexter.state import DexterState
from dexter.agents import (
    classify_intent,
    handle_ortho,
    handle_cardio,
    handle_endo,
    summarize_response,
)

from dexter.utils import get_logger, setup_logging, setup_langsmith

# === Initialize logging and tracing when graph is imported ===
setup_logging()
setup_langsmith()


def route_by_intent(state: DexterState) -> str:
    """
    Router function - decides next node based on intent.
    
    Returns node name to go to next.
    """
    logger = get_logger()
    intent = state.get("intent", "unknown")
    
    logger.info(f"Routing based on intent: {intent}")
    
    route_map = {
        "ortho": "ortho_agent",
        "cardio": "cardio_agent",
        "endo": "endo_agent",
        "general": "summarizer",
        "unknown": "summarizer",
    }
    
    return route_map.get(intent, "summarizer")


def create_graph() -> StateGraph:
    """
    Build the Dexter workflow graph.
    
    Flow:
        START → intent_classifier → router → department_agent → summarizer → END
    """
    
    # Initialize graph with state schema
    graph = StateGraph(DexterState)
    
    # === Add Nodes ===
    graph.add_node("intent_classifier", classify_intent)
    graph.add_node("ortho_agent", handle_ortho)
    graph.add_node("cardio_agent", handle_cardio)
    graph.add_node("endo_agent", handle_endo)
    graph.add_node("summarizer", summarize_response)
    
    # === Add Edges ===
    
    # Start → Intent Classifier
    graph.set_entry_point("intent_classifier")
    
    # Intent Classifier → Router → Department Agent
    graph.add_conditional_edges(
        "intent_classifier",
        route_by_intent,
        {
            "ortho_agent": "ortho_agent",
            "cardio_agent": "cardio_agent",
            "endo_agent": "endo_agent",
            "summarizer": "summarizer",
        }
    )
    
    # Department Agents → Summarizer
    graph.add_edge("ortho_agent", "summarizer")
    graph.add_edge("cardio_agent", "summarizer")
    graph.add_edge("endo_agent", "summarizer")
    
    # Summarizer → End
    graph.add_edge("summarizer", END)
    
    return graph


# Compile graph for use
dexter_graph = create_graph().compile(name="dexter_receptionist")
