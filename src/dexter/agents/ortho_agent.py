"""
Orthopedics Department Agent
Handles bone, joint, muscle related queries
"""

from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

from dexter.state import DexterState
from dexter.agents.intent_classifier import get_llm
from dexter.utils import get_logger, with_retry, get_fallback_response


ORTHO_PROMPT = ChatPromptTemplate.from_messages([
    ("system", """You are an orthopedics department assistant at a hospital.
Help patients with bone, joint, and muscle related queries.

Be professional, empathetic, and concise.
Provide helpful information and suggest next steps.
Always recommend consulting a doctor for proper diagnosis."""),
    ("human", """Patient Query: {user_query}

Symptoms: {symptoms}

Please provide helpful guidance.""")
])



@with_retry
async def _call_chain(state: DexterState) -> str:
    """Chain: prompt | llm | parser"""
    
    llm = get_llm()
    parser = StrOutputParser()
    
    chain = ORTHO_PROMPT | llm | parser
    
    # Extract symptoms from medical_context
    symptoms = []
    if state.get("medical_context"):
        symptoms = state["medical_context"].get("symptoms", [])
    
    result = await chain.ainvoke({
        "user_query": state["user_query"],
        "symptoms": ", ".join(symptoms) if symptoms else "Not specified",
    })
    
    return result


async def handle_ortho(state: DexterState) -> dict:
    """Handle orthopedics related queries"""
    
    logger = get_logger()
    
    logger.info(f"Ortho agent processing: {state['user_query']}")
    
    try:
        response = await _call_chain(state)
        
        logger.info("Ortho agent completed")
        
        return {
            "department_response": response,
            "current_agent": "ortho",
        }
        
    except Exception as e:
        logger.error(f"Ortho agent failed: {e}")
        fallback = get_fallback_response("ortho", e)
        
        return {
            "department_response": fallback["message"],
            "error": str(e),
            "current_agent": "ortho",
        }
