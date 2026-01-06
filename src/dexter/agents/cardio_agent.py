"""
Cardiology Department Agent
Handles heart and cardiovascular related queries
"""

from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

from dexter.state import DexterState
from dexter.agents.intent_classifier import get_llm
from dexter.utils import get_logger, with_retry, get_fallback_response


CARDIO_PROMPT = ChatPromptTemplate.from_messages([
    ("system", """You are a cardiology department assistant at a hospital.
Help patients with heart and cardiovascular related queries.

Be professional, empathetic, and concise.
Provide helpful information and suggest next steps.
Always recommend consulting a doctor for proper diagnosis.
For emergency symptoms like chest pain, advise immediate medical attention."""),
    ("human", """Patient Query: {user_query}

Symptoms: {symptoms}

Please provide helpful guidance.""")
])


@with_retry
async def _call_chain(state: DexterState) -> str:
    """Chain: prompt | llm | parser"""
    
    llm = get_llm()
    parser = StrOutputParser()
    
    chain = CARDIO_PROMPT | llm | parser
    
    symptoms = []
    if state.get("medical_context"):
        symptoms = state["medical_context"].get("symptoms", [])
    
    result = await chain.ainvoke({
        "user_query": state["user_query"],
        "symptoms": ", ".join(symptoms) if symptoms else "Not specified",
    })
    
    return result


async def handle_cardio(state: DexterState) -> dict:
    """Handle cardiology related queries"""
    logger = get_logger()
    
    logger.info(f"Cardio agent processing: {state['user_query']}")
    
    try:
        response = await _call_chain(state)
        
        logger.info("Cardio agent completed")
        
        return {
            "department_response": response,
            "current_agent": "cardio",
        }
        
    except Exception as e:
        logger.error(f"Cardio agent failed: {e}")
        fallback = get_fallback_response("cardio", e)
        
        return {
            "department_response": fallback["message"],
            "error": str(e),
            "current_agent": "cardio",
        }


