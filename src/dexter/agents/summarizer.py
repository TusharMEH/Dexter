"""
Summarizer Agent
Collates department responses into final patient-friendly response
"""

from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

from dexter.state import DexterState
from dexter.agents.intent_classifier import get_llm
from dexter.utils import get_logger, with_retry, get_fallback_response


SUMMARIZER_PROMPT = ChatPromptTemplate.from_messages([
    ("system", """You are a hospital receptionist summarizing the response for a patient.

Create a final, patient-friendly response that:
1. Addresses their concern warmly
2. Includes the department's guidance
3. Provides clear next steps
4. Adds a brief disclaimer about consulting a doctor

Keep it professional, empathetic, and concise."""),
    ("human", """Patient Query: {user_query}

Department Response: {department_response}

Please create the final response for the patient.""")
])

@with_retry
async def _call_chain(state: DexterState) -> str:
    """Chain: prompt | llm | parser"""
    
    llm = get_llm()
    parser = StrOutputParser()
    
    chain = SUMMARIZER_PROMPT | llm | parser
    
    result = await chain.ainvoke({
        "user_query": state["user_query"],
        "department_response": state["department_response"],
    })
    
    return result


async def summarize_response(state: DexterState) -> dict:
    """Create final patient-friendly response"""
    logger = get_logger()
    
    logger.info("Summarizer processing response")
    
    try:
        # If no department response, create generic response
        if not state.get("department_response"):
            return {
                "final_response": "Thank you for reaching out. How may I assist you today?",
                "current_agent": "summarizer",
            }
        
        response = await _call_chain(state)
        
        logger.info("Summarizer completed")
        
        return {
            "final_response": response,
            "current_agent": "summarizer",
        }
        
    except Exception as e:
        logger.error(f"Summarizer failed: {e}")
        fallback = get_fallback_response("summarizer", e)
        
        return {
            "final_response": fallback["message"],
            "error": str(e),
            "current_agent": "summarizer",
        }


